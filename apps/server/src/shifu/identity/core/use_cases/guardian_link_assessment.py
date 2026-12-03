from datetime import datetime

from shifu.identity.core.domain.entities import Account, AccountActionToken
from shifu.identity.core.domain.enums import (
    AccountActionTokenStatus,
    AccountActionTokenType,
    AccountStatus,
    GuardianLinkResultStatus,
)
from shifu.identity.core.interfaces import IdentityDatabaseRepositories


class GuardianLinkAssessment:
    """Read one authorization link under the owner's account row lock."""

    @staticmethod
    def find_owner(
        repositories: IdentityDatabaseRepositories, token_hash: str
    ) -> str | None:
        return repositories.account_action_tokens.find_account_id_by_hash_and_type(
            token_hash, AccountActionTokenType.GUARDIAN_AUTHORIZATION
        )

    @staticmethod
    def assess(
        repositories: IdentityDatabaseRepositories,
        account_id: str,
        token_hash: str,
        now: datetime,
    ) -> tuple[GuardianLinkResultStatus, Account | None, AccountActionToken | None]:
        # Account first, then link: the same order as closure and new requests.
        account = repositories.accounts.find_by_id_for_update(account_id)
        token = repositories.account_action_tokens.find_by_hash(token_hash)
        if (
            account is None
            or account.status is AccountStatus.DELETED
            or token is None
            or token.type is not AccountActionTokenType.GUARDIAN_AUTHORIZATION
        ):
            return GuardianLinkResultStatus.INVALID, None, None

        results = {
            AccountActionTokenStatus.USED: GuardianLinkResultStatus.USED,
            AccountActionTokenStatus.INVALIDATED: GuardianLinkResultStatus.INVALID,
            AccountActionTokenStatus.EXPIRED: GuardianLinkResultStatus.EXPIRED,
        }
        result = results.get(token.status)
        if result is None and now >= token.expires_at:
            result = GuardianLinkResultStatus.EXPIRED
        if result is None and account.status is not AccountStatus.AWAITING_GUARDIAN:
            result = GuardianLinkResultStatus.INVALID
        if result is None and not account.is_awaiting_guardian(now):
            result = GuardianLinkResultStatus.EXPIRED
        return result or GuardianLinkResultStatus.VALID, account, token
