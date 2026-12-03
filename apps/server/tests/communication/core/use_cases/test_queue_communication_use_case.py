from datetime import UTC, datetime
from typing import Any
from unittest.mock import create_autospec

import pytest

from shifu.communication.core.domain.entities import Communication
from shifu.communication.core.domain.enums import (
    CommunicationChannel,
    CommunicationStatus,
    CommunicationType,
)
from shifu.communication.core.domain.events import CommunicationQueuedEvent
from shifu.communication.core.domain.errors import InvalidCommunicationError
from shifu.communication.core.domain.structures import (
    CommunicationRequest,
    MessageContent,
    MessageTemplateValues,
    SecretEnvelope,
)
from shifu.communication.core.interfaces import (
    CommunicationDatabase,
    CommunicationDatabaseRepositories,
    SecretEnvelopeProvider,
)
from shifu.communication.core.use_cases import QueueCommunicationUseCase
from shifu.identity.core.domain.errors import AccountNotActiveError
from shifu.shared.core.interfaces import (
    AccountActivityProvider,
    ClockProvider,
    IdentifierProvider,
)


_EXPIRES_AT = datetime(2026, 1, 8, 12, 0, tzinfo=UTC)
_CONTENT = MessageContent(subject='Assunto', html='<p>Corpo</p>', text=None)


def _request_arguments(message_type: CommunicationType) -> dict[str, Any]:
    """Return the exact valid data of one guardian-related message type."""

    arguments: dict[str, Any] = {
        'communication_id': '01JCOMMUNICATION000000000000002',
        'identity_action_token_id': None,
        'account_id': '01JACCOUNT000000000000000001',
        'type': message_type,
        'channel': CommunicationChannel.EMAIL,
        'recipient_email': 'guardian@example.com',
        'recipient_name': None,
        'expires_at': None,
    }
    if message_type is CommunicationType.GUARDIAN_AUTHORIZATION_REQUEST:
        arguments['identity_action_token_id'] = '01JGUARDIANTOKEN00000000001'
        arguments['idempotency_key'] = arguments['communication_id']
        arguments['expires_at'] = _EXPIRES_AT
        arguments['message_values'] = MessageTemplateValues(
            display_name='Ana',
            action_url='https://shifu.example/guardian-consent?token=secret',
            expires_at=_EXPIRES_AT,
        )
    elif message_type is CommunicationType.GUARDIAN_AUTHORIZATION_CONFIRMATION:
        arguments['idempotency_key'] = arguments['communication_id']
        arguments['message_values'] = MessageTemplateValues(
            display_name='Ana',
            action_url='https://shifu.example/guardian-consent/revoke?token=secret',
        )
    else:
        arguments['account_id'] = None
        arguments['recipient_email'] = 'ana@example.com'
        arguments['idempotency_key'] = 'account-closure-notice:erasure-1'
        arguments['expires_at'] = _EXPIRES_AT
        arguments['message_values'] = MessageTemplateValues(display_name='Ana')
    return arguments


_GUARDIAN_TYPES = (
    CommunicationType.GUARDIAN_AUTHORIZATION_REQUEST,
    CommunicationType.GUARDIAN_AUTHORIZATION_CONFIRMATION,
    CommunicationType.ACCOUNT_CLOSURE_NOTICE,
)

_REQUEST = CommunicationType.GUARDIAN_AUTHORIZATION_REQUEST
_CONFIRMATION = CommunicationType.GUARDIAN_AUTHORIZATION_CONFIRMATION
_CLOSURE = CommunicationType.ACCOUNT_CLOSURE_NOTICE

_URL = 'https://shifu.example/link'

