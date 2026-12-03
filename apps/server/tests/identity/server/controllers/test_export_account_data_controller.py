import asyncio
from collections.abc import Generator
from contextlib import contextmanager
from datetime import UTC, datetime
from io import BytesIO
from threading import Event, Thread
from time import monotonic, process_time, sleep

from httpx import ASGITransport, AsyncClient
from openpyxl import load_workbook
from openpyxl.workbook.workbook import Workbook

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from shifu.communication.database.sqlalchemy.models import PushSubscriptionModel
from shifu.fakers.identity.entities import AccountFaker, GuardianConsentFaker
from shifu.identity.core.domain.enums import AccountAgeRange, GuardianConsentStatus
from shifu.identity.pipes import IdentityPipe
from shifu.intelligence.database.sqlalchemy.models import LearnerMemoryModel
from shifu.learning.database.sqlalchemy.models import GoalModel
from shifu.shared.database.sqlalchemy.account_activity_scope import (
    AccountActivityScope,
)
from tests.fixtures.account_security_fixture import AccountSecurityFixture
from tests.fixtures.slow_account_lock_release_fixture import (
    cancel_during_lock_release,
    slow_account_lock_release,
)

URL = '/identity/accounts/me/data-export'
NOW = datetime(2026, 11, 20, 10, tzinfo=UTC)


def _store_records(fixture: AccountSecurityFixture, account_id: str, tag: str) -> None:
    with Session(fixture.engine) as session:
        session.add(
            GoalModel(
                id=f'GOAL{tag}'.ljust(26, '0'),
                account_id=account_id,
                title=f'Objetivo {tag}',
                description='Aprender Python para automatizar planilhas.',
                created_at=NOW,
                updated_at=NOW,
            )
        )
        session.add(
            LearnerMemoryModel(
                id=f'MEMO{tag}'.ljust(26, '0'),
                account_id=account_id,
                category='explanation_preference',
                content=f'Prefere exemplos curtos {tag}.',
                content_search=f'prefere exemplos curtos {tag}',
                version=1,
                last_declared_at=NOW,
                created_at=NOW,
                updated_at=NOW,
            )
        )
        session.add(
            PushSubscriptionModel(
                id=f'PUSH{tag}'.ljust(26, '0'),
                account_id=account_id,
                endpoint=f'https://push.example.test/{tag}',
                p256dh_key=f'p256dh-secret-{tag}',
                auth_secret=f'auth-secret-{tag}',
                created_at=NOW,
                updated_at=NOW,
            )
        )
        session.commit()


class _FixedExportProvider:
    def __init__(self, records: dict[str, object]) -> None:
        self._records = records

    def export(self, account_id: str) -> dict[str, object]:
        return self._records


def _download_records(
    fixture: AccountSecurityFixture, sections: dict[str, dict[str, object]]
) -> Workbook:
    providers = {
        name: _FixedExportProvider(records) for name, records in sections.items()
    }

    def provide() -> dict[str, _FixedExportProvider]:
        return providers

    fixture.app.dependency_overrides[IdentityPipe.get_account_data_export_providers] = (
        provide
    )
    response = fixture.client.get(URL, headers=fixture.headers())
    assert response.status_code == 200, response.text
    return load_workbook(BytesIO(response.content))


