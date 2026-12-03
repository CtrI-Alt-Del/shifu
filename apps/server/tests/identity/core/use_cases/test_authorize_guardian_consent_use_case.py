from datetime import timedelta

import pytest
from tests.support.guardian_use_case_support import ACCOUNT_ID, NOW, GuardianPorts

from shifu.fakers.identity.entities import GuardianConsentFaker
from shifu.identity.core.domain.enums import (
    AccountActionTokenStatus,
    AccountStatus,
    DeliveryQueueStatus,
    GuardianConsentStatus,
    GuardianLinkResultStatus,
)
from shifu.identity.core.domain.events import AccountActivatedEvent
from shifu.identity.core.domain.structures import GuardianDecision
from shifu.identity.core.interfaces import (
    DeliveryQueueResult,
    GuardianConfirmationDelivery,
)
from shifu.identity.core.use_cases import (
    AuthorizeGuardianConsentUseCase,
    GuardianConfirmationDispatch,
)
from shifu.shared.core.domain.errors import ValidationError


class TestAuthorizeGuardianConsentUseCase:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.ports = GuardianPorts()
        self.account = self.ports.given_account()
        self.consent = GuardianConsentFaker.fake(account_id=ACCOUNT_ID)
        self.ports.repositories.guardian_consents.find_by_account_id.return_value = (
            self.consent
        )
        self.subject = AuthorizeGuardianConsentUseCase(
            self.ports.database,
            self.ports.ids,
            self.ports.clock,
            self.ports.tokens,
            self.ports.confirmation_seal,
            GuardianConfirmationDispatch(
                self.ports.database,
                self.ports.confirmation_seal,
                self.ports.gateway,
            ),
        )

    def test_should_require_the_legal_guardian_declaration(self) -> None:
        self.ports.given_link()

        with pytest.raises(ValidationError):
            self.subject.execute(GuardianDecision(token='link', confirmed=False))  # noqa: S106

        self.ports.database.transaction.assert_not_called()
        self.ports.gateway.queue_authorization_confirmation.assert_not_called()

    def test_should_activate_the_account_and_record_the_consent(self) -> None:
        link = self.ports.given_link()

        result = self.subject.execute(GuardianDecision(token='link', confirmed=True))  # noqa: S106

        assert result.result is GuardianLinkResultStatus.AUTHORIZED
        assert self.account.status is AccountStatus.ACTIVE
        assert self.account.access_version == 3
        assert link.status is AccountActionTokenStatus.USED
        assert self.consent.status is GuardianConsentStatus.AUTHORIZED
        assert self.consent.guardian_email == 'guardian@example.com'
        assert self.consent.authorized_at == NOW
        assert self.consent.policy_version == '1.1'
        assert self.consent.revocation_token_hash == 'hash:raw-token'
        activation = next(
            event
            for event in self.ports.events()
            if isinstance(event, AccountActivatedEvent)
        )
        assert activation.payload.account_id == ACCOUNT_ID
        assert activation.payload.activated_at == NOW.isoformat()
        self.ports.confirmation_seal.seal.assert_called_once_with(
            '01JGENERATED00000000000001', 'raw-token', 'Ana'
        )
        assert self.consent.revocation_link_envelope == 'sealed-confirmation'
        clear = self.ports.repositories.guardian_consents.clear_revocation_link_envelope
        clear.assert_called_once_with(ACCOUNT_ID)
        self.ports.gateway.queue_authorization_confirmation.assert_called_once_with(
            GuardianConfirmationDelivery(
                communication_id='01JGENERATED00000000000001',
                account_id=ACCOUNT_ID,
                guardian_email='guardian@example.com',
                display_name='Ana',
                revocation_token='raw-token',  # noqa: S106
            )
        )

    @pytest.mark.parametrize('failure', ['unavailable', 'raises'])
    def test_should_keep_the_sealed_confirmation_when_it_cannot_be_queued(
        self,
        failure: str,
    ) -> None:
        self.ports.given_link()
        queue = self.ports.gateway.queue_authorization_confirmation
        if failure == 'raises':
            queue.side_effect = RuntimeError
        else:
            queue.return_value = DeliveryQueueResult(
                status=DeliveryQueueStatus.DELIVERY_UNAVAILABLE
            )

        result = self.subject.execute(GuardianDecision(token='link', confirmed=True))  # noqa: S106

        assert result.result is GuardianLinkResultStatus.AUTHORIZED
        assert self.consent.revocation_link_envelope == 'sealed-confirmation'
        clear = self.ports.repositories.guardian_consents.clear_revocation_link_envelope
        clear.assert_not_called()

    def test_should_not_repeat_an_authorization_with_a_used_link(self) -> None:
        self.ports.given_link(AccountActionTokenStatus.USED)

        result = self.subject.execute(GuardianDecision(token='link', confirmed=True))  # noqa: S106

        assert result.result is GuardianLinkResultStatus.USED
        self.ports.repositories.accounts.update.assert_not_called()
        self.ports.repositories.events.add.assert_not_called()
        self.ports.gateway.queue_authorization_confirmation.assert_not_called()

    def test_should_not_authorize_after_thirty_days_even_with_a_live_link(
        self,
    ) -> None:
        self.account.created_at = NOW - timedelta(days=30)
        self.ports.given_link()

        result = self.subject.execute(GuardianDecision(token='link', confirmed=True))  # noqa: S106

        assert result.result is GuardianLinkResultStatus.EXPIRED
        assert self.account.status is AccountStatus.AWAITING_GUARDIAN
        self.ports.repositories.events.add.assert_not_called()