_INVALID_CHANGES: tuple[tuple[CommunicationType, dict[str, Any]], ...] = (
    (_REQUEST, {'account_id': None}),
    (_REQUEST, {'identity_action_token_id': None}),
    (_REQUEST, {'recipient_name': 'Responsável'}),
    (_REQUEST, {'expires_at': None}),
    (_REQUEST, {'content': _CONTENT}),
    (_REQUEST, {'message_values': None, 'content': _CONTENT}),
    (
        _REQUEST,
        {
            'message_values': MessageTemplateValues(
                action_url=_URL, expires_at=_EXPIRES_AT
            )
        },
    ),
    (
        _REQUEST,
        {
            'message_values': MessageTemplateValues(
                display_name='Ana', expires_at=_EXPIRES_AT
            )
        },
    ),
    (
        _REQUEST,
        {'message_values': MessageTemplateValues(display_name='Ana', action_url=_URL)},
    ),
    (_CONFIRMATION, {'account_id': None}),
    (_CONFIRMATION, {'identity_action_token_id': '01JGUARDIANTOKEN00000000001'}),
    (_CONFIRMATION, {'recipient_name': 'Responsável'}),
    (_CONFIRMATION, {'expires_at': _EXPIRES_AT}),
    (_CONFIRMATION, {'content': _CONTENT}),
    (_CONFIRMATION, {'message_values': MessageTemplateValues(action_url=_URL)}),
    (_CONFIRMATION, {'message_values': MessageTemplateValues(display_name='Ana')}),
    (
        _CONFIRMATION,
        {
            'message_values': MessageTemplateValues(
                display_name='Ana', action_url=_URL, expires_at=_EXPIRES_AT
            )
        },
    ),
    (_CLOSURE, {'account_id': '01JACCOUNT000000000000000001'}),
    (_CLOSURE, {'identity_action_token_id': '01JGUARDIANTOKEN00000000001'}),
    (_CLOSURE, {'recipient_name': 'Ana'}),
    (_CLOSURE, {'expires_at': None}),
    (_CLOSURE, {'content': _CONTENT}),
    (_CLOSURE, {'message_values': MessageTemplateValues()}),
    (
        _CLOSURE,
        {'message_values': MessageTemplateValues(display_name='Ana', action_url=_URL)},
    ),
    (
        _CLOSURE,
        {
            'message_values': MessageTemplateValues(
                display_name='Ana', expires_at=_EXPIRES_AT
            )
        },
    ),
    (_CLOSURE, {'idempotency_key': ''}),
    (_CLOSURE, {'idempotency_key': 'account-closure-notice:'}),
    (_CLOSURE, {'idempotency_key': 'another-prefix:erasure-1'}),
)


def _guardian_request(
    message_type: CommunicationType,
    changes: dict[str, Any] | None = None,
) -> CommunicationRequest:
    arguments = _request_arguments(message_type)
    arguments.update(changes or {})
    return CommunicationRequest(**arguments)


