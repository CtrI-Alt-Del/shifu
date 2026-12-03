from typing import Literal

from shifu.shared.core.domain.structures import structure


@structure
class GuardianConsentStatusResult:
    state: Literal['not-requested', 'sent', 'cooldown']
    guardian_email: str | None
    retry_after_seconds: int
    sends_remaining: int
