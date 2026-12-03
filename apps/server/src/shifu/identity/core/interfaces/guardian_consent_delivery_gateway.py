from datetime import datetime
from typing import Protocol

from shifu.identity.core.domain.enums import DeliveryQueueStatus
from shifu.shared.core.domain.structures import structure


@structure
class GuardianAuthorizationDelivery:
    communication_id: str
    identity_action_token_id: str
    account_id: str
    guardian_email: str
    display_name: str
    authorization_token: str
    expires_at: datetime


@structure
class GuardianConfirmationDelivery:
    communication_id: str
    account_id: str
    guardian_email: str
    display_name: str
    revocation_token: str


@structure
class AccountClosureNoticeDelivery:
    """Carries no account identifier: the notice outlives the closed account."""

    communication_id: str
    erasure_id: str
    recipient_email: str
    display_name: str
    expires_at: datetime


@structure
class DeliveryQueueResult:
    status: DeliveryQueueStatus


class GuardianConsentDeliveryGateway(Protocol):
    """Queue the guardian-consent messages after commit, never raising."""

    def queue_authorization_request(
        self, request: GuardianAuthorizationDelivery
    ) -> DeliveryQueueResult: ...

    def queue_authorization_confirmation(
        self, request: GuardianConfirmationDelivery
    ) -> DeliveryQueueResult: ...

    def queue_closure_notice(
        self, request: AccountClosureNoticeDelivery
    ) -> DeliveryQueueResult: ...
