from datetime import UTC, datetime
from unittest.mock import create_autospec

import pytest

from shifu.fakers.identity.entities import AccountFaker, GuardianConsentFaker
from shifu.identity.core.domain.enums import AccountAgeRange, GuardianConsentStatus
from shifu.identity.core.interfaces import (
    AccountDataWorkbookProvider,
    IdentityDatabase,
    IdentityDatabaseRepositories,
)
from shifu.identity.core.use_cases import ExportAccountDataUseCase
from shifu.shared.core.domain.errors import AuthorizationError
from shifu.shared.core.domain.structures import AuthenticatedUser
from shifu.shared.core.interfaces import AccountDataExportProvider, ClockProvider


class TestExportAccountDataUseCase:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.database = create_autospec(IdentityDatabase, instance=True)
        self.repositories = create_autospec(IdentityDatabaseRepositories, instance=True)
        self.database.transaction.return_value.__enter__.return_value = (
            self.repositories
        )
        self.now = datetime(2026, 11, 24, 12, tzinfo=UTC)
        self.clock = create_autospec(ClockProvider, instance=True)
        self.clock.now.return_value = self.now
        self.account = AccountFaker.fake(access_version=4)
        self.repositories.accounts.find_by_id.return_value = self.account
        self.repositories.guardian_consents.find_by_account_id.return_value = None
        self.user = AuthenticatedUser(
            account_id=self.account.id,
            display_name=self.account.display_name,
            time_zone=self.account.time_zone,
            session_id='session-a',
            token_access_version=4,
            account_access_version=4,
        )
        self.learning = create_autospec(AccountDataExportProvider, instance=True)
        self.learning.export.return_value = {'goals': [{'title': 'Python'}]}
        self.gamification = create_autospec(AccountDataExportProvider, instance=True)
        self.gamification.export.return_value = {'profile': None}
        self.workbook = create_autospec(AccountDataWorkbookProvider, instance=True)
        self.workbook.render.return_value = b'xlsx-bytes'
        self.subject = ExportAccountDataUseCase(
            self.database,
            {'learning': self.learning, 'gamification': self.gamification},
            self.workbook,
            self.clock,
        )

    def test_should_join_the_account_and_every_module_section(self) -> None:
        assert self.subject.execute(self.user) == b'xlsx-bytes'

        document = self.workbook.render.call_args.args[0]
        assert document['format_version'] == 1
        assert document['generated_at'] == self.now.isoformat()
        account = document['account']
        assert isinstance(account, dict)
        assert account['account_id'] == self.account.id
        assert account['email'] == self.account.email
        assert 'password_hash' not in account
        assert document['learning'] == {'goals': [{'title': 'Python'}]}
        assert document['gamification'] == {'profile': None}
        self.learning.export.assert_called_once_with(self.account.id)
        self.gamification.export.assert_called_once_with(self.account.id)
        self.repositories.accounts.update.assert_not_called()

    def test_should_read_no_module_when_the_access_is_not_valid(self) -> None:
        self.user = AuthenticatedUser(
            account_id=self.account.id,
            display_name=self.account.display_name,
            time_zone=self.account.time_zone,
            session_id='session-a',
            token_access_version=3,
            account_access_version=3,
        )

        with pytest.raises(AuthorizationError):
            self.subject.execute(self.user)

        self.learning.export.assert_not_called()
        self.gamification.export.assert_not_called()
        self.workbook.render.assert_not_called()

    def test_should_include_age_and_consent_without_the_guardian_email(self) -> None:
        self.account.age_range = AccountAgeRange.TEEN
        self.account.privacy_policy_accepted_at = self.now
        self.account.privacy_policy_version = '1.1'
        self.repositories.guardian_consents.find_by_account_id.return_value = (
            GuardianConsentFaker.fake(
                account_id=self.account.id,
                guardian_email='guardian@example.com',
                status=GuardianConsentStatus.AUTHORIZED,
                requested_at=self.now,
            )
        )

        self.subject.execute(self.user)

        document = self.workbook.render.call_args.args[0]
        account = document['account']
        assert account['age_range'] == 'teen'
        assert account['privacy_policy_accepted_at'] == self.now.isoformat()
        assert account['privacy_policy_version'] == '1.1'
        assert account['guardian_authorized_at'] == self.now.isoformat()
        assert account['guardian_consent_policy_version'] == '1.1'
        assert 'guardian@example.com' not in str(document)

    def test_should_leave_age_and_consent_empty_for_an_older_account(self) -> None:
        self.subject.execute(self.user)

        account = self.workbook.render.call_args.args[0]['account']
        assert account['age_range'] is None
        assert account['privacy_policy_accepted_at'] is None
        assert account['privacy_policy_version'] is None
        assert account['guardian_authorized_at'] is None
        assert account['guardian_consent_policy_version'] is None
