from datetime import timedelta

import pytest
from tests.support.guardian_use_case_support import ACCOUNT_ID, NOW, GuardianPorts

from shifu.fakers.identity.entities import GuardianConsentFaker
from shifu.identity.core.domain.enums import (
    AccountActionTokenCancellationReason,
    AccountActionTokenDeliveryStatus,
    AccountActionTokenStatus,
    AccountActionTokenType,
    AccountStatus,
    DeliveryQueueStatus,
)
from shifu.identity.core.domain.errors import (
    GuardianConsentNotAllowedError,
    GuardianEmailMatchesAccountError,
)
from shifu.identity.core.domain.events import AccountActionTokenCancelledEvent
from shifu.identity.core.domain.structures import (
    GuardianConsentRequest,
    GuardianConsentRequestResult,
)
from shifu.identity.core.interfaces import (
    DeliveryQueueResult,
    GuardianAuthorizationDelivery,
)
from shifu.identity.core.use_cases import RequestGuardianConsentUseCase


class TestRequestGuardianConsentUseCase:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.ports = GuardianPorts()
        self.account = self.ports.given_account()
        self.links = self.ports.repositories.account_action_tokens
        self.links.find_email_confirmation_account_id_by_pending_handle_hash.return_value = ACCOUNT_ID
        self.links.find_latest_by_account_id_and_type.return_value = None
        self.links.find_many_pending_by_account_id_and_type.return_value = []
        self.links.count_issued_since.return_value = 0
        self.consents = self.ports.repositories.guardian_consents
        self.consents.find_by_account_id.return_value = None
        self.subject = RequestGuardianConsentUseCase(
            self.ports.database,
            self.ports.ids,
            self.ports.clock,
            self.ports.tokens,
            self.ports.tokens,
            self.ports.gateway,
        )

    def _request(
        self, guardian_email: str = 'guardian@example.com'
    ) -> GuardianConsentRequestResult:
        return self.subject.execute(
            GuardianConsentRequest(
                pending_handle='handle', guardian_email=guardian_email
            )
        )

    def _assert_no_effect(self) -> None:
        self.links.add.assert_not_called()
        self.links.update.assert_not_called()
        self.consents.add.assert_not_called()
        self.consents.update.assert_not_called()
        self.ports.repositories.events.add.assert_not_called()
        self.ports.gateway.queue_authorization_request.assert_not_called()

    def test_should_issue_a_seven_day_link_and_queue_it_after_saving(self) -> None:
        result = self._request()

        assert result == GuardianConsentRequestResult(
            result='sent', retry_after_seconds=60
        )
        link = self.links.add.call_args.args[0]
        assert link.type is AccountActionTokenType.GUARDIAN_AUTHORIZATION
        assert link.status is AccountActionTokenStatus.PENDING
        assert link.token_hash == 'hash:raw-token'
        assert link.expires_at == NOW + timedelta(days=7)
        assert self.consents.add.call_args.args[0].guardian_email == (
            'guardian@example.com'
        )
        self.ports.repositories.accounts.find_by_id_for_update.assert_called_once_with(
            ACCOUNT_ID
        )
        self.ports.gateway.queue_authorization_request.assert_called_once_with(
            GuardianAuthorizationDelivery(
                communication_id=link.communication_id,
                identity_action_token_id=link.id,
                account_id=ACCOUNT_ID,
                guardian_email='guardian@example.com',
                display_name='Ana',
                authorization_token='raw-token',  # noqa: S106
                expires_at=NOW + timedelta(days=7),
            )
        )

    def test_should_refuse_the_account_email_in_any_letter_case(self) -> None:
        with pytest.raises(GuardianEmailMatchesAccountError):
            self._request('ANA@X.COM')

        self._assert_no_effect()

    @pytest.mark.parametrize(('age', 'expected'), [(59, 'cooldown'), (60, 'sent')])
    def test_should_wait_sixty_seconds_between_sends(
        self, age: int, expected: str
    ) -> None:
        link = self.ports.given_link()
        link.issued_at = NOW - timedelta(seconds=age)
        self.links.find_latest_by_account_id_and_type.return_value = link

        result = self._request()

        assert result.result == expected
        if expected == 'cooldown':
            assert result.retry_after_seconds == 1
            self._assert_no_effect()

    @pytest.mark.parametrize(('sent', 'expected'), [(5, 'limit-reached'), (4, 'sent')])
    def test_should_accept_at_most_five_sends_in_a_day(
        self, sent: int, expected: str
    ) -> None:
        self.links.count_issued_since.return_value = sent
        oldest = self.ports.given_link()
        oldest.issued_at = NOW - timedelta(hours=23)
        self.links.find_many_by_account_id_and_type.return_value = [oldest]

        result = self._request()

        assert result.result == expected
        self.links.count_issued_since.assert_called_with(
            ACCOUNT_ID,
            AccountActionTokenType.GUARDIAN_AUTHORIZATION,
            NOW - timedelta(hours=24),
        )
        if expected == 'limit-reached':
            assert result.retry_after_seconds == 3600
            self._assert_no_effect()

    def test_should_replace_the_email_and_invalidate_previous_links(self) -> None:
        previous = self.ports.given_link()
        self.links.find_many_pending_by_account_id_and_type.return_value = [previous]
        consent = GuardianConsentFaker.fake(guardian_email='wrong@example.com')
        self.consents.find_by_account_id.return_value = consent

        self._request('right@example.com')

        assert previous.status is AccountActionTokenStatus.INVALIDATED
        assert consent.guardian_email == 'right@example.com'
        self.consents.update.assert_called_once_with(consent)
        event = self.ports.events()[0]
        assert isinstance(event, AccountActionTokenCancelledEvent)
        assert event.payload.communication_id == previous.communication_id
        assert event.payload.reason is AccountActionTokenCancellationReason.REISSUED

    def test_should_keep_the_link_and_record_an_unavailable_delivery(self) -> None:
        self.ports.gateway.queue_authorization_request.return_value = (
            DeliveryQueueResult(status=DeliveryQueueStatus.DELIVERY_UNAVAILABLE)
        )
        link = self.ports.given_link()
        self.links.find_by_id.return_value = link

        result = self._request()

        assert result.result == 'delivery-unavailable'
        assert link.delivery_status is (
            AccountActionTokenDeliveryStatus.DELIVERY_UNAVAILABLE
        )
        assert link.status is AccountActionTokenStatus.PENDING

    def test_should_refuse_an_account_that_is_not_awaiting_a_guardian(self) -> None:
        self.ports.given_account(AccountStatus.ACTIVE)

        with pytest.raises(GuardianConsentNotAllowedError):
            self._request()

        self._assert_no_effect()

    def test_should_answer_neutrally_for_an_unknown_handle(self) -> None:
        self.links.find_email_confirmation_account_id_by_pending_handle_hash.return_value = None

        assert self._request().result == 'sent'

        self._assert_no_effect()

    def test_should_refuse_an_account_older_than_thirty_days(self) -> None:
        self.account.created_at = NOW - timedelta(days=30)

        with pytest.raises(GuardianConsentNotAllowedError):
            self._request()

        self._assert_no_effect()
