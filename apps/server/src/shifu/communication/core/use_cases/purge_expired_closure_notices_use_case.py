from datetime import timedelta
from typing import ClassVar

from shifu.communication.core.domain.enums import CommunicationType
from shifu.communication.core.domain.events import CommunicationQueuedEvent
from shifu.communication.core.interfaces import (
    CommunicationDatabase,
    CommunicationDatabaseRepositories,
)
from shifu.shared.core.interfaces import ClockProvider


class PurgeExpiredClosureNoticesUseCase:
    """Delete one bounded batch of account-closure notices reaching their deadline."""

    MAX_BATCH_SIZE: ClassVar[int] = 100
    # Two job intervals, so one missed run still deletes before the deadline.
    DEADLINE_MARGIN: ClassVar[timedelta] = timedelta(minutes=30)

    def __init__(
        self,
        communication_database: CommunicationDatabase,
        clock_provider: ClockProvider,
    ) -> None:
        self._communication_database = communication_database
        self._clock_provider = clock_provider

    def execute(self) -> int:
        """Return how many notices were deleted; zero means none are left."""

        expiring_before = self._clock_provider.now() + self.DEADLINE_MARGIN
        with self._communication_database.transaction() as repositories:
            communication_ids = (
                repositories.communications.find_ids_by_type_expiring_before(
                    CommunicationType.ACCOUNT_CLOSURE_NOTICE,
                    expiring_before,
                    self.MAX_BATCH_SIZE,
                )
            )
            if not communication_ids:
                return 0

            self.discard(repositories, communication_ids)
            return len(communication_ids)

    @staticmethod
    def discard(
        repositories: CommunicationDatabaseRepositories,
        communication_ids: set[str],
    ) -> None:
        """Remove notices, their attempts and queued payloads in one transaction."""

        repositories.events.remove_by_payload_values(
            CommunicationQueuedEvent.EVENT_NAME,
            'communication_id',
            communication_ids,
        )
        repositories.delivery_attempts.remove_many_by_communication_ids(
            communication_ids
        )
        repositories.communications.remove_many_by_ids(communication_ids)