class TestExportAccountDataController:
    def test_should_download_only_the_holder_data_without_secrets(
        self, account_security: AccountSecurityFixture
    ) -> None:
        fixture = account_security
        other = AccountFaker.fake()
        with fixture.database.transaction() as repositories:
            repositories.accounts.add(other)
        _store_records(fixture, fixture.account.id, 'A')
        _store_records(fixture, other.id, 'B')

        response = fixture.client.get(URL, headers=fixture.headers())

        assert response.status_code == 200, response.text
        assert response.headers['cache-control'] == 'no-store'
        assert response.headers['content-disposition'].startswith(
            'attachment; filename="shifu-meus-dados-'
        )
        assert response.headers['content-type'] == (
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        workbook = load_workbook(BytesIO(response.content))
        assert 'Conta' in workbook.sheetnames
        values = {
            title: [list(row) for row in workbook[title].iter_rows(values_only=True)]
            for title in workbook.sheetnames
        }
        assert ['E-mail', fixture.account.email] in values['Conta']
        assert values['Objetivos'][1][values['Objetivos'][0].index('Título')] == (
            'Objetivo A'
        )
        assert len(values['Objetivos']) == 2
        memories = values['Memórias do Mentor']
        assert memories[1][memories[0].index('Conteúdo')] == (
            'Prefere exemplos curtos A.'
        )
        assert values['Aparelhos com notificação'] == [
            ['Identificador', 'Criado em', 'Atualizado em'],
            ['PUSHA'.ljust(26, '0'), NOW.isoformat(), NOW.isoformat()],
        ]
        every_value = ' '.join(
            str(cell)
            for rows in values.values()
            for row in rows
            for cell in row
            if cell is not None
        )
        for secret in (
            'p256dh-secret',
            'auth-secret',
            'push.example.test',
            fixture.account.password_hash,
            'Objetivo B',
        ):
            assert secret not in every_value

    def test_should_reject_a_request_without_a_valid_session(
        self, account_security: AccountSecurityFixture
    ) -> None:
        fixture = account_security

        assert fixture.client.get(URL).status_code == 401
        assert (
            fixture.client.get(URL, headers=fixture.headers(version=3)).status_code
            == 401
        )

    def test_should_include_age_and_consent_without_the_guardian_email(
        self, account_security: AccountSecurityFixture
    ) -> None:
        fixture = account_security
        with fixture.database.transaction() as repositories:
            account = repositories.accounts.find_by_id(fixture.account.id)
            assert account is not None
            account.age_range = AccountAgeRange.TEEN
            account.privacy_policy_accepted_at = NOW
            account.privacy_policy_version = '1.1'
            repositories.accounts.update(account)
            repositories.guardian_consents.add(
                GuardianConsentFaker.fake(
                    account_id=account.id,
                    guardian_email='guardian@example.com',
                    status=GuardianConsentStatus.AUTHORIZED,
                    requested_at=NOW,
                )
            )

        response = fixture.client.get(URL, headers=fixture.headers())

        workbook = load_workbook(BytesIO(response.content))
        rows = [list(row) for row in workbook['Conta'].iter_rows(values_only=True)]
        assert ['Faixa de idade', 'teen'] in rows
        assert ['Política de privacidade aceita em', NOW.isoformat()] in rows
        assert ['Versão da política aceita', '1.1'] in rows
        assert ['Autorização do responsável em', NOW.isoformat()] in rows
        assert ['Versão da política na autorização', '1.1'] in rows
        every_value = ' '.join(
            str(cell)
            for title in workbook.sheetnames
            for row in workbook[title].iter_rows(values_only=True)
            for cell in row
        )
        assert 'guardian@example.com' not in every_value

    def test_should_leave_the_new_cells_empty_for_an_older_account(
        self, account_security: AccountSecurityFixture
    ) -> None:
        fixture = account_security

        response = fixture.client.get(URL, headers=fixture.headers())

        workbook = load_workbook(BytesIO(response.content))
        rows = [list(row) for row in workbook['Conta'].iter_rows(values_only=True)]
        assert ['Faixa de idade', None] in rows
        assert ['Autorização do responsável em', None] in rows

    def test_should_write_one_sheet_per_record_kind_with_portuguese_headers(
        self, account_security: AccountSecurityFixture
    ) -> None:
        workbook = _download_records(
            account_security,
            {
                'learning': {
                    'goals': [{'title': 'Python', 'created_at': '2026-11-01'}],
                    'practice_photos': [],
                },
                'gamification': {'profile': {'total_xp': 120, 'level': 2}},
            },
        )

        assert workbook.sheetnames == [
            'Sobre',
            'Conta',
            'Objetivos',
            'Fotos de prática',
            'Gamificação',
        ]
        account_rows = [
            list(row) for row in workbook['Conta'].iter_rows(values_only=True)
        ]
        assert ['E-mail', account_security.account.email] in account_rows
        goals = workbook['Objetivos']
        assert [cell.value for cell in goals[1]] == ['Título', 'Criado em']
        assert [cell.value for cell in goals[2]] == ['Python', '2026-11-01']
        assert workbook['Fotos de prática']['A1'].value == 'Nenhum registro.'
        assert workbook['Gamificação']['A2'].value == 120

    def test_should_keep_formula_like_text_and_nested_values_as_text(
        self, account_security: AccountSecurityFixture
    ) -> None:
        workbook = _download_records(
            account_security,
            {
                'intelligence': {
                    'mentor_messages': [
                        {
                            'content': '=HYPERLINK("http://evil.test")',
                            'role': 'learner\x07',
                        }
                    ],
                },
                'learning': {
                    'activity_attempts': [{'answers': {'choice': ['a', 'b']}}]
                },
            },
        )

        message = workbook['Mensagens com o Mentor']['A2']
        assert message.data_type == 's'
        assert message.value == '=HYPERLINK("http://evil.test")'
        assert workbook['Mensagens com o Mentor']['B2'].value == 'learner'
        assert workbook['Tentativas']['A2'].value == '{"choice": ["a", "b"]}'


@contextmanager
def _account_closing(fixture: AccountSecurityFixture) -> Generator[Event]:
    """Hold the account's exclusive lock, as a closure does, until released."""
    held, release = Event(), Event()

    def hold() -> None:
        with AccountActivityScope.exclusive(fixture.engine, fixture.account.id):
            held.set()
            release.wait(timeout=30)

    holder = Thread(target=hold)
    holder.start()
    try:
        assert held.wait(timeout=10)
        yield release
    finally:
        release.set()
        holder.join(timeout=10)


def _wait_until_a_request_queues_for_the_lock(
    fixture: AccountSecurityFixture,
) -> None:
    deadline = monotonic() + 4
    with fixture.engine.connect() as connection:
        while not connection.scalar(
            text(
                'SELECT count(*) FROM pg_locks '
                "WHERE locktype = 'advisory' AND NOT granted"
            )
        ):
            assert monotonic() < deadline, 'the request never queued for the lock'
            sleep(0.02)


class TestExportAccountDataControllerCancellation:
    @pytest.mark.parametrize('cancellations', [1, 3])
    def test_should_finish_the_lock_work_before_ending_a_cancelled_request(
        self, account_security: AccountSecurityFixture, cancellations: int
    ) -> None:
        fixture = account_security

        async def cancel_while_waiting(release: Event) -> None:
            async with AsyncClient(
                transport=ASGITransport(app=fixture.app),
                base_url='http://test',
                headers={**fixture.client.headers, **fixture.headers()},
            ) as http:
                request = asyncio.create_task(http.get(URL))
                # Poll the database off the event loop so the request progresses.
                await asyncio.to_thread(
                    _wait_until_a_request_queues_for_the_lock, fixture
                )
                started = monotonic()
                for _ in range(cancellations):
                    request.cancel()
                    await asyncio.sleep(0.05)

                assert not request.done(), 'the lock work was abandoned'
                # Waiting for the lock work must leave the event loop idle.
                cpu_before = process_time()
                await asyncio.sleep(1)
                assert process_time() - cpu_before < 0.5, 'the event loop was spinning'
                # Cancelling must neither drop the queued work nor block the loop
                # until the database gives up on the lock (five seconds).
                await asyncio.to_thread(
                    _wait_until_a_request_queues_for_the_lock, fixture
                )
                assert monotonic() - started < 3, 'the event loop was blocked'
                release.set()
                with pytest.raises(asyncio.CancelledError):
                    await request

        with _account_closing(fixture) as release:
            # The application's own event loop, as a real request uses.
            portal = fixture.client.portal
            assert portal is not None
            portal.call(cancel_while_waiting, release)

        # The cancelled request released what it acquired: closure can proceed.
        with AccountActivityScope.exclusive(fixture.engine, fixture.account.id):
            pass

    def test_should_keep_serving_while_a_cancelled_request_releases_the_lock(
        self, account_security: AccountSecurityFixture
    ) -> None:
        fixture = account_security
        headers = {**fixture.client.headers, **fixture.headers()}

        with slow_account_lock_release() as release:
            release.armed.set()
            portal = fixture.client.portal
            assert portal is not None
            portal.call(cancel_during_lock_release, fixture.app, headers, URL, release)

        with AccountActivityScope.exclusive(fixture.engine, fixture.account.id):
            pass
