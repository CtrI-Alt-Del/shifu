from datetime import datetime, timedelta
from math import ceil
from typing import ClassVar

from shifu.identity.core.domain.enums import AccountActionTokenType
from shifu.identity.core.interfaces import IdentityDatabaseRepositories


class GuardianRequestWindow:
    """The interval and daily limit between accepted guardian requests."""

    COOLDOWN: ClassVar[timedelta] = timedelta(seconds=60)
    LIMIT_PERIOD: ClassVar[timedelta] = timedelta(hours=24)
    SEND_LIMIT: ClassVar[int] = 5

    @classmethod
    def cooldown_seconds(
        cls,
        repositories: IdentityDatabaseRepositories,
        account_id: str,
        now: datetime,
    ) -> int:
        latest = repositories.account_action_tokens.find_latest_by_account_id_and_type(
            account_id, AccountActionTokenType.GUARDIAN_AUTHORIZATION
        )
        if latest is None or now >= latest.issued_at + cls.COOLDOWN:
            return 0
        return max(1, ceil((latest.issued_at + cls.COOLDOWN - now).total_seconds()))

    @classmethod
    def sends_remaining(
        cls,
        repositories: IdentityDatabaseRepositories,
        account_id: str,
        now: datetime,
    ) -> int:
        sent = repositories.account_action_tokens.count_issued_since(
            account_id,
            AccountActionTokenType.GUARDIAN_AUTHORIZATION,
            now - cls.LIMIT_PERIOD,
        )
        return max(0, cls.SEND_LIMIT - sent)

    @classmethod
    def limit_seconds(
        cls,
        repositories: IdentityDatabaseRepositories,
        account_id: str,
        now: datetime,
    ) -> int:
        """Seconds until the oldest send inside the period leaves it."""
        tokens = repositories.account_action_tokens.find_many_by_account_id_and_type(
            account_id, AccountActionTokenType.GUARDIAN_AUTHORIZATION
        )
        inside = [
            token.issued_at
            for token in tokens
            if token.issued_at > now - cls.LIMIT_PERIOD
        ]
        if not inside:
            return 0
        return max(1, ceil((min(inside) + cls.LIMIT_PERIOD - now).total_seconds()))
