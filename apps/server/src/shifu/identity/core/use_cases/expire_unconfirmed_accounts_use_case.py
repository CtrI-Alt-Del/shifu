from datetime import datetime, timedelta
from typing import ClassVar, cast

from shifu.identity.core.domain.entities import Account, AccountActionToken
from shifu.identity.core.domain.enums import (
    AccountActionTokenStatus,
    AccountActionTokenType,
    AccountActionTokenCancellationReason,
    AccountStatus,
)
from shifu.identity.core.domain.events import (
    AccountActionTokenCancelledEvent,
    AccountActionTokenCancelledPayload,
    AccountExpiredEvent,
    AccountExpiredPayload,
    AccountExpiryRequestedEvent,
    AccountExpiryRequestedPayload,
)
from shifu.identity.core.interfaces import (
    ExpiringAccountsRepository,
    IdentityDatabase,
    IdentityDatabaseRepositories,
)
from shifu.shared.core.interfaces import ClockProvider


class ExpireUnconfirmedAccountsUseCase:
    ACCOUNT_LIFETIME: ClassVar[timedelta] = timedelta(days=7)
    GUARDIAN_CONSENT_LIFETIME: ClassVar[timedelta] = Account.GUARDIAN_CONSENT_LIFETIME
    MAX_BATCH_SIZE: ClassVar[int] = 100

    def __init__(
        self,
        identity_database: IdentityDatabase,
        clock_provider: ClockProvider,
    ) -> None:
        self._identity_database = identity_database
        self._clock_provider = clock_provider

    def execute(self, account_id: str | None = None) -> tuple[str, ...]:
        now = self._clock_provider.now()
        if account_id is None:
            return self._claim_expiry_batch(now)

        return self._expire_account(account_id, now)

    def _claim_expiry_batch(self, now: datetime) -> tuple[str, ...]:
        with self._identity_database.transaction() as repositories:
            accounts_repository = cast(
                'ExpiringAccountsRepository',
                repositories.accounts,
            )
            candidates = accounts_repository.find_many_pending_created_before(
                now - self.ACCOUNT_LIFETIME,
                limit=self.MAX_BATCH_SIZE,
            )[: self.MAX_BATCH_SIZE]
            remaining = self.MAX_BATCH_SIZE - len(candidates)
            if remaining > 0:
                candidates += (
                    repositories.accounts.find_many_awaiting_guardian_created_before(
                        now - self.GUARDIAN_CONSENT_LIFETIME,
                        limit=remaining,
                    )[:remaining]
                )
            account_ids: list[str] = []
            for account in candidates:
                if not self._is_due(account, now):
                    continue

                account_ids.append(account.id)
                repositories.events.add(
                    AccountExpiryRequestedEvent(
                        payload=AccountExpiryRequestedPayload(account_id=account.id)
                    )
                )

            return tuple(account_ids)

    def _expire_account(self, account_id: str, now: datetime) -> tuple[str, ...]:
        with self._identity_database.transaction() as repositories:
            account = repositories.accounts.find_by_id(account_id)
            if account is None or not self._is_due(account, now):
                return ()

            was_awaiting_guardian = account.status is AccountStatus.AWAITING_GUARDIAN
            account.expire(now)
            repositories.accounts.update(account)
            self._expire_links(
                repositories,
                account.id,
                AccountActionTokenType.EMAIL_CONFIRMATION,
                now,
            )
            if was_awaiting_guardian:
                self._remove_guardian_data(repositories, account.id, now)

            repositories.events.add(
                AccountExpiredEvent(
                    payload=AccountExpiredPayload(
                        account_id=account.id,
                        expired_at=now.isoformat(),
                    )
                )
            )
            return (account.id,)

    def _is_due(self, account: Account, now: datetime) -> bool:
        lifetimes = {
            AccountStatus.PENDING_CONFIRMATION: self.ACCOUNT_LIFETIME,
            AccountStatus.AWAITING_GUARDIAN: self.GUARDIAN_CONSENT_LIFETIME,
        }
        lifetime = lifetimes.get(account.status)
        return lifetime is not None and account.created_at + lifetime <= now

    def _expire_links(
        self,
        repositories: IdentityDatabaseRepositories,
        account_id: str,
        token_type: AccountActionTokenType,
        now: datetime,
    ) -> None:
        token_repository = repositories.account_action_tokens
        for token in token_repository.find_many_by_account_id_and_type(
            account_id, token_type
        ):
            if token.status is AccountActionTokenStatus.PENDING:
                token.expire(now)
                token_repository.update(token)
            self._add_cancellation_event(repositories, token)

    def _remove_guardian_data(
        self,
        repositories: IdentityDatabaseRepositories,
        account_id: str,
        now: datetime,
    ) -> None:
        token_type = AccountActionTokenType.GUARDIAN_AUTHORIZATION
        self._expire_links(repositories, account_id, token_type, now)
        repositories.account_action_tokens.remove_by_account_id_and_type(
            account_id, token_type
        )
        repositories.guardian_consents.remove_by_account_id(account_id)

    @staticmethod
    def _add_cancellation_event(
        repositories: IdentityDatabaseRepositories,
        confirmation_token: AccountActionToken,
    ) -> None:
        if confirmation_token.communication_id is None:
            return

        repositories.events.add(
            AccountActionTokenCancelledEvent(
                payload=AccountActionTokenCancelledPayload(
                    communication_id=confirmation_token.communication_id,
                    identity_action_token_id=confirmation_token.id,
                    reason=AccountActionTokenCancellationReason.EXPIRED,
                )
            )
        )
