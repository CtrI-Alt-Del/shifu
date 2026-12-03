from datetime import timedelta
from typing import ClassVar

from shifu.identity.core.domain.entities import Account, AccountActionToken
from shifu.identity.core.domain.enums import (
    AccountActionTokenStatus,
    AccountActionTokenType,
    AccountAgeRange,
    AccountStatus,
)
from shifu.identity.core.domain.errors import (
    PrivacyPolicyOutdatedError,
    RegistrationAgeNotAllowedError,
)
from shifu.identity.core.domain.events import AccountCreatedEvent, AccountCreatedPayload
from shifu.identity.core.domain.structures import (
    AccountRegistration,
    AccountRegistrationResult,
)
from shifu.identity.core.interfaces import (
    ActionTokenProvider,
    ConfirmationDeliveryRequest,
    IdentityDatabase,
    PasswordHashingProvider,
)
from shifu.identity.core.use_cases.queue_confirmation_delivery_use_case import (
    QueueConfirmationDeliveryUseCase,
)
from shifu.shared.core.domain.errors import ValidationError
from shifu.shared.core.interfaces import ClockProvider, IdentifierProvider


class RegisterAccountUseCase:
    CONFIRMATION_TOKEN_LIFETIME: ClassVar[timedelta] = timedelta(hours=24)
    CURRENT_PRIVACY_POLICY_VERSION: ClassVar[str] = '1.1'

    def __init__(
        self,
        identity_database: IdentityDatabase,
        id_provider: IdentifierProvider,
        clock_provider: ClockProvider,
        password_hashing_provider: PasswordHashingProvider,
        action_token_provider: ActionTokenProvider,
        pending_confirmation_handle_provider: ActionTokenProvider | None = None,
        queue_confirmation_delivery_use_case: (
            QueueConfirmationDeliveryUseCase | None
        ) = None,
    ) -> None:
        self._identity_database = identity_database
        self._id_provider = id_provider
        self._clock_provider = clock_provider
        self._password_hashing_provider = password_hashing_provider
        self._action_token_provider = action_token_provider
        self._pending_confirmation_handle_provider = (
            pending_confirmation_handle_provider or action_token_provider
        )
        self._queue_confirmation_delivery_use_case = (
            queue_confirmation_delivery_use_case
        )

    def execute(self, registration: AccountRegistration) -> AccountRegistrationResult:
        self._ensure_acceptable(registration)
        result = self._register(registration)
        if self._queue_confirmation_delivery_use_case is None:
            return result

        delivery_request = self._to_delivery_request(result, registration)
        if delivery_request is not None:
            self._queue_confirmation_delivery_use_case.execute(delivery_request)

        return result

    @classmethod
    def _ensure_acceptable(cls, registration: AccountRegistration) -> None:
        """Refuse before anything is read, written or sent."""
        if registration.age_range == 'child':
            raise RegistrationAgeNotAllowedError
        if not registration.privacy_policy_accepted:
            raise ValidationError
        if registration.privacy_policy_version != cls.CURRENT_PRIVACY_POLICY_VERSION:
            raise PrivacyPolicyOutdatedError

    def _register(self, registration: AccountRegistration) -> AccountRegistrationResult:
        pending_handle = self._pending_confirmation_handle_provider.generate()
        pending_handle_hash = self._pending_confirmation_handle_provider.hash(
            pending_handle
        )

        with self._identity_database.transaction() as repositories:
            existing_account = repositories.accounts.find_non_deleted_by_email(
                registration.email
            )
            if existing_account is not None:
                return AccountRegistrationResult(
                    pending_handle=pending_handle,
                    account_id=None,
                    identity_action_token_id=None,
                    communication_id=None,
                    confirmation_token=None,
                    confirmation_expires_at=None,
                )

            created_at = self._clock_provider.now()
            account_id = self._id_provider.generate()
            identity_action_token_id = self._id_provider.generate()
            communication_id = self._id_provider.generate()
            confirmation_token = self._action_token_provider.generate()
            password_hash = self._password_hashing_provider.hash(registration.password)
            confirmation_expires_at = created_at + self.CONFIRMATION_TOKEN_LIFETIME

            account = Account.create(
                id=account_id,
                display_name=registration.display_name,
                email=registration.email,
                password_hash=password_hash,
                status=AccountStatus.PENDING_CONFIRMATION,
                access_version=1,
                time_zone=None,
                created_at=created_at,
                updated_at=created_at,
                age_range=AccountAgeRange(registration.age_range),
                privacy_policy_accepted_at=created_at,
                privacy_policy_version=self.CURRENT_PRIVACY_POLICY_VERSION,
            )
            confirmation_token_entity = AccountActionToken(
                id=identity_action_token_id,
                account_id=account_id,
                type=AccountActionTokenType.EMAIL_CONFIRMATION,
                status=AccountActionTokenStatus.PENDING,
                token_hash=self._action_token_provider.hash(confirmation_token),
                issued_at=created_at,
                expires_at=confirmation_expires_at,
                updated_at=created_at,
                communication_id=communication_id,
                pending_handle_hash=pending_handle_hash,
            )

            repositories.accounts.add(account)
            repositories.account_action_tokens.add(confirmation_token_entity)
            repositories.events.add(
                AccountCreatedEvent(
                    payload=AccountCreatedPayload(
                        account_id=account_id,
                        status=account.status,
                        created_at=created_at.isoformat(),
                    )
                )
            )

            return AccountRegistrationResult(
                pending_handle=pending_handle,
                account_id=account_id,
                identity_action_token_id=identity_action_token_id,
                communication_id=communication_id,
                confirmation_token=confirmation_token,
                confirmation_expires_at=confirmation_expires_at,
            )

    @staticmethod
    def _to_delivery_request(
        result: AccountRegistrationResult,
        registration: AccountRegistration,
    ) -> ConfirmationDeliveryRequest | None:
        if (
            result.account_id is None
            or result.identity_action_token_id is None
            or result.communication_id is None
            or result.confirmation_token is None
            or result.confirmation_expires_at is None
        ):
            return None

        return ConfirmationDeliveryRequest(
            communication_id=result.communication_id,
            identity_action_token_id=result.identity_action_token_id,
            account_id=result.account_id,
            recipient_email=registration.email,
            recipient_name=registration.display_name,
            confirmation_token=result.confirmation_token,
            expires_at=result.confirmation_expires_at,
        )
