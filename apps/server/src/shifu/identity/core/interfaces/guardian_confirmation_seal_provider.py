from typing import Protocol


class GuardianConfirmationSealProvider(Protocol):
    """Protect the confirmation e-mail's data until Communication accepts it."""

    def seal(
        self, communication_id: str, revocation_token: str, display_name: str
    ) -> str: ...

    def open(self, envelope: str) -> tuple[str, str, str]:
        """Return ``(communication_id, revocation_token, display_name)``."""
        ...
