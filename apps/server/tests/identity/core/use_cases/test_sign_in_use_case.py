from unittest.mock import create_autospec

import pytest

from shifu.fakers.identity.entities import AccountFaker
from shifu.identity.core.domain.enums import AccountAccess, AccountStatus
from shifu.identity.core.domain.errors import InvalidCredentialsError
from shifu.identity.core.domain.structures import AuthCredentials
from shifu.identity.core.interfaces import (
    IdentityDatabase,
    IdentityDatabaseRepositories,
    PasswordHashingProvider,
)
from shifu.identity.core.use_cases import SignInUseCase


class TestSignInUseCase:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.database = create_autospec(IdentityDatabase, instance=True)
        self.repositories = create_autospec(IdentityDatabaseRepositories, instance=True)
        self.database.transaction.return_value.__enter__.return_value = (
            self.repositories
        )
        self.hasher = create_autospec(PasswordHashingProvider, instance=True)
        self.hasher.verify.return_value = True
        self.subject = SignInUseCase(self.database, self.hasher)
        self.credentials = AuthCredentials(
            email='learner@example.com',
            password='secret123',  # noqa: S106
        )

    @pytest.mark.parametrize(
        ('status', 'access'),
        [
            (AccountStatus.ACTIVE, AccountAccess.PROTECTED),
            (AccountStatus.PENDING_CONFIRMATION, AccountAccess.ACTIVATION_ONLY),
            (AccountStatus.AWAITING_GUARDIAN, AccountAccess.GUARDIAN_PENDING),
        ],
    )
    def test_should_grant_the_access_allowed_by_the_account_status(
        self, status: AccountStatus, access: AccountAccess
    ) -> None:
        self.repositories.accounts.find_non_deleted_by_email.return_value = (
            AccountFaker.fake(status=status)
        )

        assert self.subject.execute(self.credentials).access is access

    def test_should_reject_a_wrong_password_for_an_account_awaiting_a_guardian(
        self,
    ) -> None:
        self.repositories.accounts.find_non_deleted_by_email.return_value = (
            AccountFaker.fake(status=AccountStatus.AWAITING_GUARDIAN)
        )
        self.hasher.verify.return_value = False

        with pytest.raises(InvalidCredentialsError):
            self.subject.execute(self.credentials)
