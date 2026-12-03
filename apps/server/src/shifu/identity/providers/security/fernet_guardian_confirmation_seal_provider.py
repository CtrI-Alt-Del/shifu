import json
from typing import cast

from cryptography.fernet import Fernet, InvalidToken

from shifu.shared.core.domain.errors import ServiceUnavailableError


class FernetGuardianConfirmationSealProvider:
    """Encrypt one pending guardian confirmation with Identity's seal key."""

    def __init__(self, key: str) -> None:
        try:
            self._fernet = Fernet(key.encode('ascii'))
        except (ValueError, UnicodeEncodeError) as error:
            raise ValueError('Closure notice seal key is invalid') from error

    def seal(
        self, communication_id: str, revocation_token: str, display_name: str
    ) -> str:
        plaintext = json.dumps(
            [communication_id, revocation_token, display_name], ensure_ascii=False
        )
        return self._fernet.encrypt(plaintext.encode('utf-8')).decode('ascii')

    def open(self, envelope: str) -> tuple[str, str, str]:
        try:
            value: object = json.loads(
                self._fernet.decrypt(envelope.encode('ascii')).decode('utf-8')
            )
        except (InvalidToken, UnicodeError, ValueError):
            raise ServiceUnavailableError from None
        match cast('list[object]', value):
            case [str(communication_id), str(revocation_token), str(display_name)]:
                return communication_id, revocation_token, display_name
            case _:
                raise ServiceUnavailableError
