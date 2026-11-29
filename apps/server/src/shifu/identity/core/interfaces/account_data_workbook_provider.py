from typing import Protocol


class AccountDataWorkbookProvider(Protocol):
    """Turn the holder's data copy into a spreadsheet file they can open."""

    def render(self, document: dict[str, object]) -> bytes: ...
