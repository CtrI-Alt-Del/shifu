from typing import Protocol


class AccountDataExportProvider(Protocol):
    """Read one module's personal data about an account, for the holder's copy."""

    def export(self, account_id: str) -> dict[str, object]:
        """Return JSON-ready records grouped by a name the holder can read.

        Secrets, encrypted content and internal search or retry fields stay out.
        """
        ...
