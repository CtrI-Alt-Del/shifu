import secrets
from collections.abc import AsyncIterator
from contextlib import AsyncExitStack
from typing import Annotated, cast

from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from shifu.identity.core.interfaces import (
    AccountDataWorkbookProvider,
    IdentityDatabase,
)
from shifu.identity.core.interfaces import (
    ActionTokenProvider,
    ClosureNoticeSealProvider,
    ConfirmationDeliveryGateway,
    GuardianConfirmationSealProvider,
    GuardianConsentDeliveryGateway,
    PasswordRecoveryDeliveryGateway,
)
from shifu.identity.providers.auth.password_hashing.argon2id_hash_provider import (
    Argon2idHashProvider,
)
from shifu.identity.providers.account_data_export import (
    OpenpyxlAccountDataWorkbookProvider,
)
from shifu.identity.providers.security import (
    FernetClosureNoticeSealProvider,
    FernetGuardianConfirmationSealProvider,
    PendingConfirmationHandleProvider,
)
from shifu.shared.constants import ENVIRONMENT
from shifu.shared.core.domain.errors import AuthorizationError
from shifu.shared.core.domain.structures import AuthenticatedUser
from shifu.shared.core.interfaces import (
    AccountActivityProvider,
    AccountDataExportProvider,
    AuthenticationProvider,
    ClockProvider,
    IdentifierProvider,
)
from shifu.shared.pipes import AuthenticationPipe
from shifu.shared.providers.system_clock_provider import SystemClockProvider
from shifu.shared.providers.system_identifier_provider import SystemIdentifierProvider


_BEARER_SCHEME = HTTPBearer(auto_error=False)


class IdentityPipe:
    @staticmethod
    def require_bff(
        x_shifu_bff_secret: Annotated[str | None, Header()] = None,
    ) -> None:
        if not x_shifu_bff_secret or not secrets.compare_digest(
            x_shifu_bff_secret,
            ENVIRONMENT.bff_shared_secret,
        ):
            raise IdentityPipe._unauthorized()

    @staticmethod
    def get_database(request: Request) -> IdentityDatabase:
        return request.app.state.identity_database

    @staticmethod
    def get_password_hashing_provider() -> Argon2idHashProvider:
        return Argon2idHashProvider()

    @staticmethod
    def get_action_token_provider() -> ActionTokenProvider:
        return PendingConfirmationHandleProvider()

    @staticmethod
    def get_pending_confirmation_handle_provider() -> ActionTokenProvider:
        return PendingConfirmationHandleProvider()

    @staticmethod
    def get_confirmation_delivery_gateway(
        request: Request,
    ) -> ConfirmationDeliveryGateway:
        return cast(
            'ConfirmationDeliveryGateway',
            request.app.state.confirmation_delivery_gateway,
        )

    @staticmethod
    def get_password_recovery_delivery_gateway(
        request: Request,
    ) -> PasswordRecoveryDeliveryGateway:
        return cast(
            'PasswordRecoveryDeliveryGateway',
            request.app.state.password_recovery_delivery_gateway,
        )

    @staticmethod
    def get_guardian_consent_delivery_gateway(
        request: Request,
    ) -> GuardianConsentDeliveryGateway:
        return cast(
            'GuardianConsentDeliveryGateway',
            request.app.state.guardian_consent_delivery_gateway,
        )

    @staticmethod
    def get_closure_notice_seal_provider() -> ClosureNoticeSealProvider:
        return FernetClosureNoticeSealProvider(ENVIRONMENT.closure_notice_seal_key)

    @staticmethod
    def get_guardian_confirmation_seal_provider() -> GuardianConfirmationSealProvider:
        return FernetGuardianConfirmationSealProvider(
            ENVIRONMENT.closure_notice_seal_key
        )

    @staticmethod
    def get_recovery_handle_provider() -> ActionTokenProvider:
        return PendingConfirmationHandleProvider()

    @staticmethod
    def get_authentication_provider(request: Request) -> AuthenticationProvider:
        return AuthenticationPipe.get_authentication_provider(request)

    @staticmethod
    def get_account_activity_provider(request: Request) -> AccountActivityProvider:
        return request.app.state.account_activity_provider

    @staticmethod
    def get_account_data_export_providers(
        request: Request,
    ) -> dict[str, AccountDataExportProvider]:
        return request.app.state.account_data_export_providers

    @staticmethod
    def get_account_data_workbook_provider() -> AccountDataWorkbookProvider:
        return OpenpyxlAccountDataWorkbookProvider()

    @staticmethod
    async def get_authenticated_user(
        credentials: Annotated[
            HTTPAuthorizationCredentials | None,
            Depends(_BEARER_SCHEME),
        ],
        provider: Annotated[
            AuthenticationProvider,
            Depends(get_authentication_provider),
        ],
        activity_provider: Annotated[
            AccountActivityProvider,
            Depends(get_account_activity_provider),
        ],
    ) -> AsyncIterator[AuthenticatedUser]:
        user = IdentityPipe.get_authenticated_user_unscoped(
            credentials=credentials,
            provider=provider,
        )
        stack = AsyncExitStack()
        if credentials is None or credentials.scheme.lower() != 'bearer':
            raise IdentityPipe._unauthorized()
        try:
            await stack.enter_async_context(
                activity_provider.async_activity(user.account_id, actor=user)
            )
        except AuthorizationError as error:
            await stack.aclose()
            raise IdentityPipe._unauthorized() from error
        try:
            yield user
        finally:
            await stack.aclose()

    @staticmethod
    def get_authenticated_user_unscoped(
        credentials: Annotated[
            HTTPAuthorizationCredentials | None,
            Depends(_BEARER_SCHEME),
        ],
        provider: Annotated[
            AuthenticationProvider,
            Depends(get_authentication_provider),
        ],
    ) -> AuthenticatedUser:
        if credentials is None or credentials.scheme.lower() != 'bearer':
            raise IdentityPipe._unauthorized()
        try:
            return provider.authenticate(credentials.credentials)
        except AuthorizationError as error:
            raise IdentityPipe._unauthorized() from error

    @staticmethod
    def _unauthorized() -> HTTPException:
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                'code': 'unauthorized',
                'message': 'Acesso não autorizado.',
            },
        )

    @staticmethod
    def get_identifier_provider() -> IdentifierProvider:
        return SystemIdentifierProvider()

    @staticmethod
    def get_clock_provider() -> ClockProvider:
        return SystemClockProvider()
