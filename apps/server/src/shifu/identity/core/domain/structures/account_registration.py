from datetime import datetime
from typing import Literal

from shifu.identity.core.domain.errors import (
    InvalidDisplayNameError,
    InvalidEmailError,
    InvalidPasswordError,
)
from shifu.shared.core.domain.structures import EmailAddress, NonEmptyText, structure


@structure
class AccountRegistration:
    display_name: str
    email: str
    password: str
    age_range: Literal['adult', 'teen', 'child']
    privacy_policy_accepted: bool
    privacy_policy_version: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            'display_name',
            NonEmptyText.create(
                self.display_name, error_type=InvalidDisplayNameError
            ).value,
        )
        object.__setattr__(
            self,
            'email',
            EmailAddress.create(self.email, error_type=InvalidEmailError).value,
        )
        if len(self.password) < 8:
            raise InvalidPasswordError

    @classmethod
    def create(
        cls,
        *,
        display_name: str,
        email: str,
        password: str,
        age_range: Literal['adult', 'teen', 'child'],
        privacy_policy_accepted: bool,
        privacy_policy_version: str,
    ) -> 'AccountRegistration':
        return cls(
            display_name=display_name,
            email=email,
            password=password,
            age_range=age_range,
            privacy_policy_accepted=privacy_policy_accepted,
            privacy_policy_version=privacy_policy_version,
        )


@structure
class AccountRegistrationResult:
    """Internal result; raw handles and tokens never cross the browser boundary."""

    pending_handle: str
    account_id: str | None
    identity_action_token_id: str | None
    communication_id: str | None
    confirmation_token: str | None
    confirmation_expires_at: datetime | None

    @property
    def is_decoy(self) -> bool:
        """A decoy result hides whether the e-mail already had an account."""
        return self.account_id is None
