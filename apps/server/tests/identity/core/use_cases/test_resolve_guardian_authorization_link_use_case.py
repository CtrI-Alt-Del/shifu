from datetime import timedelta

import pytest
from tests.support.guardian_use_case_support import NOW, GuardianPorts

from shifu.identity.core.domain.enums import (
    AccountActionTokenStatus,
    AccountStatus,
    GuardianLinkResultStatus,
)
from shifu.identity.core.domain.structures import GuardianLinkResolution
from shifu.identity.core.use_cases import ResolveGuardianAuthorizationLinkUseCase


class TestResolveGuardianAuthorizationLinkUseCase:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.ports = GuardianPorts()
        self.ports.given_account()
        self.subject = ResolveGuardianAuthorizationLinkUseCase(
            self.ports.database, self.ports.clock, self.ports.tokens
        )

    def test_should_return_only_the_teen_name_and_email_for_a_valid_link(
        self,
    ) -> None:
        self.ports.given_link()

        assert self.subject.execute('link') == GuardianLinkResolution(
            result=GuardianLinkResultStatus.VALID,
            display_name='Ana',
            email='ana@x.com',
        )

    @pytest.mark.parametrize(
        ('status', 'expired', 'expected'),
        [
            (AccountActionTokenStatus.PENDING, True, 'expired'),
            (AccountActionTokenStatus.EXPIRED, False, 'expired'),
            (AccountActionTokenStatus.USED, False, 'used'),
            (AccountActionTokenStatus.INVALIDATED, False, 'invalid'),
        ],
    )
    def test_should_distinguish_unusable_links_without_account_data(
        self,
        status: AccountActionTokenStatus,
        expired: bool,
        expected: str,
    ) -> None:
        self.ports.given_link(
            status, expires_at=NOW if expired else NOW + timedelta(days=7)
        )

        assert self.subject.execute('link') == GuardianLinkResolution(
            result=GuardianLinkResultStatus(expected)
        )

    def test_should_report_an_unknown_link_as_invalid(self) -> None:
        links = self.ports.repositories.account_action_tokens
        links.find_account_id_by_hash_and_type.return_value = None

        assert self.subject.execute('link').result is GuardianLinkResultStatus.INVALID

    def test_should_report_a_link_of_a_closed_account_as_invalid(self) -> None:
        self.ports.given_link()
        self.ports.given_account(AccountStatus.DELETED)

        assert self.subject.execute('link') == GuardianLinkResolution(
            result=GuardianLinkResultStatus.INVALID
        )
