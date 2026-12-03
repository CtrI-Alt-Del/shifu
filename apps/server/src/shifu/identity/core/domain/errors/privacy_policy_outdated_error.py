from shifu.shared.core.domain.errors import ConflictError


class PrivacyPolicyOutdatedError(ConflictError):
    message: str = (
        'A Política de privacidade foi atualizada. Revise e aceite a versão atual.'
    )
