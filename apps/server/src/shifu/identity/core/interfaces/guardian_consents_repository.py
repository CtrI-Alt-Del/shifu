from typing import Protocol

from shifu.identity.core.domain.entities import GuardianConsent


class GuardianConsentsRepository(Protocol):
    def find_by_account_id(self, account_id: str) -> GuardianConsent | None: ...

    def find_by_revocation_token_hash(
        self, token_hash: str
    ) -> GuardianConsent | None: ...

    def add(self, consent: GuardianConsent) -> None: ...

    def update(self, consent: GuardianConsent) -> None: ...

    def remove_by_account_id(self, account_id: str) -> None: ...

    def find_many_with_pending_confirmation(
        self, after_account_id: str | None, limit: int
    ) -> list[GuardianConsent]:
        """Pending copies ordered by account ID, strictly after the cursor."""
        ...

    def clear_revocation_link_envelope(self, account_id: str) -> None: ...
