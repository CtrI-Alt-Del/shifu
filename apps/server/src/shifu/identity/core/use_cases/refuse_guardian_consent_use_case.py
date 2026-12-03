from shifu.identity.core.domain.enums import (
    AccountDeletionReason,
    GuardianLinkResultStatus,
)
from shifu.identity.core.domain.structures import (
    GuardianDecision,
    GuardianDecisionResult,
)
from shifu.identity.core.interfaces import (
    ActionTokenProvider,
    ClosureNoticeSealProvider,
    IdentityDatabase,
)
from shifu.identity.core.use_cases.account_closure import (
    AccountClosure,
    ClosureNoticeDispatch,
    ErasureIdentifier,
)
from shifu.identity.core.use_cases.guardian_link_assessment import (
    GuardianLinkAssessment,
)
from shifu.shared.core.domain.errors import ValidationError
from shifu.shared.core.interfaces import ClockProvider, IdentifierProvider


class RefuseGuardianConsentUseCase:
    def __init__(
        self,
        identity_database: IdentityDatabase,
        id_provider: IdentifierProvider,
        clock_provider: ClockProvider,
        action_token_provider: ActionTokenProvider,
        closure_notice_seal_provider: ClosureNoticeSealProvider,
        closure_notice_dispatch: ClosureNoticeDispatch,
    ) -> None:
        self._identity_database = identity_database
        self._id_provider = id_provider
        self._clock_provider = clock_provider
        self._action_token_provider = action_token_provider
        self._account_closure = AccountClosure(closure_notice_seal_provider)
        self._closure_notice_dispatch = closure_notice_dispatch

    def execute(self, decision: GuardianDecision) -> GuardianDecisionResult:
        if not decision.confirmed:
            raise ValidationError
        token_hash = self._action_token_provider.hash(decision.token)
        with self._identity_database.transaction() as repositories:
            account_id = GuardianLinkAssessment.find_owner(repositories, token_hash)
        if account_id is None:
            return GuardianDecisionResult(result=GuardianLinkResultStatus.INVALID)

        with self._identity_database.account_closure_transaction(
            account_id
        ) as repositories:
            now = self._clock_provider.now()
            result, account, _ = GuardianLinkAssessment.assess(
                repositories, account_id, token_hash, now
            )
            if result is not GuardianLinkResultStatus.VALID or account is None:
                return GuardianDecisionResult(result=result)

            erasure_id = ErasureIdentifier.generate(self._id_provider)
            envelope = self._account_closure.close(
                repositories,
                account,
                now,
                erasure_id,
                AccountDeletionReason.GUARDIAN_REFUSED,
            )

        if envelope is not None:
            self._closure_notice_dispatch.execute(
                erasure_id, envelope, now + AccountClosure.ERASURE_DEADLINE
            )
        return GuardianDecisionResult(result=GuardianLinkResultStatus.REFUSED)
