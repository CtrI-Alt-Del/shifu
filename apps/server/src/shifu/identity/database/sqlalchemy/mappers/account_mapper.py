from shifu.identity.core.domain.entities import Account
from shifu.identity.core.domain.enums import (
    AccountAgeRange,
    AccountAppearance,
    AccountDeletionReason,
    AccountStatus,
)
from shifu.identity.database.sqlalchemy.models import AccountModel


class AccountMapper:
    @staticmethod
    def to_domain(model: AccountModel) -> Account:
        return Account(
            id=model.id,
            display_name=model.display_name,
            email=model.email,
            password_hash=model.password_hash,
            status=AccountStatus(model.status),
            access_version=model.access_version,
            time_zone=model.time_zone,
            appearance=AccountAppearance(model.appearance),
            retained_session_id=model.retained_session_id,
            retained_session_access_version=model.retained_session_access_version,
            created_at=model.created_at,
            updated_at=model.updated_at,
            confirmed_at=model.confirmed_at,
            deleted_at=model.deleted_at,
            deletion_reason=(
                AccountDeletionReason(model.deletion_reason)
                if model.deletion_reason is not None
                else None
            ),
            age_range=(
                AccountAgeRange(model.age_range)
                if model.age_range is not None
                else None
            ),
            privacy_policy_accepted_at=model.privacy_policy_accepted_at,
            privacy_policy_version=model.privacy_policy_version,
        )

    @staticmethod
    def to_model(account: Account) -> AccountModel:
        return AccountModel(
            id=account.id,
            display_name=account.display_name,
            email=account.email,
            password_hash=account.password_hash,
            status=account.status.value,
            access_version=account.access_version,
            time_zone=account.time_zone,
            appearance=account.appearance.value,
            retained_session_id=account.retained_session_id,
            retained_session_access_version=account.retained_session_access_version,
            created_at=account.created_at,
            updated_at=account.updated_at,
            confirmed_at=account.confirmed_at,
            deleted_at=account.deleted_at,
            deletion_reason=(
                account.deletion_reason.value
                if account.deletion_reason is not None
                else None
            ),
            age_range=(
                account.age_range.value if account.age_range is not None else None
            ),
            privacy_policy_accepted_at=account.privacy_policy_accepted_at,
            privacy_policy_version=account.privacy_policy_version,
        )
