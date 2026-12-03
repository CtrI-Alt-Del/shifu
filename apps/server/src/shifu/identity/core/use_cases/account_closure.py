from collections.abc import Sequence
from datetime import datetime, timedelta
from hashlib import sha256
from typing import ClassVar
from uuid import UUID

from shifu.identity.core.domain.entities import Account
from shifu.identity.core.domain.enums import AccountDeletionReason, DeliveryQueueStatus
from shifu.identity.core.domain.errors import AccountDeletionNotAllowedError
from shifu.identity.core.domain.events import (
    AccountErasureRequestedEvent,
    AccountErasureRequestedPayload,
)
from shifu.identity.core.interfaces import (
    AccountClosureNoticeDelivery,
    ClosureNoticeSealProvider,
    GuardianConsentDeliveryGateway,
    IdentityDatabase,
    IdentityDatabaseRepositories,
)
from shifu.shared.core.interfaces import IdentifierProvider


class AccountClosure:
    """The coordinated account closure, run inside the owner's closure transaction."""

    ERASURE_DEADLINE: ClassVar[timedelta] = timedelta(hours=24)
    ERASURE_PARTICIPANTS: ClassVar[Sequence[str]] = (
        'identity-bff',
        'learning',
        'intelligence',
        'gamification',
        'communication',
    )
    IDENTITY_ACCOUNT_EVENT_NAMES: ClassVar[frozenset[str]] = frozenset(
        {
            'identity/account.activated',
            'identity/account.created',
            'identity/account.deleted',
            'identity/account-deletion.requested',
            'identity/account.display-name-changed',
            'identity.account-expiry-requested',
            'identity/account.expired',
            'identity/account.password-changed',
            'identity/email-confirmation.requested',
            'identity/account.password-recovered',
            'app/main-page.entered',
            'identity/password-recovery.requested',
        }
    )
    COMMUNICATION_EVENT_NAMES: ClassVar[frozenset[str]] = frozenset(
        {
            'communication/communication.queued',
            'communication.delivery-state-changed',
        }
    )

    def __init__(
        self, closure_notice_seal_provider: ClosureNoticeSealProvider | None = None
    ) -> None:
        self._closure_notice_seal_provider = closure_notice_seal_provider

    def close(
        self,
        repositories: IdentityDatabaseRepositories,
        account: Account,
        closed_at: datetime,
        erasure_id: UUID,
        reason: AccountDeletionReason = AccountDeletionReason.USER_REQUESTED,
    ) -> str | None:
        """Close the account and return the sealed closure notice, if one is owed."""
        if repositories.external_effect_receipts.has_unresolved_for_account_id(
            account.id
        ):
            raise AccountDeletionNotAllowedError

        envelope = None
        if reason is AccountDeletionReason.USER_REQUESTED:
            account.delete(closed_at)
        else:
            if self._closure_notice_seal_provider is None:
                raise AccountDeletionNotAllowedError
            envelope = self._closure_notice_seal_provider.seal(
                account.display_name, account.email
            )
            account.close_by_guardian(closed_at, reason)

        account.anonymize(
            replacement_email=self._replacement_email(account.id),
            updated_at=closed_at,
        )
        repositories.accounts.update(account)
        self._remove_account_records(repositories, account.id)
        repositories.account_erasures.add(
            erasure_id=erasure_id,
            account_id=account.id,
            closed_at=closed_at,
            due_at=closed_at + self.ERASURE_DEADLINE,
            participants=tuple(self.ERASURE_PARTICIPANTS),
        )
        if envelope is not None:
            repositories.account_erasures.set_closure_notice(erasure_id, envelope)
        repositories.events.add(
            AccountErasureRequestedEvent(
                payload=AccountErasureRequestedPayload(erasure_id=str(erasure_id))
            )
        )
        return envelope

    def _remove_account_records(
        self, repositories: IdentityDatabaseRepositories, account_id: str
    ) -> None:
        repositories.external_effect_receipts.remove_settled_for_account_id(account_id)
        communication_ids = (
            repositories.account_action_tokens.find_communication_ids_by_account_id(
                account_id
            )
        )
        for event_name in self.COMMUNICATION_EVENT_NAMES:
            repositories.events.remove_by_payload_values(
                event_name,
                'communication_id',
                communication_ids,
            )
        repositories.account_action_tokens.remove_by_account_id(account_id)
        repositories.guardian_consents.remove_by_account_id(account_id)
        repositories.account_browser_capabilities.revoke_by_account_id(account_id)
        repositories.events.remove_by_account_id_and_names(
            account_id,
            set(self.IDENTITY_ACCOUNT_EVENT_NAMES),
        )

    @staticmethod
    def _replacement_email(account_id: str) -> str:
        digest = sha256(account_id.encode('utf-8')).hexdigest()[:32]
        return f'closed-{digest}@invalid.local'


class ErasureIdentifier:
    """Express a generated ULID as the UUID that names one erasure."""

    _ALPHABET: ClassVar[str] = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'

    @classmethod
    def generate(cls, id_provider: IdentifierProvider) -> UUID:
        value = 0
        for character in id_provider.generate():
            value = value * 32 + cls._ALPHABET.index(character)
        # Consumers validate the RFC 4122 version and variant bits.
        return UUID(int=value, version=4)


class ClosureNoticeDispatch:
    """Queue a sealed closure notice and forget it once Communication accepts it."""

    # Two sweep intervals: copies this close to the deadline are erased unsent.
    DEADLINE_MARGIN: ClassVar[timedelta] = timedelta(minutes=30)

    def __init__(
        self,
        identity_database: IdentityDatabase,
        id_provider: IdentifierProvider,
        closure_notice_seal_provider: ClosureNoticeSealProvider,
        delivery_gateway: GuardianConsentDeliveryGateway,
    ) -> None:
        self._identity_database = identity_database
        self._id_provider = id_provider
        self._closure_notice_seal_provider = closure_notice_seal_provider
        self._delivery_gateway = delivery_gateway

    def execute(self, erasure_id: UUID, envelope: str, due_at: datetime) -> None:
        """Never raise: the closure is committed and the sweep retries this notice."""
        try:
            self._queue(erasure_id, envelope, due_at)
        except Exception:  # noqa: BLE001 - the sealed copy stays for the next sweep.
            return

    def _queue(self, erasure_id: UUID, envelope: str, due_at: datetime) -> None:
        display_name, email = self._closure_notice_seal_provider.open(envelope)
        result = self._delivery_gateway.queue_closure_notice(
            AccountClosureNoticeDelivery(
                communication_id=self._id_provider.generate(),
                erasure_id=str(erasure_id),
                recipient_email=email,
                display_name=display_name,
                expires_at=due_at,
            )
        )
        if result.status is not DeliveryQueueStatus.QUEUED:
            return

        with self._identity_database.transaction() as repositories:
            repositories.account_erasures.clear_closure_notice(erasure_id)
