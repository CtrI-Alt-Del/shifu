from datetime import UTC, datetime
from io import BytesIO

from openpyxl import load_workbook
from openpyxl.workbook.workbook import Workbook

from sqlalchemy.orm import Session

from shifu.communication.database.sqlalchemy.models import PushSubscriptionModel
from shifu.fakers.identity.entities import AccountFaker, GuardianConsentFaker
from shifu.identity.core.domain.enums import AccountAgeRange, GuardianConsentStatus
from shifu.identity.pipes import IdentityPipe
from shifu.intelligence.database.sqlalchemy.models import LearnerMemoryModel
from shifu.learning.database.sqlalchemy.models import GoalModel
from tests.fixtures.account_security_fixture import AccountSecurityFixture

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
