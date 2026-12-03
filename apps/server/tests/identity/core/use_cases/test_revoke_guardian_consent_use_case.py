from datetime import timedelta

import pytest
from tests.support.guardian_use_case_support import ACCOUNT_ID, NOW, GuardianPorts

from shifu.fakers.identity.entities import GuardianConsentFaker
from shifu.identity.core.domain.enums import (
    AccountDeletionReason,
    AccountStatus,
    DeliveryQueueStatus,
    GuardianConsentStatus,
    GuardianLinkResultStatus,
)
from shifu.identity.core.domain.errors import AccountDeletionNotAllowedError
from shifu.identity.core.domain.structures import GuardianDecision
from shifu.identity.core.interfaces import (
    AccountClosureNoticeDelivery,
    DeliveryQueueResult,
)
from shifu.identity.core.use_cases import (
    ClosureNoticeDispatch,
    RevokeGuardianConsentUseCase,
)
from shifu.shared.core.domain.errors import ServiceUnavailableError


class TestRevokeGuardianConsentUseCase:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.ports = GuardianPorts()
        self.account = self.ports.given_account(AccountStatus.ACTIVE)
        self.consents = self.ports.repositories.guardian_consents
        self.consents.find_by_revocation_token_hash.return_value = (
            GuardianConsentFaker.fake(status=GuardianConsentStatus.AUTHORIZED)
        )
        self.ports.seal.open.return_value = ('Ana', 'ana@x.com')
        self.dispatch = ClosureNoticeDispatch(
            self.ports.database,
            self.ports.ids,
            self.ports.seal,
            self.ports.gateway,
        )
        self.subject = RevokeGuardianConsentUseCase(
            self.ports.database,
            self.ports.ids,
            self.ports.clock,
            self.ports.tokens,
            self.ports.seal,
            self.dispatch,
        )
        self.decision = GuardianDecision(token='link', confirmed=True)  # noqa: S106

    def test_should_close_the_account_and_forget_the_accepted_notice(self) -> None:
        result = self.subject.execute(self.decision)

        assert result.result is GuardianLinkResultStatus.REVOKED
        assert self.account.status is AccountStatus.DELETED
        assert self.account.deletion_reason is AccountDeletionReason.GUARDIAN_REVOKED
        self.ports.database.account_closure_transaction.assert_called_once_with(
            ACCOUNT_ID
        )
        erasures = self.ports.repositories.account_erasures
        erasure_id = erasures.add.call_args.kwargs['erasure_id']
        self.ports.gateway.queue_closure_notice.assert_called_once_with(
            AccountClosureNoticeDelivery(
                communication_id='01JGENERATED00000000000002',
                erasure_id=str(erasure_id),
                recipient_email='ana@x.com',
                display_name='Ana',
                expires_at=NOW + timedelta(hours=24),
            )
        )
        erasures.clear_closure_notice.assert_called_once_with(erasure_id)

    def test_should_keep_the_sealed_notice_when_it_cannot_be_queued(self) -> None:
        self.ports.gateway.queue_closure_notice.return_value = DeliveryQueueResult(
            status=DeliveryQueueStatus.DELIVERY_UNAVAILABLE
        )

        assert (
            self.subject.execute(self.decision).result
            is GuardianLinkResultStatus.REVOKED
        )

        self.ports.repositories.account_erasures.clear_closure_notice.assert_not_called()

    def test_should_have_no_effect_once_the_link_is_gone(self) -> None:
        self.consents.find_by_revocation_token_hash.return_value = None

        result = self.subject.execute(self.decision)

        assert result.result is GuardianLinkResultStatus.INVALID
        self.ports.database.account_closure_transaction.assert_not_called()
        self.ports.gateway.queue_closure_notice.assert_not_called()

    def test_should_keep_the_account_while_an_external_effect_is_unresolved(
        self,
    ) -> None:
        self.ports.repositories.external_effect_receipts.has_unresolved_for_account_id.return_value = True

        with pytest.raises(AccountDeletionNotAllowedError):
            self.subject.execute(self.decision)

        assert self.account.status is AccountStatus.ACTIVE
        self.ports.repositories.accounts.update.assert_not_called()
        self.ports.gateway.queue_closure_notice.assert_not_called()

    def test_should_complete_the_closure_when_the_notice_cannot_be_opened(
        self,
    ) -> None:
        self.ports.seal.open.side_effect = ServiceUnavailableError

        result = self.subject.execute(self.decision)

        assert result.result is GuardianLinkResultStatus.REVOKED
        self.ports.gateway.queue_closure_notice.assert_not_called()
        self.ports.repositories.account_erasures.clear_closure_notice.assert_not_called()
