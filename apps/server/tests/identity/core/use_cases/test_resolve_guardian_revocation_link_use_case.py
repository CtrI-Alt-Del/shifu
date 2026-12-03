import pytest
from tests.support.guardian_use_case_support import GuardianPorts

from shifu.fakers.identity.entities import GuardianConsentFaker
from shifu.identity.core.domain.enums import (
    AccountStatus,
    GuardianConsentStatus,
    GuardianLinkResultStatus,
)
from shifu.identity.core.domain.structures import GuardianLinkResolution
from shifu.identity.core.use_cases import ResolveGuardianRevocationLinkUseCase


class TestResolveGuardianRevocationLinkUseCase:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.ports = GuardianPorts()
        self.ports.given_account(AccountStatus.ACTIVE)
        self.consents = self.ports.repositories.guardian_consents
        self.consents.find_by_revocation_token_hash.return_value = (
            GuardianConsentFaker.fake(status=GuardianConsentStatus.AUTHORIZED)
        )
        self.subject = ResolveGuardianRevocationLinkUseCase(
            self.ports.database, self.ports.tokens
        )

    def test_should_return_only_the_teen_name(self) -> None:
        assert self.subject.execute('link') == GuardianLinkResolution(
            result=GuardianLinkResultStatus.VALID, display_name='Ana'
        )
        self.consents.find_by_revocation_token_hash.assert_called_once_with('hash:link')

    @pytest.mark.parametrize('case', ['unknown-link', 'closed-account'])
    def test_should_report_an_unusable_link_as_invalid(self, case: str) -> None:
        if case == 'unknown-link':
            self.consents.find_by_revocation_token_hash.return_value = None
        else:
            self.ports.given_account(AccountStatus.DELETED)

        assert self.subject.execute('link') == GuardianLinkResolution(
            result=GuardianLinkResultStatus.INVALID
        )
