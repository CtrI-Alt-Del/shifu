from datetime import UTC, datetime
from io import BytesIO

from openpyxl import load_workbook

from sqlalchemy.orm import Session

from shifu.communication.database.sqlalchemy.models import PushSubscriptionModel
from shifu.fakers.identity.entities import AccountFaker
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
