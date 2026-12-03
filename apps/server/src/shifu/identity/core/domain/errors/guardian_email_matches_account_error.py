from shifu.shared.core.domain.errors import ValidationError


class GuardianEmailMatchesAccountError(ValidationError):
    message: str = 'Informe um e-mail do responsável diferente do e-mail da conta.'
