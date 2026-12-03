from shifu.identity.core.domain.entities import Account
from shifu.identity.core.domain.enums import AccountStatus
from shifu.identity.core.domain.errors import (
    AccountDeletionNotAllowedError,
    InvalidCurrentPasswordError,
)
from shifu.identity.core.domain.structures import (
    AccountErasureResult,
    DeleteAccountInput,
)
from shifu.identity.core.interfaces import IdentityDatabase, PasswordHashingProvider
from shifu.identity.core.use_cases.account_closure import AccountClosure
from shifu.shared.core.domain.errors import AuthorizationError
from shifu.shared.core.domain.structures import AuthenticatedUser
from shifu.shared.core.interfaces import ClockProvider


class DeleteAccountUseCase:
    def __init__(
        self,
        identity_database: IdentityDatabase,
        clock_provider: ClockProvider,
        password_hashing_provider: PasswordHashingProvider,
    ) -> None:
        self._identity_database = identity_database
        self._clock_provider = clock_provider
        self._password_hashing_provider = password_hashing_provider

    def execute(
        self, user: AuthenticatedUser, request: DeleteAccountInput
    ) -> AccountErasureResult:
        if not request.confirmed:
            raise AccountDeletionNotAllowedError
        if request.account_id != user.account_id:
            raise AuthorizationError

        with self._identity_database.account_closure_transaction(
            request.account_id
        ) as repositories:
            existing = repositories.account_erasures.find_result(request.erasure_id)
            if existing is not None:
                owner = repositories.account_erasures.find_account_id(
                    request.erasure_id
                )
                if owner is None or owner != user.account_id:
                    raise AuthorizationError
                return existing

            account = repositories.accounts.find_by_id(request.account_id)
            if account is None:
                raise AccountDeletionNotAllowedError
            self._validate_actor(account, user)
            if not self._password_hashing_provider.verify(
                request.current_password, account.password_hash
            ):
                raise InvalidCurrentPasswordError
            closed_at = self._clock_provider.now()
            AccountClosure().close(repositories, account, closed_at, request.erasure_id)
            return AccountErasureResult(
                state='closed', closed_at=closed_at, erasure='pending'
            )

    @staticmethod
    def _validate_actor(account: Account, user: AuthenticatedUser) -> None:
        if account.status is not AccountStatus.ACTIVE:
            raise AccountDeletionNotAllowedError
        if (
            user.session_id is None
            or user.token_access_version is None
            or user.account_access_version != account.access_version
            or not account.accepts_access(user.session_id, user.token_access_version)
        ):
            raise AuthorizationError
