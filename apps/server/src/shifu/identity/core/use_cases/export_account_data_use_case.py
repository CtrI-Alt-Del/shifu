from collections.abc import Mapping

from shifu.identity.core.interfaces import (
    AccountDataWorkbookProvider,
    IdentityDatabase,
)
from shifu.identity.core.use_cases.get_account_profile_use_case import (
    GetAccountProfileUseCase,
)
from shifu.shared.core.domain.structures import AuthenticatedUser
from shifu.shared.core.interfaces import AccountDataExportProvider, ClockProvider

EXPORT_FORMAT_VERSION = 1


class ExportAccountDataUseCase:
    """Build the holder's copy of their personal data (LGPD art. 18, II and V).

    Identity checks the access and adds the account; each module reads only its
    own records through its export provider.
    """

    def __init__(
        self,
        identity_database: IdentityDatabase,
        providers: Mapping[str, AccountDataExportProvider],
        workbook: AccountDataWorkbookProvider,
        clock: ClockProvider,
    ) -> None:
        self._identity_database = identity_database
        self._get_profile = GetAccountProfileUseCase(identity_database)
        self._providers = providers
        self._workbook = workbook
        self._clock = clock

    def execute(self, user: AuthenticatedUser) -> bytes:
        profile = self._get_profile.execute(user)
        document: dict[str, object] = {
            'format_version': EXPORT_FORMAT_VERSION,
            'generated_at': self._clock.now().isoformat(),
            'account': {
                'account_id': profile.account_id,
                'display_name': profile.display_name,
                'email': profile.email,
                'time_zone': profile.time_zone,
                'appearance': profile.appearance.value,
                'status': profile.status.value,
                'created_at': profile.created_at.isoformat(),
                'confirmed_at': (
                    profile.confirmed_at.isoformat() if profile.confirmed_at else None
                ),
                **self._age_and_consent(profile.account_id),
            },
        }
        for section, provider in self._providers.items():
            document[section] = provider.export(profile.account_id)
        return self._workbook.render(document)

    def _age_and_consent(self, account_id: str) -> dict[str, str | None]:
        """RP-13 and RP-14 records; the guardian e-mail is never part of them."""
        with self._identity_database.transaction() as repositories:
            account = repositories.accounts.find_by_id(account_id)
            consent = repositories.guardian_consents.find_by_account_id(account_id)
        age_range = account.age_range if account else None
        accepted_at = account.privacy_policy_accepted_at if account else None
        authorized_at = consent.authorized_at if consent else None
        return {
            'age_range': age_range.value if age_range else None,
            'privacy_policy_accepted_at': (
                accepted_at.isoformat() if accepted_at else None
            ),
            'privacy_policy_version': (
                account.privacy_policy_version if account else None
            ),
            'guardian_authorized_at': (
                authorized_at.isoformat() if authorized_at else None
            ),
            'guardian_consent_policy_version': (
                consent.policy_version if consent else None
            ),
        }
