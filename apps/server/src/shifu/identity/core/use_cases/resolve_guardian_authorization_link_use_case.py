from shifu.identity.core.domain.enums import GuardianLinkResultStatus
from shifu.identity.core.domain.structures import GuardianLinkResolution
from shifu.identity.core.interfaces import ActionTokenProvider, IdentityDatabase
from shifu.identity.core.use_cases.guardian_link_assessment import (
    GuardianLinkAssessment,
)
from shifu.shared.core.interfaces import ClockProvider


class ResolveGuardianAuthorizationLinkUseCase:
    def __init__(
        self,
        identity_database: IdentityDatabase,
        clock_provider: ClockProvider,
        action_token_provider: ActionTokenProvider,
    ) -> None:
        self._identity_database = identity_database
        self._clock_provider = clock_provider
        self._action_token_provider = action_token_provider

    def execute(self, token: str) -> GuardianLinkResolution:
        token_hash = self._action_token_provider.hash(token)
        now = self._clock_provider.now()

        with self._identity_database.transaction() as repositories:
            account_id = GuardianLinkAssessment.find_owner(repositories, token_hash)
            if account_id is None:
                return GuardianLinkResolution(result=GuardianLinkResultStatus.INVALID)

            result, account, _ = GuardianLinkAssessment.assess(
                repositories, account_id, token_hash, now
            )
            if result is not GuardianLinkResultStatus.VALID or account is None:
                return GuardianLinkResolution(result=result)
            return GuardianLinkResolution(
                result=result,
                display_name=account.display_name,
                email=account.email,
            )
