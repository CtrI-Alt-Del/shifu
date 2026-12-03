from shifu.shared.core.domain.errors import ValidationError


class RegistrationAgeNotAllowedError(ValidationError):
    message: str = 'O Shifu é destinado a pessoas com 12 anos ou mais.'
