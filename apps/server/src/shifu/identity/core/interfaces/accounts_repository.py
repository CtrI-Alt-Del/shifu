from collections.abc import Sequence
from datetime import datetime
from typing import Protocol

from shifu.identity.core.domain.entities import Account


class AccountsRepository(Protocol):
    def find_by_id(self, account_id: str) -> Account | None: ...

    def find_by_id_for_update(self, account_id: str) -> Account | None:
        """Lock the account row until the caller transaction ends."""
        ...

    def find_many_awaiting_guardian_created_before(
        self,
        created_before: datetime,
        *,
        limit: int,
    ) -> list[Account]: ...

    def find_many_active_by_ids(self, account_ids: Sequence[str]) -> list[Account]:
        """Return only ``active`` accounts among the given IDs, in one query."""
        ...

    def find_non_deleted_by_email(self, email: str) -> Account | None:
        """Find the normalized e-mail reservation under the caller transaction lock."""
        ...

    def find_many_pending_created_before(
        self,
        created_before: datetime,
    ) -> list[Account]:
        """Find pending accounts using a timezone-aware UTC cutoff."""
        ...

    def add(self, account: Account) -> None: ...

    def add_many(self, accounts: list[Account]) -> None: ...

    def update(self, account: Account) -> None: ...

    def remove_by_id(self, account_id: str) -> None: ...

    def remove_all(self) -> None: ...


class ExpiringAccountsRepository(Protocol):
    """Extended claim contract implemented by the expiry persistence adapter."""

    def find_many_pending_created_before(
        self,
        created_before: datetime,
        *,
        limit: int,
    ) -> list[Account]: ...
