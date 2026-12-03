"""Real-runtime coverage for overdue account-erasure alerts."""

from datetime import UTC, datetime, timedelta
import json
from typing import TYPE_CHECKING
from uuid import uuid4

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from shifu.communication.database.sqlalchemy.models import CommunicationModel
from shifu.fakers.shared.id_provider_faker import IdProviderFaker
from shifu.identity.providers.security import (
    FernetClosureNoticeSealProvider,
    FernetGuardianConfirmationSealProvider,
)
from shifu.shared.constants import ENVIRONMENT
from shifu.identity.database.sqlalchemy.models import (
    AccountErasureModel,
    AccountErasureParticipantModel,
    AccountModel,
    GuardianConsentModel,
)
from shifu.identity.database.sqlalchemy.repositories import (
    SqlalchemyAccountErasureRepository,
)
from shifu.identity.messaging.inngest.jobs.sweep_account_erasures_job import (
    SweepAccountErasuresJob,
)

if TYPE_CHECKING:
    from tests.fixtures.inngest_fixture import InngestFixture


_PARTICIPANTS = (
    'identity-bff',
    'learning',
    'intelligence',
    'gamification',
    'communication',
)


_RECORD_NOTICE_EXPIRY = (
    'CREATE TABLE recorded_notice_expiry (expires_at timestamptz)',
    (
        'CREATE FUNCTION record_notice_expiry() RETURNS trigger LANGUAGE plpgsql AS '
        '$$ BEGIN INSERT INTO recorded_notice_expiry VALUES (NEW.expires_at); '
        'RETURN NEW; END $$'
    ),
    (
        'CREATE TRIGGER record_notice_expiry AFTER INSERT ON communication_messages '
        "FOR EACH ROW WHEN (NEW.type = 'account-closure-notice') "
        'EXECUTE FUNCTION record_notice_expiry()'
    ),
)


