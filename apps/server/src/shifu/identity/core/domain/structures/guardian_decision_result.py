from shifu.identity.core.domain.enums import GuardianLinkResultStatus
from shifu.shared.core.domain.structures import structure


@structure
class GuardianDecisionResult:
    result: GuardianLinkResultStatus