class TestQueueCommunicationUseCase:
    IDENTITY_ACTION_TOKEN_ID = '01JCONFIRMATION000000000000001'

    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.communication_database = create_autospec(
            CommunicationDatabase,
            instance=True,
        )
        self.repositories = create_autospec(
            CommunicationDatabaseRepositories,
            instance=True,
        )
        self.communication_database.transaction.return_value.__enter__.return_value = (
            self.repositories
        )
        self.repositories.communications.find_by_id.return_value = None
        self.repositories.communications.find_by_idempotency_key.return_value = None
        self.id_provider = create_autospec(IdentifierProvider, instance=True)
        self.clock_provider = create_autospec(ClockProvider, instance=True)
        self.envelope_provider = create_autospec(
            SecretEnvelopeProvider,
            instance=True,
        )
        self.account_activity_provider = create_autospec(
            AccountActivityProvider,
            instance=True,
        )
        self.created_at = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
        self.clock_provider.now.return_value = self.created_at
        self.envelope_provider.encrypt.return_value = SecretEnvelope(
            ciphertext='encrypted-content',
            key_id='current',
        )
        self.subject = QueueCommunicationUseCase(
            self.communication_database,
            self.id_provider,
            self.clock_provider,
            self.envelope_provider,
            self.account_activity_provider,
        )
        self.request = CommunicationRequest(
            communication_id='01JCOMMUNICATION000000000000001',
            identity_action_token_id=self.IDENTITY_ACTION_TOKEN_ID,
            account_id='01JACCOUNT000000000000000001',
            type=CommunicationType.ACCOUNT_CONFIRMATION,
            channel=CommunicationChannel.EMAIL,
            recipient_email=' Learner@Example.com ',
            recipient_name='Pessoa Aprendente',
            content=MessageContent(
                subject='Confirme seu e-mail',
                html='<p>Confirme</p>',
                text='Confirme',
            ),
        )
        self.envelope_provider.decrypt.return_value = self.request.content

    def test_should_persist_preassigned_identity_and_id_only_queue_event(self) -> None:
        result = self.subject.execute(self.request)

        assert result.id == self.request.communication_id
        assert result.identity_action_token_id == (
            self.request.identity_action_token_id
        )
        assert result.status is CommunicationStatus.PENDING
        assert result.recipient_email == 'learner@example.com'
        assert result.content is None
        assert result.encrypted_content == self.envelope_provider.encrypt.return_value
        self.envelope_provider.encrypt.assert_called_once_with(self.request.content)
        self.repositories.communications.add.assert_called_once_with(result)

        event = self.repositories.events.add.call_args.args[0]

        assert isinstance(event, CommunicationQueuedEvent)
        assert event.payload.communication_id == result.id
        assert not hasattr(event.payload, 'account_id')
        assert not hasattr(event.payload, 'recipient_email')
        self.account_activity_provider.activity.assert_called_once_with(
            self.request.account_id,
            allow_pending_confirmation=True,
        )

    def test_should_not_persist_communication_for_a_closed_account(self) -> None:
        self.account_activity_provider.activity.return_value.__enter__.side_effect = (
            AccountNotActiveError
        )

        with pytest.raises(AccountNotActiveError):
            self.subject.execute(self.request)

        self.communication_database.transaction.assert_not_called()

    def test_should_return_existing_request_without_reencrypting_or_republishing(
        self,
    ) -> None:
        existing = Communication.create(
            id=self.request.communication_id,
            account_id=self.request.account_id,
            type=self.request.type,
            channel=self.request.channel,
            recipient_email=self.request.recipient_email,
            recipient_name=self.request.recipient_name,
            content=None,
            status=CommunicationStatus.PENDING,
            idempotency_key=self.request.idempotency_key,
            created_at=self.created_at,
            updated_at=self.created_at,
            identity_action_token_id=self.request.identity_action_token_id,
            encrypted_content=self.envelope_provider.encrypt.return_value,
        )
        self.repositories.communications.find_by_id.return_value = existing

        result = self.subject.execute(self.request)

        assert result is existing
        self.envelope_provider.encrypt.assert_not_called()
        self.repositories.communications.add.assert_not_called()
        self.repositories.events.add.assert_not_called()
        self.clock_provider.now.assert_not_called()

    def test_should_reject_replay_when_incident_payload_changed(self) -> None:
        existing = Communication.create(
            id=self.request.communication_id,
            account_id=self.request.account_id,
            type=self.request.type,
            channel=self.request.channel,
            recipient_email=self.request.recipient_email,
            recipient_name=self.request.recipient_name,
            content=None,
            status=CommunicationStatus.PENDING,
            idempotency_key=self.request.idempotency_key,
            created_at=self.created_at,
            updated_at=self.created_at,
            identity_action_token_id=self.request.identity_action_token_id,
            encrypted_content=self.envelope_provider.encrypt.return_value,
        )
        self.repositories.communications.find_by_id.return_value = existing
        self.envelope_provider.decrypt.return_value = MessageContent(
            subject='Alterado',
            html='<p>Alterado</p>',
            text='Alterado',
        )

        with pytest.raises(InvalidCommunicationError):
            self.subject.execute(self.request)

        self.repositories.communications.add.assert_not_called()
        self.repositories.events.add.assert_not_called()

    def test_should_reject_an_uncontrolled_message_type_before_transaction(
        self,
    ) -> None:
        with pytest.raises(InvalidCommunicationError):
            CommunicationRequest(
                communication_id=self.request.communication_id,
                identity_action_token_id=self.request.identity_action_token_id,
                account_id=self.request.account_id,
                type='marketing',  # type: ignore[arg-type]
                channel=CommunicationChannel.EMAIL,
                recipient_email=self.request.recipient_email,
                recipient_name=self.request.recipient_name,
                content=self.request.content,
            )

        self.communication_database.transaction.assert_not_called()

    @pytest.mark.parametrize('message_type', _GUARDIAN_TYPES)
    def test_should_queue_each_guardian_message_with_only_its_declared_data(
        self,
        message_type: CommunicationType,
    ) -> None:
        request = _guardian_request(message_type)

        result = self.subject.execute(request)

        assert result.type is message_type
        assert result.account_id == request.account_id
        assert result.identity_action_token_id == request.identity_action_token_id
        assert result.recipient_name is None
        assert result.content is None
        assert result.expires_at == request.expires_at
        assert result.idempotency_key == request.idempotency_key
        self.envelope_provider.encrypt.assert_called_once_with(request.message_values)
        self.repositories.communications.add.assert_called_once_with(result)
        event = self.repositories.events.add.call_args.args[0]

        assert isinstance(event, CommunicationQueuedEvent)
        assert event.payload.communication_id == result.id
        if request.account_id is None:
            self.account_activity_provider.activity.assert_not_called()
        else:
            self.account_activity_provider.activity.assert_called_once_with(
                request.account_id,
                allow_pending_confirmation=True,
            )

    @pytest.mark.parametrize(('message_type', 'changes'), _INVALID_CHANGES)
    def test_should_reject_missing_or_extra_data_before_any_effect(
        self,
        message_type: CommunicationType,
        changes: dict[str, Any],
    ) -> None:
        with pytest.raises(InvalidCommunicationError):
            _guardian_request(message_type, changes)

        self.communication_database.transaction.assert_not_called()
        self.envelope_provider.encrypt.assert_not_called()

    @pytest.mark.parametrize(
        ('message_type', 'values'),
        [
            (
                CommunicationType.ACCOUNT_CONFIRMATION,
                MessageTemplateValues(display_name='Ana', expires_at=_EXPIRES_AT),
            ),
            (
                CommunicationType.ACCOUNT_CONFIRMATION,
                MessageTemplateValues(display_name='Ana', action_url=_URL),
            ),
            (
                CommunicationType.PASSWORD_RECOVERY,
                MessageTemplateValues(expires_at=_EXPIRES_AT),
            ),
            (
                CommunicationType.PASSWORD_RECOVERY,
                MessageTemplateValues(action_url=_URL),
            ),
        ],
    )
    def test_should_still_require_the_link_and_expiry_of_action_messages(
        self,
        message_type: CommunicationType,
        values: MessageTemplateValues,
    ) -> None:
        with pytest.raises(InvalidCommunicationError):
            CommunicationRequest(
                communication_id=self.request.communication_id,
                identity_action_token_id=self.IDENTITY_ACTION_TOKEN_ID,
                account_id=self.request.account_id,
                type=message_type,
                channel=CommunicationChannel.EMAIL,
                recipient_email=self.request.recipient_email,
                recipient_name=None,
                message_values=values,
            )

    def test_should_keep_the_first_closure_notice_when_retried_with_a_new_id(
        self,
    ) -> None:
        request = _guardian_request(_CLOSURE)
        existing = self._persisted(request)
        self.repositories.communications.find_by_idempotency_key.return_value = existing
        self.envelope_provider.decrypt.return_value = request.message_values
        retried = _guardian_request(
            _CLOSURE, {'communication_id': '01JCOMMUNICATION000000000000009'}
        )

        result = self.subject.execute(retried)

        assert result is existing
        self.repositories.communications.add.assert_not_called()
        self.repositories.events.add.assert_not_called()
        self.envelope_provider.encrypt.assert_not_called()

    def test_should_reject_a_closure_notice_retry_for_another_recipient(self) -> None:
        request = _guardian_request(_CLOSURE)
        existing = self._persisted(request)
        self.repositories.communications.find_by_idempotency_key.return_value = existing
        self.envelope_provider.decrypt.return_value = request.message_values
        changed = _guardian_request(
            _CLOSURE,
            {
                'communication_id': '01JCOMMUNICATION000000000000009',
                'recipient_email': 'other@example.com',
            },
        )

        with pytest.raises(InvalidCommunicationError):
            self.subject.execute(changed)

        self.repositories.communications.add.assert_not_called()

    def test_should_reject_a_new_id_for_the_same_key_on_other_message_types(
        self,
    ) -> None:
        request = _guardian_request(_CONFIRMATION)
        existing = self._persisted(request)
        self.repositories.communications.find_by_idempotency_key.return_value = existing
        self.envelope_provider.decrypt.return_value = request.message_values
        changed = _guardian_request(
            _CONFIRMATION, {'communication_id': '01JCOMMUNICATION000000000000009'}
        )

        with pytest.raises(InvalidCommunicationError):
            self.subject.execute(changed)

        self.repositories.communications.add.assert_not_called()

    def _persisted(self, request: CommunicationRequest) -> Communication:
        return Communication.create(
            id=request.communication_id,
            account_id=request.account_id,
            type=request.type,
            channel=request.channel,
            recipient_email=request.recipient_email,
            recipient_name=request.recipient_name,
            content=None,
            status=CommunicationStatus.PENDING,
            idempotency_key=request.idempotency_key,
            created_at=self.created_at,
            updated_at=self.created_at,
            identity_action_token_id=request.identity_action_token_id,
            expires_at=request.expires_at,
            encrypted_content=self.envelope_provider.encrypt.return_value,
        )
