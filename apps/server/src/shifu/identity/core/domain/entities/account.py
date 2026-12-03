from datetime import datetime, timedelta
from typing import ClassVar

from shifu.identity.core.domain.enums import (
    AccountAgeRange,
    AccountAppearance,
    AccountDeletionReason,
    AccountStatus,
)
from shifu.identity.core.domain.errors import (
    AccountConfirmationNotAllowedError,
    AccountDeletionNotAllowedError,
    InvalidDisplayNameError,
    InvalidEmailError,
    InvalidPasswordError,
)
from shifu.shared.core.domain.entities import entity
from shifu.shared.core.domain.structures import EmailAddress, NonEmptyText


@entity
class Account:
    GUARDIAN_CONSENT_LIFETIME: ClassVar[timedelta] = timedelta(days=30)

    id: str
    display_name: str
    email: str
    password_hash: str
    status: AccountStatus
    access_version: int
    time_zone: str | None
    created_at: datetime
    updated_at: datetime
    appearance: AccountAppearance = AccountAppearance.SYSTEM
    confirmed_at: datetime | None = None
    deleted_at: datetime | None = None
    deletion_reason: AccountDeletionReason | None = None
    retained_session_id: str | None = None
    retained_session_access_version: int | None = None
    age_range: AccountAgeRange | None = None
    privacy_policy_accepted_at: datetime | None = None
    privacy_policy_version: str | None = None

    def __post_init__(self) -> None:
        self.display_name = NonEmptyText.create(
            self.display_name, error_type=InvalidDisplayNameError
        ).value
        self._validate_retained_session(self.access_version)
        self.email = EmailAddress.create(self.email, error_type=InvalidEmailError).value
        if self.status is AccountStatus.PENDING_CONFIRMATION and self.confirmed_at:
            raise AccountConfirmationNotAllowedError

        if self.status in {AccountStatus.ACTIVE, AccountStatus.AWAITING_GUARDIAN} and (
            self.confirmed_at is None
            or self.deleted_at is not None
            or self.deletion_reason is not None
        ):
            raise AccountConfirmationNotAllowedError

        if self.status is AccountStatus.DELETED and (
            self.deleted_at is None or self.deletion_reason is None
        ):
            raise AccountDeletionNotAllowedError

        acceptance = (
            self.age_range,
            self.privacy_policy_accepted_at,
            self.privacy_policy_version,
        )
        if any(value is None for value in acceptance) and any(
            value is not None for value in acceptance
        ):
            raise AccountConfirmationNotAllowedError

    @classmethod
    def create(
        cls,
        *,
        id: str,
        display_name: str,
        email: str,
        password_hash: str,
        status: AccountStatus,
        access_version: int,
        time_zone: str | None,
        created_at: datetime,
        updated_at: datetime,
        appearance: AccountAppearance = AccountAppearance.SYSTEM,
        confirmed_at: datetime | None = None,
        deleted_at: datetime | None = None,
        deletion_reason: AccountDeletionReason | None = None,
        retained_session_id: str | None = None,
        retained_session_access_version: int | None = None,
        age_range: AccountAgeRange | None = None,
        privacy_policy_accepted_at: datetime | None = None,
        privacy_policy_version: str | None = None,
    ) -> 'Account':
        return cls(
            id=id,
            display_name=display_name,
            email=email,
            password_hash=password_hash,
            status=status,
            access_version=access_version,
            time_zone=time_zone,
            created_at=created_at,
            updated_at=updated_at,
            appearance=appearance,
            confirmed_at=confirmed_at,
            deleted_at=deleted_at,
            deletion_reason=deletion_reason,
            retained_session_id=retained_session_id,
            retained_session_access_version=retained_session_access_version,
            age_range=age_range,
            privacy_policy_accepted_at=privacy_policy_accepted_at,
            privacy_policy_version=privacy_policy_version,
        )

    def confirm(self, confirmed_at: datetime) -> None:
        """Confirm the e-mail; a teen account still waits for its guardian."""
        if self.status is not AccountStatus.PENDING_CONFIRMATION:
            raise AccountConfirmationNotAllowedError

        self.status = (
            AccountStatus.AWAITING_GUARDIAN
            if self.age_range is AccountAgeRange.TEEN
            else AccountStatus.ACTIVE
        )
        self._clear_retained_session()
        self.access_version += 1
        self.confirmed_at = confirmed_at
        self.updated_at = confirmed_at

    def authorize_by_guardian(self, authorized_at: datetime) -> None:
        if self.status is not AccountStatus.AWAITING_GUARDIAN:
            raise AccountConfirmationNotAllowedError

        self.status = AccountStatus.ACTIVE
        self._clear_retained_session()
        self.access_version += 1
        self.updated_at = authorized_at

    def close_by_guardian(
        self, closed_at: datetime, reason: AccountDeletionReason
    ) -> None:
        if self.status not in {
            AccountStatus.AWAITING_GUARDIAN,
            AccountStatus.ACTIVE,
        } or reason not in {
            AccountDeletionReason.GUARDIAN_REFUSED,
            AccountDeletionReason.GUARDIAN_REVOKED,
        }:
            raise AccountDeletionNotAllowedError

        self._close(closed_at, reason)

    def expire(self, expired_at: datetime) -> None:
        reasons = {
            AccountStatus.PENDING_CONFIRMATION: (
                AccountDeletionReason.UNCONFIRMED_ACCOUNT_EXPIRED
            ),
            AccountStatus.AWAITING_GUARDIAN: (
                AccountDeletionReason.GUARDIAN_CONSENT_EXPIRED
            ),
        }
        reason = reasons.get(self.status)
        if reason is None:
            raise AccountDeletionNotAllowedError

        self._close(expired_at, reason)
        self._clear_age_and_acceptance()

    def delete(
        self,
        deleted_at: datetime,
        reason: AccountDeletionReason = AccountDeletionReason.USER_REQUESTED,
    ) -> None:
        if self.status is not AccountStatus.ACTIVE:
            raise AccountDeletionNotAllowedError

        self._close(deleted_at, reason)

    def anonymize(self, *, replacement_email: str, updated_at: datetime) -> None:
        if self.status is not AccountStatus.DELETED:
            raise AccountDeletionNotAllowedError
        self.display_name = 'Conta encerrada'
        self.email = EmailAddress.create(
            replacement_email, error_type=InvalidEmailError
        ).value
        self.password_hash = ''
        self.time_zone = None
        self._clear_retained_session()
        self._clear_age_and_acceptance()
        self.updated_at = updated_at

    def change_display_name(self, display_name: str, updated_at: datetime) -> None:
        if self.status is not AccountStatus.ACTIVE:
            raise AccountConfirmationNotAllowedError

        self.display_name = NonEmptyText.create(
            display_name, error_type=InvalidDisplayNameError
        ).value
        self.updated_at = updated_at

    def invalidate_other_accesses(self, updated_at: datetime) -> None:
        self._clear_retained_session()
        self.access_version += 1
        self.updated_at = updated_at

    def replace_password(
        self,
        password_hash: str,
        updated_at: datetime,
        *,
        retained_session_id: str | None = None,
        retained_session_access_version: int | None = None,
    ) -> None:
        if not password_hash:
            raise InvalidPasswordError

        previous_pair = (self.retained_session_id, self.retained_session_access_version)
        self.retained_session_id = retained_session_id
        self.retained_session_access_version = retained_session_access_version
        try:
            self._validate_retained_session(self.access_version + 1)
        except InvalidPasswordError:
            self.retained_session_id, self.retained_session_access_version = (
                previous_pair
            )
            raise
        self.password_hash = password_hash
        self.access_version += 1
        self.updated_at = updated_at

    def is_awaiting_guardian(self, now: datetime) -> bool:
        """Awaiting a guardian and still inside the time allowed to authorize."""
        return (
            self.status is AccountStatus.AWAITING_GUARDIAN
            and now < self.created_at + self.GUARDIAN_CONSENT_LIFETIME
        )

    def accepts_access(self, session_id: str, access_version: int) -> bool:
        return self.status is AccountStatus.ACTIVE and (
            access_version == self.access_version
            or (
                session_id == self.retained_session_id
                and access_version == self.retained_session_access_version
            )
        )

    def _close(self, closed_at: datetime, reason: AccountDeletionReason) -> None:
        self._clear_retained_session()
        self.status = AccountStatus.DELETED
        self.access_version += 1
        self.deleted_at = closed_at
        self.deletion_reason = reason
        self.updated_at = closed_at

    def _clear_age_and_acceptance(self) -> None:
        self.age_range = None
        self.privacy_policy_accepted_at = None
        self.privacy_policy_version = None

    def _clear_retained_session(self) -> None:
        self.retained_session_id = None
        self.retained_session_access_version = None

    def _validate_retained_session(self, version: int) -> None:
        if (
            self.retained_session_id is None
            and self.retained_session_access_version is None
        ):
            return
        if (
            not self.retained_session_id
            or self.retained_session_access_version is None
            or isinstance(self.retained_session_access_version, bool)
            or not 0 < self.retained_session_access_version < version
        ):
            raise InvalidPasswordError
