from typing import ClassVar

from shifu.identity.core.interfaces import IdentityDatabase
from shifu.identity.core.use_cases.guardian_confirmation_dispatch import (
    GuardianConfirmationDispatch,
)


class RequeuePendingGuardianConfirmationsUseCase:
    """Retry one page of guardian confirmations Communication has not accepted."""

    PAGE_SIZE: ClassVar[int] = 100

    def __init__(
        self,
        identity_database: IdentityDatabase,
        confirmation_dispatch: GuardianConfirmationDispatch,
    ) -> None:
        self._identity_database = identity_database
        self._confirmation_dispatch = confirmation_dispatch

    def execute(self, after_account_id: str | None = None) -> str | None:
        """Return the cursor of the next page, or ``None`` after the last one."""
        with self._identity_database.transaction() as repositories:
            consents = (
                repositories.guardian_consents.find_many_with_pending_confirmation(
                    after_account_id, self.PAGE_SIZE
                )
            )
        for consent in consents:
            if consent.revocation_link_envelope is not None:
                self._confirmation_dispatch.execute(
                    consent.account_id,
                    consent.guardian_email,
                    consent.revocation_link_envelope,
                )
        if len(consents) < self.PAGE_SIZE:
            return None
        return consents[-1].account_id
