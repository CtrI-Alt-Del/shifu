from shifu.shared.core.domain.structures import structure


@structure
class GuardianDecision:
    """The guardian's explicit choice, carried with the single link they hold."""

    token: str
    confirmed: bool
