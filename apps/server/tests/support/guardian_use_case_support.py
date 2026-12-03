"""Mocked ports shared by the guardian-consent use-case tests."""

from datetime import UTC, datetime, timedelta
from unittest.mock import create_autospec

from shifu.fakers.identity.entities import AccountFaker
from shifu.identity.core.domain.entities import Account, AccountActionToken
from shifu.identity.core.domain.enums import (
    AccountActionTokenStatus,
    AccountActionTokenType,
    AccountAgeRange,
    AccountStatus,
    DeliveryQueueStatus,
)
from shifu.identity.core.interfaces import (
    ActionTokenProvider,
    ClosureNoticeSealProvider,
    DeliveryQueueResult,
    GuardianConfirmationSealProvider,
    GuardianConsentDeliveryGateway,
    IdentityDatabase,
    IdentityDatabaseRepositories,
)
from shifu.identity.core.use_cases import ClosureNoticeDispatch
from shifu.shared.core.interfaces import ClockProvider, IdentifierProvider

NOW = datetime(2026, 12, 2, 12, 0, tzinfo=UTC)
ACCOUNT_ID = '01JACCOUNT000000000000000001'


class GuardianPorts:
    def __init__(self) -> None:
        self.database = create_autospec(IdentityDatabase, instance=True)
        self.repositories = create_autospec(IdentityDatabaseRepositories, instance=True)
        self.database.transaction.return_value.__enter__.return_value = (
            self.repositories
        )
        closure = self.database.account_closure_transaction.return_value
        closure.__enter__.return_value = self.repositories
        self.clock = create_autospec(ClockProvider, instance=True)
        self.clock.now.return_value = NOW
        self.ids = create_autospec(IdentifierProvider, instance=True)
        self.ids.generate.side_effect = [
            f'01JGENERATED0000000000000{index}' for index in range(1, 6)
        ]
        self.tokens = create_autospec(ActionTokenProvider, instance=True)
        self.tokens.generate.return_value = 'raw-token'
        self.tokens.hash.side_effect = self._hash
        self.gateway = create_autospec(GuardianConsentDeliveryGateway, instance=True)
        queued = DeliveryQueueResult(status=DeliveryQueueStatus.QUEUED)
        self.gateway.queue_authorization_request.return_value = queued
        self.gateway.queue_authorization_confirmation.return_value = queued
        self.gateway.queue_closure_notice.return_value = queued
        self.seal = create_autospec(ClosureNoticeSealProvider, instance=True)
        self.seal.seal.return_value = 'sealed-notice'
        self.dispatch = create_autospec(ClosureNoticeDispatch, instance=True)
        self.confirmation_seal = create_autospec(
            GuardianConfirmationSealProvider, instance=True
        )
        self.confirmation_seal.seal.return_value = 'sealed-confirmation'
        self.confirmation_seal.open.return_value = (
            '01JGENERATED00000000000001',
            'raw-token',
            'Ana',
        )
        self.repositories.external_effect_receipts.has_unresolved_for_account_id.return_value = False

    @staticmethod
    def _hash(value: str) -> str:
        return f'hash:{value}'

    def given_account(
        self, status: AccountStatus = AccountStatus.AWAITING_GUARDIAN
    ) -> Account:
        account = AccountFaker.fake(
            id=ACCOUNT_ID,
            display_name='Ana',
            email='ana@x.com',
            status=status,
            access_version=2,
            age_range=AccountAgeRange.TEEN,
            created_at=NOW - timedelta(days=1),
        )
        self.repositories.accounts.find_by_id.return_value = account
        self.repositories.accounts.find_by_id_for_update.return_value = account
        return account

    def given_link(
        self,
        status: AccountActionTokenStatus = AccountActionTokenStatus.PENDING,
        expires_at: datetime = NOW + timedelta(days=7),
    ) -> AccountActionToken:
        token = AccountActionToken(
            id='01JGUARDIANTOKEN0000000000001',
            account_id=ACCOUNT_ID,
            type=AccountActionTokenType.GUARDIAN_AUTHORIZATION,
            status=status,
            token_hash='hash:link',  # noqa: S106
            issued_at=NOW - timedelta(minutes=5),
            expires_at=expires_at,
            updated_at=NOW - timedelta(minutes=5),
            communication_id='01JGUARDIANCOMMUNICATION00001',
        )
        links = self.repositories.account_action_tokens
        links.find_account_id_by_hash_and_type.return_value = ACCOUNT_ID
        links.find_by_hash.return_value = token
        return token

    def events(self) -> list[object]:
        return [call.args[0] for call in self.repositories.events.add.call_args_list]
