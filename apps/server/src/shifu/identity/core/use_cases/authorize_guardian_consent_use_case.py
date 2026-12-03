from datetime import datetime

from shifu.identity.core.domain.entities import Account, AccountActionToken
from shifu.identity.core.domain.enums import (
    AccountActionTokenCancellationReason,
    GuardianLinkResultStatus,
)
from shifu.identity.core.domain.events import (
    AccountActionTokenCancelledEvent,
    AccountActionTokenCancelledPayload,
    AccountActivatedEvent,
    AccountActivatedPayload,
)
from shifu.identity.core.domain.structures import (
    GuardianDecision,
    GuardianDecisionResult,
)
from shifu.identity.core.interfaces import (
    ActionTokenProvider,
    GuardianConfirmationSealProvider,
    IdentityDatabase,
    IdentityDatabaseRepositories,
)
from shifu.identity.core.use_cases.guardian_confirmation_dispatch import (
    GuardianConfirmationDispatch,
)
from shifu.identity.core.use_cases.guardian_link_assessment import (
    GuardianLinkAssessment,
)
from shifu.identity.core.use_cases.register_account_use_case import (
    RegisterAccountUseCase,
)
from shifu.shared.core.domain.errors import ValidationError
from shifu.shared.core.interfaces import ClockProvider, IdentifierProvider


class AuthorizeGuardianConsentUseCase:
    def __init__(
        self,
        identity_database: IdentityDatabase,
        id_provider: IdentifierProvider,
        clock_provider: ClockProvider,
        action_token_provider: ActionTokenProvider,
        confirmation_seal_provider: GuardianConfirmationSealProvider,
        confirmation_dispatch: GuardianConfirmationDispatch,
    ) -> None:
        self._identity_database = identity_database
        self._id_provider = id_provider
        self._clock_provider = clock_provider
        self._action_token_provider = action_token_provider
        self._confirmation_seal_provider = confirmation_seal_provider
        self._confirmation_dispatch = confirmation_dispatch

    def execute(self, decision: GuardianDecision) -> GuardianDecisionResult:
        """``confirmed`` is the declaration of an adult legal guardian."""
        if not decision.confirmed:
            raise ValidationError
        token_hash = self._action_token_provider.hash(decision.token)
        now = self._clock_provider.now()

        with self._identity_database.transaction() as repositories:
            account_id = GuardianLinkAssessment.find_owner(repositories, token_hash)
            if account_id is None:
                return GuardianDecisionResult(result=GuardianLinkResultStatus.INVALID)

            result, account, token = GuardianLinkAssessment.assess(
                repositories, account_id, token_hash, now
            )
            if (
                result is not GuardianLinkResultStatus.VALID
                or account is None
                or token is None
            ):
                return GuardianDecisionResult(result=result)

            pending = self._authorize(repositories, account, token, now)

        if pending is None:
            return GuardianDecisionResult(result=GuardianLinkResultStatus.INVALID)
        # Consent is already committed with a sealed copy the sweep can retry.
        self._confirmation_dispatch.execute(account_id, *pending)
        return GuardianDecisionResult(result=GuardianLinkResultStatus.AUTHORIZED)

    def _authorize(
        self,
        repositories: IdentityDatabaseRepositories,
        account: Account,
        token: AccountActionToken,
        now: datetime,
    ) -> tuple[str, str] | None:
        """Return the guardian e-mail and the sealed confirmation still owed."""
        consent = repositories.guardian_consents.find_by_account_id(account.id)
        if consent is None:
            return None

        revocation_token = self._action_token_provider.generate()
        envelope = self._confirmation_seal_provider.seal(
            self._id_provider.generate(), revocation_token, account.display_name
        )
        token.use(now)
        account.authorize_by_guardian(now)
        consent.authorize(
            now,
            RegisterAccountUseCase.CURRENT_PRIVACY_POLICY_VERSION,
            self._action_token_provider.hash(revocation_token),
            envelope,
        )
        repositories.account_action_tokens.update(token)
        repositories.accounts.update(account)
        repositories.guardian_consents.update(consent)
        if token.communication_id is not None:
            repositories.events.add(
                AccountActionTokenCancelledEvent(
                    payload=AccountActionTokenCancelledPayload(
                        communication_id=token.communication_id,
                        identity_action_token_id=token.id,
                        reason=AccountActionTokenCancellationReason.CONFIRMED,
                    )
                )
            )
        repositories.events.add(
            AccountActivatedEvent(
                payload=AccountActivatedPayload(
                    account_id=account.id,
                    activated_at=now.isoformat(),
                )
            )
        )
        return consent.guardian_email, envelope
