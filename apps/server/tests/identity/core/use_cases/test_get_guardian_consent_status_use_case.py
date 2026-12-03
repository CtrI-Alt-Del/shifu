from datetime import timedelta

import pytest
from tests.support.guardian_use_case_support import ACCOUNT_ID, NOW, GuardianPorts

from shifu.fakers.identity.entities import GuardianConsentFaker
from shifu.identity.core.domain.enums import AccountStatus
from shifu.identity.core.domain.errors import GuardianConsentNotAllowedError
from shifu.identity.core.domain.structures import GuardianConsentStatusResult
from shifu.identity.core.use_cases import GetGuardianConsentStatusUseCase


class TestGetGuardianConsentStatusUseCase:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.ports = GuardianPorts()
        self.ports.given_account()
        links = self.ports.repositories.account_action_tokens
        links.find_email_confirmation_account_id_by_pending_handle_hash.return_value = (
            ACCOUNT_ID
        )
        links.find_latest_by_account_id_and_type.return_value = None
        links.count_issued_since.return_value = 0
        self.ports.repositories.guardian_consents.find_by_account_id.return_value = None
        self.subject = GetGuardianConsentStatusUseCase(
            self.ports.database, self.ports.clock, self.ports.tokens
        )

    def test_should_report_that_nothing_was_requested_yet(self) -> None:
        assert self.subject.execute('handle') == GuardianConsentStatusResult(
            state='not-requested',
            guardian_email=None,
            retry_after_seconds=0,
            sends_remaining=5,
        )

    @pytest.mark.parametrize(
        ('age', 'state', 'retry_after'), [(59, 'cooldown', 1), (60, 'sent', 0)]
    )
    def test_should_report_the_interval_since_the_last_send(
        self, age: int, state: str, retry_after: int
    ) -> None:
        link = self.ports.given_link()
        link.issued_at = NOW - timedelta(seconds=age)
        links = self.ports.repositories.account_action_tokens
        links.find_latest_by_account_id_and_type.return_value = link
        links.count_issued_since.return_value = 2
        self.ports.repositories.guardian_consents.find_by_account_id.return_value = (
            GuardianConsentFaker.fake()
        )

        result = self.subject.execute('handle')

        assert result.state == state
        assert result.retry_after_seconds == retry_after
        assert result.sends_remaining == 3
        assert result.guardian_email == 'guardian@example.com'

    def test_should_answer_neutrally_for_an_unknown_handle(self) -> None:
        links = self.ports.repositories.account_action_tokens
        links.find_email_confirmation_account_id_by_pending_handle_hash.return_value = (
            None
        )

        result = self.subject.execute('handle')

        assert result.state == 'not-requested'
        assert result.sends_remaining == 0
        self.ports.repositories.accounts.find_by_id.assert_not_called()

    @pytest.mark.parametrize(
        'status', [AccountStatus.ACTIVE, AccountStatus.PENDING_CONFIRMATION]
    )
    def test_should_refuse_an_account_that_is_not_awaiting_a_guardian(
        self, status: AccountStatus
    ) -> None:
        self.ports.given_account(status)

        with pytest.raises(GuardianConsentNotAllowedError):
            self.subject.execute('handle')