class TestSweepAccountErasuresJob:
    def test_overdue_pending_participant_sends_sanitized_operational_alert(
        self,
        inngest_fixture: 'InngestFixture',
    ) -> None:
        erasure_id = uuid4()
        account_id = '01JACCOUNT0000000000000001'
        now = datetime.now(UTC)
        closed_at = now - timedelta(hours=49)
        due_at = closed_at + timedelta(hours=24)
        acknowledged_at = due_at

        with inngest_fixture.inspection_session() as session:
            session.add(
                AccountErasureModel(
                    erasure_id=erasure_id,
                    account_id=account_id,
                    status='pending',
                    closed_at=closed_at,
                    due_at=due_at,
                )
            )
            session.add_all(
                [
                    AccountErasureParticipantModel(
                        erasure_id=erasure_id,
                        participant=participant,
                        status='pending'
                        if participant == 'learning'
                        else 'acknowledged',
                        acknowledged_at=(
                            None if participant == 'learning' else acknowledged_at
                        ),
                    )
                    for participant in _PARTICIPANTS
                ]
            )
            session.commit()
            overdue = SqlalchemyAccountErasureRepository(
                session
            ).find_overdue_pending_participants(as_of=now, limit=100)

        assert [
            (participant.erasure_id, participant.module) for participant in overdue
        ] == [(erasure_id, 'learning')]

        inngest_fixture.clear_mailpit()
        inngest_fixture.invoke_function(f'shifu-{SweepAccountErasuresJob.FUNCTION_ID}')
        messages = inngest_fixture.wait_for_mail_count(1, timeout=90)

        assert 'shifu.ctrlaltdel@gmail.com' in json.dumps(messages)
        message_id = messages[0].get('ID')
        assert isinstance(message_id, str)
        message_text = inngest_fixture.mailpit_message_text(message_id)
        assert str(erasure_id) in message_text
        assert 'learning' in message_text
        assert 'erasure_deadline_exceeded' in message_text
        assert account_id not in message_text

    def test_sweep_queues_an_owed_closure_notice_and_forgets_the_sealed_copy(
        self,
        inngest_fixture: 'InngestFixture',
    ) -> None:
        erasure_id = uuid4()
        now = datetime.now(UTC)
        envelope = FernetClosureNoticeSealProvider(
            ENVIRONMENT.closure_notice_seal_key
        ).seal('Ana', 'ana@example.com')
        with inngest_fixture.inspection_session() as session:
            session.add(
                AccountErasureModel(
                    erasure_id=erasure_id,
                    account_id=None,
                    status='completed',
                    closed_at=now - timedelta(hours=1),
                    due_at=now + timedelta(hours=23),
                    completed_at=now,
                    closure_notice_envelope=envelope,
                )
            )
            session.commit()

        # A delivered notice is deleted at once, so record its expiry on insert.
        with inngest_fixture.inspection_session() as session:
            for statement in _RECORD_NOTICE_EXPIRY:
                session.execute(text(statement))
            session.commit()

        inngest_fixture.clear_mailpit()
        inngest_fixture.invoke_function(f'shifu-{SweepAccountErasuresJob.FUNCTION_ID}')
        messages = inngest_fixture.wait_for_mail_count(1, timeout=90)

        assert 'ana@example.com' in json.dumps(messages)

        def forgotten(session: Session) -> bool:
            erasure = session.get(AccountErasureModel, erasure_id)
            return erasure is not None and erasure.closure_notice_envelope is None

        inngest_fixture.wait_for_database(forgotten)
        with inngest_fixture.inspection_session() as session:
            erasure = session.get(AccountErasureModel, erasure_id)
            assert erasure is not None
            recorded = session.scalars(
                text('SELECT expires_at FROM recorded_notice_expiry')
            ).all()
            assert recorded == [erasure.due_at]

    def test_sweep_erases_a_notice_near_its_deadline_without_sending_it(
        self,
        inngest_fixture: 'InngestFixture',
    ) -> None:
        seal = FernetClosureNoticeSealProvider(ENVIRONMENT.closure_notice_seal_key)
        now = datetime.now(UTC)
        near_id, far_id = uuid4(), uuid4()
        with inngest_fixture.inspection_session() as session:
            for erasure_id, email, remaining in (
                (near_id, 'near@example.com', timedelta(minutes=20)),
                (far_id, 'far@example.com', timedelta(hours=2)),
            ):
                session.add(
                    AccountErasureModel(
                        erasure_id=erasure_id,
                        account_id=None,
                        status='completed',
                        closed_at=now + remaining - timedelta(hours=24),
                        due_at=now + remaining,
                        completed_at=now,
                        closure_notice_envelope=seal.seal('Ana', email),
                    )
                )
            session.commit()

        inngest_fixture.clear_mailpit()
        inngest_fixture.invoke_function(f'shifu-{SweepAccountErasuresJob.FUNCTION_ID}')
        messages = inngest_fixture.wait_for_mail_count(1, timeout=90)

        assert 'far@example.com' in json.dumps(messages)
        assert 'near@example.com' not in json.dumps(messages)
        with inngest_fixture.inspection_session() as session:
            near = session.get(AccountErasureModel, near_id)
            assert near is not None
            assert near.closure_notice_envelope is None
            keys = session.scalars(select(CommunicationModel.idempotency_key)).all()
            assert f'account-closure-notice:{near_id}' not in keys

    def test_sweep_queues_every_page_of_pending_guardian_confirmations_once(
        self,
        inngest_fixture: 'InngestFixture',
    ) -> None:
        seal = FernetGuardianConfirmationSealProvider(
            ENVIRONMENT.closure_notice_seal_key
        )
        identifiers = IdProviderFaker()
        now = datetime.now(UTC)
        # One more than a page, so the job has to follow the cursor.
        pending = [
            (identifiers.generate(), identifiers.generate(), identifiers.generate())
            for _ in range(101)
        ]
        envelopes = {
            account_id: seal.seal(communication_id, token_id, 'Ana')
            for account_id, communication_id, token_id in pending
        }
        with inngest_fixture.inspection_session() as session:
            for account_id, _, _ in pending:
                session.add(
                    AccountModel(
                        id=account_id,
                        display_name='Ana',
                        email=f'{account_id.lower()}@example.com',
                        password_hash='hash',  # noqa: S106
                        status='active',
                        access_version=1,
                        age_range='teen',
                        privacy_policy_accepted_at=now,
                        privacy_policy_version='1.1',
                        confirmed_at=now,
                        created_at=now,
                        updated_at=now,
                    )
                )
            session.flush()
            for account_id, _, _ in pending:
                session.add(
                    GuardianConsentModel(
                        account_id=account_id,
                        guardian_email='guardian@example.com',
                        status='authorized',
                        requested_at=now,
                        updated_at=now,
                        authorized_at=now,
                        policy_version='1.1',
                        revocation_token_hash=account_id,
                        revocation_link_envelope=envelopes[account_id],
                    )
                )
            session.commit()
        function_id = f'shifu-{SweepAccountErasuresJob.FUNCTION_ID}'

        def all_forgotten(session: Session) -> bool:
            return (
                session.scalar(
                    select(func.count())
                    .select_from(GuardianConsentModel)
                    .where(GuardianConsentModel.revocation_link_envelope.is_not(None))
                )
                == 0
            )

        inngest_fixture.invoke_function(function_id)
        inngest_fixture.wait_for_database(all_forgotten, timeout=120)

        # The queue accepted it but the copy survived: replaying adds no message.
        replayed_account_id = pending[0][0]
        with inngest_fixture.inspection_session() as session:
            consent = session.get(GuardianConsentModel, replayed_account_id)
            assert consent is not None
            consent.revocation_link_envelope = envelopes[replayed_account_id]
            session.commit()

        inngest_fixture.invoke_function(function_id)
        inngest_fixture.wait_for_database(all_forgotten, timeout=120)

        with inngest_fixture.inspection_session() as session:
            queued = session.scalars(
                select(CommunicationModel.id).where(
                    CommunicationModel.type == 'guardian-authorization-confirmation'
                )
            ).all()
            assert sorted(queued) == sorted(
                communication_id for _, communication_id, _ in pending
            )
