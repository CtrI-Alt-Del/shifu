from shifu.shared.core.domain.errors import ConflictError


class GuardianConsentNotAllowedError(ConflictError):
    message: str = 'A conta não está aguardando a autorização de um responsável.'
