from typing import Protocol


class ClosureNoticeSealProvider(Protocol):
    """Protect the name and e-mail a closure notice needs until it is queued."""

    def seal(self, display_name: str, email: str) -> str: ...

    def open(self, envelope: str) -> tuple[str, str]:
        """Return ``(display_name, email)``."""
        ...
