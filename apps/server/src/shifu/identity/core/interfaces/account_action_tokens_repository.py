from datetime import datetime
from typing import Protocol

from shifu.identity.core.domain.entities import AccountActionToken
from shifu.identity.core.domain.enums import AccountActionTokenType


class AccountActionTokensRepository(Protocol):
    def find_account_id_by_hash(self, token_hash: str) -> str | None:
        """Locate a PASSWORD_RECOVERY owner without locking any row."""
        ...

    def find_account_id_by_pending_handle_hash(
        self, pending_handle_hash: str
    ) -> str | None:
        """Locate a PASSWORD_RECOVERY handle owner without locking any row."""
        ...

    def find_account_id_by_hash_and_type(
        self, token_hash: str, token_type: AccountActionTokenType
    ) -> str | None:
        """Locate a link owner without locking any row."""
        ...

    def find_email_confirmation_account_id_by_pending_handle_hash(
        self, pending_handle_hash: str
    ) -> str | None:
        """Locate a pending handle owner without locking any row."""
        ...

    def count_issued_since(
        self,
        account_id: str,
        token_type: AccountActionTokenType,
        since: datetime,
    ) -> int:
        """Count links issued strictly after ``since``, whatever their status."""
        ...

    def remove_by_account_id_and_type(
        self, account_id: str, token_type: AccountActionTokenType
    ) -> int: ...

    def find_by_hash(self, token_hash: str) -> AccountActionToken | None:
        """Find and lock a token by its persisted hash in the caller transaction."""
        ...

    def find_many_pending_by_account_id_and_type(
        self,
        account_id: str,
        token_type: AccountActionTokenType,
    ) -> list[AccountActionToken]: ...

    def find_by_id(
        self, identity_action_token_id: str
    ) -> AccountActionToken | None: ...

    def find_by_pending_handle_hash(
        self,
        pending_handle_hash: str,
    ) -> AccountActionToken | None: ...

    def find_latest_by_account_id_and_type(
        self,
        account_id: str,
        token_type: AccountActionTokenType,
    ) -> AccountActionToken | None: ...

    def find_many_by_account_id_and_type(
        self,
        account_id: str,
        token_type: AccountActionTokenType,
    ) -> list[AccountActionToken]: ...

    def find_communication_ids_by_account_id(self, account_id: str) -> set[str]: ...

    def add(self, token: AccountActionToken) -> None: ...

    def add_many(self, tokens: list[AccountActionToken]) -> None: ...

    def update(self, token: AccountActionToken) -> None: ...

    def remove_all(self) -> None: ...

    def remove_by_account_id(self, account_id: str) -> int: ...
