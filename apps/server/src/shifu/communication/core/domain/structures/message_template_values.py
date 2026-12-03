from datetime import datetime
from typing import ClassVar

from shifu.communication.core.domain.enums import CommunicationType
from shifu.communication.core.domain.errors import InvalidCommunicationError
from shifu.shared.core.domain.structures import NonEmptyText, structure


@structure
class MessageTemplateValues:
    """The declared values accepted by the transactional e-mail templates."""

    _VALUE_NAMES_BY_TYPE: ClassVar[dict[CommunicationType, frozenset[str]]] = {
        CommunicationType.ACCOUNT_CONFIRMATION: frozenset(
            {'display_name', 'action_url', 'expires_at'}
        ),
        CommunicationType.PASSWORD_RECOVERY: frozenset({'action_url', 'expires_at'}),
        CommunicationType.GUARDIAN_AUTHORIZATION_REQUEST: frozenset(
            {'display_name', 'action_url', 'expires_at'}
        ),
        CommunicationType.GUARDIAN_AUTHORIZATION_CONFIRMATION: frozenset(
            {'display_name', 'action_url'}
        ),
        CommunicationType.ACCOUNT_CLOSURE_NOTICE: frozenset({'display_name'}),
    }

    action_url: str | None = None
    expires_at: datetime | None = None
    display_name: str | None = None

    def __post_init__(self) -> None:
        if self.display_name is not None:
            object.__setattr__(
                self,
                'display_name',
                NonEmptyText.create(
                    self.display_name, error_type=InvalidCommunicationError
                ).value,
            )
        if self.action_url is not None:
            object.__setattr__(
                self,
                'action_url',
                NonEmptyText.create(
                    self.action_url, error_type=InvalidCommunicationError
                ).value,
            )

    @classmethod
    def value_names_for(cls, message_type: CommunicationType) -> frozenset[str]:
        """Return the exact value names one message type accepts."""

        value_names = cls._VALUE_NAMES_BY_TYPE.get(message_type)
        if value_names is None:
            raise InvalidCommunicationError
        return value_names

    def ensure_matches(self, message_type: CommunicationType) -> None:
        """Reject values that are missing or extra for the message type."""

        provided_names = frozenset(
            name
            for name, value in (
                ('display_name', self.display_name),
                ('action_url', self.action_url),
                ('expires_at', self.expires_at),
            )
            if value is not None
        )
        if provided_names != self.value_names_for(message_type):
            raise InvalidCommunicationError


AccountConfirmationMessageValues = MessageTemplateValues
PasswordRecoveryMessageValues = MessageTemplateValues
