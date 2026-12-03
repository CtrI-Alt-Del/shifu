from shifu.identity.core.domain.enums import (
    AccountDeletionReason,
    AccountStatus,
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
from shifu.shared.core.domain.errors import ValidationError
from shifu.shared.core.interfaces import ClockProvider, IdentifierProvider


class RevokeGuardianConsentUseCase:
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
        invalid = GuardianDecisionResult(result=GuardianLinkResultStatus.INVALID)
        with self._identity_database.transaction() as repositories:
            found = repositories.guardian_consents.find_by_revocation_token_hash(
                token_hash
            )
        if found is None:
            return invalid

        with self._identity_database.account_closure_transaction(
            found.account_id
        ) as repositories:
            account = repositories.accounts.find_by_id_for_update(found.account_id)
            consent = repositories.guardian_consents.find_by_revocation_token_hash(
                token_hash
            )
            if (
                account is None
                or consent is None
                or account.status is not AccountStatus.ACTIVE
            ):
                return invalid

            closed_at = self._clock_provider.now()
            erasure_id = ErasureIdentifier.generate(self._id_provider)
            envelope = self._account_closure.close(
                repositories,
                account,
                closed_at,
                erasure_id,
                AccountDeletionReason.GUARDIAN_REVOKED,
            )

        if envelope is not None:
            self._closure_notice_dispatch.execute(
                erasure_id, envelope, closed_at + AccountClosure.ERASURE_DEADLINE
            )
        return GuardianDecisionResult(result=GuardianLinkResultStatus.REVOKED)
