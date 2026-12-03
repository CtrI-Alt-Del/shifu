from shifu.identity.core.domain.enums import DeliveryQueueStatus
from shifu.identity.core.interfaces import (
    GuardianConfirmationDelivery,
    GuardianConfirmationSealProvider,
    GuardianConsentDeliveryGateway,
    IdentityDatabase,
)


class GuardianConfirmationDispatch:
    """Queue a sealed guardian confirmation and forget it once it is accepted."""

    def __init__(
        self,
        identity_database: IdentityDatabase,
        confirmation_seal_provider: GuardianConfirmationSealProvider,
        delivery_gateway: GuardianConsentDeliveryGateway,
    ) -> None:
        self._identity_database = identity_database
        self._confirmation_seal_provider = confirmation_seal_provider
        self._delivery_gateway = delivery_gateway

    def execute(self, account_id: str, guardian_email: str, envelope: str) -> None:
        """Never raise: the consent is committed and the sweep retries the e-mail."""
        try:
            self._queue(account_id, guardian_email, envelope)
        except Exception:  # noqa: BLE001 - the sealed copy stays for the next sweep.
            return

    def _queue(self, account_id: str, guardian_email: str, envelope: str) -> None:
        communication_id, revocation_token, display_name = (
            self._confirmation_seal_provider.open(envelope)
        )
        # The sealed ID keeps every retry the same request, never a second e-mail.
        result = self._delivery_gateway.queue_authorization_confirmation(
            GuardianConfirmationDelivery(
                communication_id=communication_id,
                account_id=account_id,
                guardian_email=guardian_email,
                display_name=display_name,
                revocation_token=revocation_token,
            )
        )
        if result.status is not DeliveryQueueStatus.QUEUED:
            return

        with self._identity_database.transaction() as repositories:
            repositories.guardian_consents.clear_revocation_link_envelope(account_id)
