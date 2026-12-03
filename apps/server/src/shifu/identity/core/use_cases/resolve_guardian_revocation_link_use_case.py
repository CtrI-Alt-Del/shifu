from shifu.identity.core.domain.enums import AccountStatus, GuardianLinkResultStatus
from shifu.identity.core.domain.structures import GuardianLinkResolution
from shifu.identity.core.interfaces import ActionTokenProvider, IdentityDatabase


class ResolveGuardianRevocationLinkUseCase:
    def __init__(
        self,
        identity_database: IdentityDatabase,
        action_token_provider: ActionTokenProvider,
    ) -> None:
        self._identity_database = identity_database
        self._action_token_provider = action_token_provider

    def execute(self, token: str) -> GuardianLinkResolution:
        token_hash = self._action_token_provider.hash(token)

        with self._identity_database.transaction() as repositories:
            consent = repositories.guardian_consents.find_by_revocation_token_hash(
                token_hash
            )
            account = (
                repositories.accounts.find_by_id(consent.account_id)
                if consent is not None
                else None
            )
            if account is None or account.status is not AccountStatus.ACTIVE:
                return GuardianLinkResolution(result=GuardianLinkResultStatus.INVALID)
            return GuardianLinkResolution(
                result=GuardianLinkResultStatus.VALID,
                display_name=account.display_name,
            )
