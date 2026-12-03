from typing import Literal

from shifu.shared.core.domain.structures import structure


@structure
class GuardianConsentRequestResult:
    result: Literal['sent', 'cooldown', 'limit-reached', 'delivery-unavailable']
    retry_after_seconds: int = 0
