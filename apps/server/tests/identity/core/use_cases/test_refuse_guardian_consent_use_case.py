from datetime import timedelta
from uuid import RFC_4122, UUID

import pytest
from tests.support.guardian_use_case_support import ACCOUNT_ID, NOW, GuardianPorts

from shifu.identity.core.domain.enums import (
    AccountActionTokenStatus,
    AccountDeletionReason,
    AccountStatus,
    GuardianLinkResultStatus,
)
from shifu.identity.core.domain.errors import AccountDeletionNotAllowedError
from shifu.identity.core.domain.events import AccountErasureRequestedEvent
from shifu.identity.core.domain.structures import GuardianDecision
from shifu.identity.core.use_cases import RefuseGuardianConsentUseCase
from shifu.shared.core.domain.errors import ValidationError


class TestRefuseGuardianConsentUseCase:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.ports = GuardianPorts()
        self.account = self.ports.given_account()
        self.subject = RefuseGuardianConsentUseCase(
            self.ports.database,
            self.ports.ids,
            self.ports.clock,
            self.ports.tokens,
            self.ports.seal,
            self.ports.dispatch,
        )
        self.decision = GuardianDecision(token='link', confirmed=True)  # noqa: S106

    def test_should_close_the_account_and_owe_the_closure_notice(self) -> None:
        self.ports.given_link()

        result = self.subject.execute(self.decision)

        assert result.result is GuardianLinkResultStatus.REFUSED
        assert self.account.status is AccountStatus.DELETED
        assert self.account.deletion_reason is AccountDeletionReason.GUARDIAN_REFUSED
        assert self.account.display_name == 'Conta encerrada'
        assert self.account.age_range is None
        self.ports.database.account_closure_transaction.assert_called_once_with(
            ACCOUNT_ID
        )
        self.ports.seal.seal.assert_called_once_with('Ana', 'ana@x.com')
        erasures = self.ports.repositories.account_erasures
        added = erasures.add.call_args.kwargs
        assert isinstance(added['erasure_id'], UUID)
        assert added['erasure_id'].version == 4
        assert added['erasure_id'].variant == RFC_4122
        assert added['closed_at'] == NOW
        assert set(added['participants']) == {
            'identity-bff',
            'learning',
            'intelligence',
            'gamification',
            'communication',
        }
        erasures.set_closure_notice.assert_called_once_with(
            added['erasure_id'], 'sealed-notice'
        )
        self.ports.repositories.guardian_consents.remove_by_account_id.assert_called_once_with(
            ACCOUNT_ID
        )
        self.ports.repositories.account_action_tokens.remove_by_account_id.assert_called_once_with(
            ACCOUNT_ID
        )
        assert isinstance(self.ports.events()[-1], AccountErasureRequestedEvent)
        self.ports.dispatch.execute.assert_called_once_with(
            added['erasure_id'], 'sealed-notice', NOW + timedelta(hours=24)
        )

    @pytest.mark.parametrize(
        ('status', 'expected'),
        [
            (AccountActionTokenStatus.USED, GuardianLinkResultStatus.USED),
            (AccountActionTokenStatus.EXPIRED, GuardianLinkResultStatus.EXPIRED),
            (AccountActionTokenStatus.INVALIDATED, GuardianLinkResultStatus.INVALID),
        ],
    )
    def test_should_have_no_effect_with_an_unusable_link(
        self,
        status: AccountActionTokenStatus,
        expected: GuardianLinkResultStatus,
    ) -> None:
        self.ports.given_link(status)

        assert self.subject.execute(self.decision).result is expected

        self.ports.repositories.account_erasures.add.assert_not_called()
        self.ports.repositories.events.add.assert_not_called()
        self.ports.dispatch.execute.assert_not_called()

    def test_should_keep_the_account_while_an_external_effect_is_unresolved(
        self,
    ) -> None:
        link = self.ports.given_link()
        self.ports.repositories.external_effect_receipts.has_unresolved_for_account_id.return_value = True

        with pytest.raises(AccountDeletionNotAllowedError):
            self.subject.execute(self.decision)

        assert self.account.status is AccountStatus.AWAITING_GUARDIAN
        assert link.status is AccountActionTokenStatus.PENDING
        self.ports.repositories.accounts.update.assert_not_called()
        self.ports.dispatch.execute.assert_not_called()

    def test_should_require_an_explicit_confirmation(self) -> None:
        with pytest.raises(ValidationError):
            self.subject.execute(GuardianDecision(token='link', confirmed=False))  # noqa: S106

        self.ports.database.account_closure_transaction.assert_not_called()
