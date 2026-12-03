from __future__ import annotations

from hashlib import sha256
from typing import TYPE_CHECKING, cast

from fastapi.testclient import TestClient
from sqlalchemy import update
from sqlalchemy.orm import Session

from shifu.app import FastAPIApp
from shifu.fakers.identity.entities import AccountFaker
from shifu.identity.core.domain.enums import (
    AccountActionTokenStatus,
    AccountActionTokenType,
    AccountAgeRange,
    AccountStatus,
)
from shifu.identity.database.sqlalchemy import SqlalchemyIdentityDatabase
from shifu.identity.database.sqlalchemy.models import AccountModel
from shifu.identity.pipes import IdentityPipe
from shifu.shared.constants import ENVIRONMENT

if TYPE_CHECKING:
    from httpx import Response

    from tests.fixtures.account_security_fixture import AccountSecurityFixture
    from tests.fixtures.guardian_consent_fixture import GuardianJourney
    from tests.fixtures.postgres_fixture import PostgresDatabase


class _SequenceActionTokenProvider:
    def __init__(self, *tokens: str) -> None:
        self._tokens = list(tokens)

    def generate(self) -> str:
        return self._tokens.pop(0)

    @staticmethod
    def hash(token: str) -> str:
        return sha256(token.encode('utf-8')).hexdigest()


class _FixedPendingHandleProvider:
    def generate(self) -> str:
        return 'B' * 43

    @staticmethod
    def hash(token: str) -> str:
        return sha256(token.encode('utf-8')).hexdigest()


class TestConfirmAccountController:
    def test_valid_token_activates_account_and_returns_safe_profile(
        self,
        postgres_database: PostgresDatabase,
    ) -> None:
        action_token = 'A' * 43
        action_token_provider = _SequenceActionTokenProvider(action_token)
        pending_handle_provider = _FixedPendingHandleProvider()
        app = FastAPIApp.register(postgres_database.engine)
        app.dependency_overrides[IdentityPipe.get_action_token_provider] = lambda: (
            action_token_provider
        )
        app.dependency_overrides[
            IdentityPipe.get_pending_confirmation_handle_provider
        ] = lambda: pending_handle_provider

        with TestClient(
            app,
            headers={'x-shifu-bff-secret': ENVIRONMENT.bff_shared_secret},
        ) as client:
            registration = cast(
                'Response',
                client.post(  # pyright: ignore[reportUnknownMemberType]
                    '/identity/registrations',
                    json={
                        'display_name': 'Katherine Johnson',
                        'email': 'katherine@example.com',
                        'password': 'correct horse battery staple',
                        'age_range': 'adult',
                        'privacy_policy_accepted': True,
                        'privacy_policy_version': '1.1',
                    },
                ),
            )
            assert registration.status_code == 202

            response = cast(
                'Response',
                client.post(  # pyright: ignore[reportUnknownMemberType]
                    '/identity/email-confirmations',
                    json={'token': action_token},
                ),
            )

        assert response.status_code == 200
        body = response.json()

        assert body['result'] == 'activated'
        assert body['profile']['email'] == 'katherine@example.com'
        assert body['profile']['display_name'] == 'Katherine Johnson'
        assert body['access_version'] == 2

        database = SqlalchemyIdentityDatabase(engine=postgres_database.engine)
        with database.transaction() as repositories:
            account = repositories.accounts.find_non_deleted_by_email(
                'katherine@example.com'
            )
            assert account is not None
            assert account.status is AccountStatus.ACTIVE
            token_repository = repositories.account_action_tokens
            tokens = token_repository.find_many_by_account_id_and_type(
                account.id,
                AccountActionTokenType.EMAIL_CONFIRMATION,
            )
            assert len(tokens) == 1
            assert tokens[0].status is AccountActionTokenStatus.USED

    def test_malformed_token_is_rejected_before_use_case_execution(
        self,
        client: TestClient,
    ) -> None:
        response = cast(
            'Response',
            client.post(  # pyright: ignore[reportUnknownMemberType]
                '/identity/email-confirmations',
                json={'token': 'malformed'},
            ),
        )

        assert response.status_code == 422
        assert response.json()['code'] == 'invalid_input'

    def test_teen_confirmation_waits_for_the_guardian_without_activation(
        self, guardian_journey: GuardianJourney
    ) -> None:
        guardian_journey.register()
        token = guardian_journey.gateways.confirmations[-1].confirmation_token

        response = guardian_journey.post('email-confirmations', token=token)

        body = response.json()
        assert body['result'] == 'awaiting-guardian'
        assert body['profile']['email'] == 'ana@example.com'
        account = guardian_journey.account()
        assert account.status == 'awaiting-guardian'
        assert body['access_version'] == account.access_version
        assert 'identity/account.activated' not in guardian_journey.event_names()

    def test_bearer_of_an_account_awaiting_a_guardian_is_refused(
        self, account_security: AccountSecurityFixture
    ) -> None:
        fixture = account_security
        teen = AccountFaker.fake(
            status=AccountStatus.AWAITING_GUARDIAN,
            access_version=4,
            age_range=AccountAgeRange.TEEN,
        )
        with fixture.database.transaction() as repositories:
            repositories.accounts.add(teen)

        response = fixture.client.get(
            '/identity/accounts/me',
            headers=fixture.headers(account_id=teen.id),
        )

        assert response.status_code == 401

    def test_older_account_without_age_range_is_activated(
        self, account_security: AccountSecurityFixture
    ) -> None:
        fixture = account_security

        response = fixture.client.get(
            '/identity/accounts/me', headers=fixture.headers()
        )

        assert response.status_code == 200
        assert fixture.account.age_range is None

    def test_pending_account_from_before_the_age_range_confirms_and_signs_in(
        self, guardian_journey: GuardianJourney
    ) -> None:
        guardian_journey.register(age_range='adult')
        with Session(guardian_journey.engine) as session:
            session.execute(
                update(AccountModel).values(
                    age_range=None,
                    privacy_policy_accepted_at=None,
                    privacy_policy_version=None,
                )
            )
            session.commit()
        token = guardian_journey.gateways.confirmations[-1].confirmation_token

        confirmation = guardian_journey.post('email-confirmations', token=token)
        sign_in = guardian_journey.post(
            'sign-in',
            email='ana@example.com',
            password='correct horse battery staple',  # noqa: S106
        )

        assert confirmation.json()['result'] == 'activated'
        assert sign_in.json()['access'] == 'protected'
