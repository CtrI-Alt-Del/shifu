from shifu.identity.core.domain.enums import GuardianLinkResultStatus
from shifu.shared.core.domain.structures import structure


@structure
class GuardianLinkResolution:
    result: GuardianLinkResultStatus
    display_name: str | None = None
    email: str | None = None
