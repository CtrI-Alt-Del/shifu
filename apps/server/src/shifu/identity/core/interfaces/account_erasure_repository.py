from datetime import datetime
from typing import Protocol
from uuid import UUID

from shifu.identity.core.domain.structures.account_erasure import (
    AccountErasureOverdueParticipant,
    AccountErasureResult,
    PendingClosureNotice,
)


class AccountErasureRepository(Protocol):
    def find_result(self, erasure_id: UUID) -> AccountErasureResult | None: ...

    def find_account_id(self, erasure_id: UUID) -> str | None: ...

    def add(
        self,
        *,
        erasure_id: UUID,
        account_id: str,
        closed_at: datetime,
        due_at: datetime,
        participants: tuple[str, ...],
    ) -> None: ...

    def acknowledge(
        self, erasure_id: UUID, participant: str, *, acknowledged_at: datetime
    ) -> bool: ...

    def set_closure_notice(self, erasure_id: UUID, envelope: str) -> None: ...

    def find_many_with_pending_closure_notice(
        self, *, limit: int
    ) -> list[PendingClosureNotice]: ...

    def clear_closure_notice(self, erasure_id: UUID) -> None: ...

    def clear_closure_notices_due_until(self, cutoff: datetime) -> int:
        """Erase every sealed notice whose erasure is due at or before ``cutoff``."""
        ...

    def find_pending(self, *, limit: int) -> list[UUID]: ...

    def find_overdue_pending_participants(
        self, *, as_of: datetime, limit: int
    ) -> list[AccountErasureOverdueParticipant]: ...

    def remove_completed_before(self, completed_before: datetime, *, limit: int) -> int:
        """Forget completed status records after their recovery retention window."""
        ...
