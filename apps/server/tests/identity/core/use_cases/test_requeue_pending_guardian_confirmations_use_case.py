import pytest
from tests.support.guardian_use_case_support import GuardianPorts

from shifu.fakers.identity.entities import GuardianConsentFaker
from shifu.identity.core.domain.entities import GuardianConsent
from shifu.identity.core.domain.enums import (
    DeliveryQueueStatus,
    GuardianConsentStatus,
)
from shifu.identity.core.interfaces import (
    DeliveryQueueResult,
    GuardianConfirmationDelivery,
)
from shifu.identity.core.use_cases import (
    GuardianConfirmationDispatch,
    RequeuePendingGuardianConfirmationsUseCase,
)


def _pending(index: int) -> GuardianConsent:
    return GuardianConsentFaker.fake(
        account_id=f'01JACCOUNT{index:016d}',
        status=GuardianConsentStatus.AUTHORIZED,
        revocation_link_envelope=f'sealed-{index}',
    )


class TestRequeuePendingGuardianConfirmationsUseCase:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.ports = GuardianPorts()
        self.consents = self.ports.repositories.guardian_consents
        self.subject = RequeuePendingGuardianConfirmationsUseCase(
            self.ports.database,
            GuardianConfirmationDispatch(
                self.ports.database,
                self.ports.confirmation_seal,
                self.ports.gateway,
            ),
        )

    def test_should_repeat_the_same_request_and_forget_it_once_accepted(
        self,
    ) -> None:
        consent = _pending(1)
        self.consents.find_many_with_pending_confirmation.return_value = [consent]
        queue = self.ports.gateway.queue_authorization_confirmation
        queue.side_effect = [
            DeliveryQueueResult(status=DeliveryQueueStatus.DELIVERY_UNAVAILABLE),
            DeliveryQueueResult(status=DeliveryQueueStatus.QUEUED),
        ]

        self.subject.execute()
        self.consents.clear_revocation_link_envelope.assert_not_called()
        self.subject.execute()

        expected = GuardianConfirmationDelivery(
            communication_id='01JGENERATED00000000000001',
            account_id=consent.account_id,
            guardian_email='guardian@example.com',
            display_name='Ana',
            revocation_token='raw-token',  # noqa: S106
        )
        assert [call.args[0] for call in queue.call_args_list] == [expected, expected]
        self.consents.clear_revocation_link_envelope.assert_called_once_with(
            consent.account_id
        )

    def test_should_return_the_cursor_of_a_full_page_even_when_it_all_fails(
        self,
    ) -> None:
        size = RequeuePendingGuardianConfirmationsUseCase.PAGE_SIZE
        page = [_pending(index) for index in range(size)]
        self.consents.find_many_with_pending_confirmation.return_value = page
        self.ports.confirmation_seal.open.side_effect = ValueError

        cursor = self.subject.execute('01JPREVIOUS')

        assert cursor == page[-1].account_id
        self.consents.find_many_with_pending_confirmation.assert_called_once_with(
            '01JPREVIOUS', size
        )
        assert self.ports.confirmation_seal.open.call_count == size
        self.consents.clear_revocation_link_envelope.assert_not_called()

    def test_should_end_after_a_partial_page(self) -> None:
        self.consents.find_many_with_pending_confirmation.return_value = [_pending(1)]

        assert self.subject.execute() is None
        self.consents.find_many_with_pending_confirmation.assert_called_once_with(
            None, RequeuePendingGuardianConfirmationsUseCase.PAGE_SIZE
        )
