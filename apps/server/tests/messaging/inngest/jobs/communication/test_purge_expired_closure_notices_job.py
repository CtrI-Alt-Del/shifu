"""Real-runtime coverage for the closure-notice deadline removal."""

import time
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import pytest
from sqlalchemy import select

from shifu.communication.core.domain.enums import CommunicationType
from shifu.communication.core.use_cases import PurgeExpiredClosureNoticesUseCase
from shifu.communication.database.sqlalchemy.models import (
    CommunicationModel,
    DeliveryAttemptModel,
)
from shifu.communication.messaging.inngest.jobs.purge_expired_closure_notices_job import (
    PurgeExpiredClosureNoticesJob,
)
from shifu.fakers.shared.id_provider_faker import IdProviderFaker
from tests.fixtures.telemetry_boundary_fixture import (
    read_job_telemetry,
    telemetry_inngest_app_target,
)

inngest_app_target = telemetry_inngest_app_target

if TYPE_CHECKING:
    from tests.fixtures.inngest_fixture import InngestFixture


_JOB_NAME = 'communication.purge_expired_closure_notices'


def _communication(
    communication_id: str,
    message_type: CommunicationType,
    created_at: datetime,
    expires_at: datetime | None = None,
) -> CommunicationModel:
    # No queued event is written, so no delivery job ever touches these rows.
    return CommunicationModel(
        id=communication_id,
        account_id=None,
        type=message_type.value,
        channel='email',
        recipient_email='closed-learner@example.com',
        recipient_name=None,
        content=None,
        status='pending',
        idempotency_key=f'{message_type.value}:{communication_id}',
        created_at=created_at,
        updated_at=created_at,
        attempt_count=1,
        expires_at=expires_at,
    )


def _wait_for_completed_runs(fixture: 'InngestFixture', count: int) -> None:
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        completed = [
            entry
            for entry in read_job_telemetry(fixture.runtime_environment)
            if entry.get('job') == _JOB_NAME and entry.get('event') == 'job.completed'
        ]
        if len(completed) >= count:
            return
        time.sleep(0.1)
    pytest.fail(f'The purge job did not complete {count} time(s)')


class TestPurgeExpiredClosureNoticesJob:
    def test_registered_sweep_deletes_only_notices_reaching_their_deadline(
        self,
        inngest_fixture: 'InngestFixture',
    ) -> None:
        identifiers = IdProviderFaker()
        now = datetime.now(UTC)
        expired_ids = [
            identifiers.generate()
            for _ in range(PurgeExpiredClosureNoticesUseCase.MAX_BATCH_SIZE + 1)
        ]
        recent_notice_id = identifiers.generate()
        other_message_id = identifiers.generate()
        assert (
            len({*expired_ids, recent_notice_id, other_message_id})
            == len(expired_ids) + 2
        )

        with inngest_fixture.inspection_session() as session:
            # Age does not matter: these were just queued but are due within 20 min.
            session.add_all(
                [
                    _communication(
                        communication_id,
                        CommunicationType.ACCOUNT_CLOSURE_NOTICE,
                        now,
                        now + timedelta(minutes=20),
                    )
                    for communication_id in expired_ids
                ]
            )
            session.add(
                _communication(
                    recent_notice_id,
                    CommunicationType.ACCOUNT_CLOSURE_NOTICE,
                    now - timedelta(hours=22),
                    now + timedelta(hours=2),
                )
            )
            session.add(
                _communication(
                    other_message_id,
                    CommunicationType.PASSWORD_RECOVERY,
                    now - timedelta(hours=25),
                    now - timedelta(hours=1),
                )
            )
            session.flush()
            session.add(
                DeliveryAttemptModel(
                    id=identifiers.generate(),
                    communication_id=expired_ids[0],
                    attempt_number=1,
                    status='failed',
                    attempted_at=now - timedelta(hours=25),
                )
            )
            session.commit()
        preserved_ids = {recent_notice_id, other_message_id}
        function_id = f'shifu-{PurgeExpiredClosureNoticesJob.FUNCTION_ID}'

        inngest_fixture.invoke_function(function_id)
        _wait_for_completed_runs(inngest_fixture, 1)

        with inngest_fixture.inspection_session() as session:
            assert set(session.scalars(select(CommunicationModel.id)).all()) == (
                preserved_ids
            )
            assert session.scalars(select(DeliveryAttemptModel)).all() == []

        inngest_fixture.invoke_function(function_id)
        _wait_for_completed_runs(inngest_fixture, 2)

        with inngest_fixture.inspection_session() as session:
            assert set(session.scalars(select(CommunicationModel.id)).all()) == (
                preserved_ids
            )
        assert inngest_fixture.mailpit_messages() == []
