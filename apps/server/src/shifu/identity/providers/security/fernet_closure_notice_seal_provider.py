import json
from typing import cast

from cryptography.fernet import Fernet, InvalidToken

from shifu.shared.core.domain.errors import ServiceUnavailableError


class FernetClosureNoticeSealProvider:
    """Encrypt the recipient of one closure notice with Identity's own key."""

    def __init__(self, key: str) -> None:
        try:
            self._fernet = Fernet(key.encode('ascii'))
        except (ValueError, UnicodeEncodeError) as error:
            raise ValueError('Closure notice seal key is invalid') from error

    def seal(self, display_name: str, email: str) -> str:
        plaintext = json.dumps([display_name, email], ensure_ascii=False)
        return self._fernet.encrypt(plaintext.encode('utf-8')).decode('ascii')

    def open(self, envelope: str) -> tuple[str, str]:
        try:
            value: object = json.loads(
                self._fernet.decrypt(envelope.encode('ascii')).decode('utf-8')
            )
        except (InvalidToken, UnicodeError, ValueError):
            raise ServiceUnavailableError from None
        match cast('list[object]', value):
            case [str(display_name), str(email)]:
                return display_name, email
            case _:
                raise ServiceUnavailableError
