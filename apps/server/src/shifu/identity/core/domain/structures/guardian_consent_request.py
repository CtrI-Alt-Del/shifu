from shifu.shared.core.domain.structures import structure


@structure
class GuardianConsentRequest:
    pending_handle: str
    guardian_email: str
