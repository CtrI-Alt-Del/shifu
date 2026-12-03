from datetime import UTC, datetime, timedelta
from unittest.mock import create_autospec

import pytest

from shifu.communication.core.domain.enums import CommunicationType
from shifu.communication.core.domain.events import CommunicationQueuedEvent
from shifu.communication.core.interfaces import (
    CommunicationDatabase,
    CommunicationDatabaseRepositories,
)
from shifu.communication.core.use_cases import PurgeExpiredClosureNoticesUseCase
from shifu.shared.core.interfaces import ClockProvider


class TestPurgeExpiredClosureNoticesUseCase:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.communication_database = create_autospec(
            CommunicationDatabase,
            instance=True,
        )
        self.repositories = create_autospec(
            CommunicationDatabaseRepositories,
            instance=True,
        )
        self.communication_database.transaction.return_value.__enter__.return_value = (
            self.repositories
        )
        self.clock_provider = create_autospec(ClockProvider, instance=True)
        self.now = datetime(2026, 1, 2, 12, 0, tzinfo=UTC)
        self.clock_provider.now.return_value = self.now
        self.subject = PurgeExpiredClosureNoticesUseCase(
            self.communication_database,
            self.clock_provider,
        )

    def test_should_delete_one_bounded_batch_of_notices_reaching_their_deadline(
        self,
    ) -> None:
        communication_ids = {'notice-1', 'notice-2'}
        self.repositories.communications.find_ids_by_type_expiring_before.return_value = communication_ids

        result = self.subject.execute()

        assert result == 2
        self.repositories.communications.find_ids_by_type_expiring_before.assert_called_once_with(
            CommunicationType.ACCOUNT_CLOSURE_NOTICE,
            self.now + timedelta(minutes=30),
            PurgeExpiredClosureNoticesUseCase.MAX_BATCH_SIZE,
        )
        self.repositories.events.remove_by_payload_values.assert_called_once_with(
            CommunicationQueuedEvent.EVENT_NAME,
            'communication_id',
            communication_ids,
        )
        self.repositories.delivery_attempts.remove_many_by_communication_ids.assert_called_once_with(
            communication_ids
        )
        self.repositories.communications.remove_many_by_ids.assert_called_once_with(
            communication_ids
        )
        self.communication_database.transaction.assert_called_once_with()

    def test_should_remove_nothing_when_no_notice_is_expired(self) -> None:
        self.repositories.communications.find_ids_by_type_expiring_before.return_value = set[
            str
        ]()

        first = self.subject.execute()
        second = self.subject.execute()

        assert (first, second) == (0, 0)
        self.repositories.events.remove_by_payload_values.assert_not_called()
        self.repositories.delivery_attempts.remove_many_by_communication_ids.assert_not_called()
        self.repositories.communications.remove_many_by_ids.assert_not_called()
