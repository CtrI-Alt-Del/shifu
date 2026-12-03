from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import urlencode

from shifu.communication.core.domain.enums import (
    CommunicationChannel,
    CommunicationType,
)
from shifu.communication.core.domain.structures import (
    CommunicationRequest,
    MessageTemplateValues,
)
from shifu.communication.core.use_cases import QueueCommunicationUseCase
from shifu.identity.core.domain.enums import DeliveryQueueStatus
from shifu.identity.core.interfaces import DeliveryQueueResult

if TYPE_CHECKING:
    from collections.abc import Callable

    from shifu.communication.core.interfaces import (
        CommunicationDatabase,
        SecretEnvelopeProvider,
    )
    from shifu.identity.core.interfaces import (
        AccountClosureNoticeDelivery,
        GuardianAuthorizationDelivery,
        GuardianConfirmationDelivery,
    )
    from shifu.shared.core.interfaces import (
        AccountActivityProvider,
        ClockProvider,
        IdentifierProvider,
    )


class GuardianConsentDeliveryWorkflow:
    """Compose Identity's guardian-consent output port with Communication."""

    def __init__(
        self,
        communication_database: CommunicationDatabase,
        id_provider: IdentifierProvider,
        clock_provider: ClockProvider,
        secret_envelope_provider: SecretEnvelopeProvider,
        account_activity_provider: AccountActivityProvider,
        action_origin: str,
    ) -> None:
        self._queue = QueueCommunicationUseCase(
            communication_database=communication_database,
            id_provider=id_provider,
            clock_provider=clock_provider,
            secret_envelope_provider=secret_envelope_provider,
            account_activity_provider=account_activity_provider,
        )
        self._action_origin = action_origin.rstrip('/')

    def queue_authorization_request(
        self, request: GuardianAuthorizationDelivery
    ) -> DeliveryQueueResult:
        return self._attempt(
            lambda: CommunicationRequest(
                communication_id=request.communication_id,
                identity_action_token_id=request.identity_action_token_id,
                account_id=request.account_id,
                type=CommunicationType.GUARDIAN_AUTHORIZATION_REQUEST,
                channel=CommunicationChannel.EMAIL,
                recipient_email=request.guardian_email,
                recipient_name=None,
                message_values=MessageTemplateValues(
                    display_name=request.display_name,
                    action_url=self._url(
                        '/guardian-consent', request.authorization_token
                    ),
                    expires_at=request.expires_at,
                ),
                idempotency_key=request.communication_id,
                expires_at=request.expires_at,
            )
        )

    def queue_authorization_confirmation(
        self, request: GuardianConfirmationDelivery
    ) -> DeliveryQueueResult:
        return self._attempt(
            lambda: CommunicationRequest(
                communication_id=request.communication_id,
                identity_action_token_id=None,
                account_id=request.account_id,
                type=CommunicationType.GUARDIAN_AUTHORIZATION_CONFIRMATION,
                channel=CommunicationChannel.EMAIL,
                recipient_email=request.guardian_email,
                recipient_name=None,
                message_values=MessageTemplateValues(
                    display_name=request.display_name,
                    action_url=self._url(
                        '/guardian-consent/revoke', request.revocation_token
                    ),
                ),
                idempotency_key=request.communication_id,
            )
        )

    def queue_closure_notice(
        self, request: AccountClosureNoticeDelivery
    ) -> DeliveryQueueResult:
        return self._attempt(
            lambda: CommunicationRequest(
                communication_id=request.communication_id,
                identity_action_token_id=None,
                account_id=None,
                type=CommunicationType.ACCOUNT_CLOSURE_NOTICE,
                channel=CommunicationChannel.EMAIL,
                recipient_email=request.recipient_email,
                recipient_name=None,
                message_values=MessageTemplateValues(display_name=request.display_name),
                idempotency_key=f'account-closure-notice:{request.erasure_id}',
                expires_at=request.expires_at,
            )
        )

    def _attempt(
        self, build: Callable[[], CommunicationRequest]
    ) -> DeliveryQueueResult:
        try:
            self._queue.execute(build())
        except Exception:  # noqa: BLE001 - queue failure is a recoverable state.
            return DeliveryQueueResult(status=DeliveryQueueStatus.DELIVERY_UNAVAILABLE)
        return DeliveryQueueResult(status=DeliveryQueueStatus.QUEUED)

    def _url(self, path: str, token: str) -> str:
        return f'{self._action_origin}{path}?{urlencode({"token": token})}'
