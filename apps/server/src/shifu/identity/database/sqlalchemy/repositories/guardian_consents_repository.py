from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from shifu.identity.core.domain.entities import GuardianConsent
from shifu.identity.database.sqlalchemy.mappers import GuardianConsentMapper
from shifu.identity.database.sqlalchemy.models import GuardianConsentModel


class SqlalchemyGuardianConsentsRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def find_by_account_id(self, account_id: str) -> GuardianConsent | None:
        model = self._session.scalar(
            select(GuardianConsentModel).where(
                GuardianConsentModel.account_id == account_id
            )
        )
        return GuardianConsentMapper.to_domain(model) if model is not None else None

    def find_by_revocation_token_hash(self, token_hash: str) -> GuardianConsent | None:
        model = self._session.scalar(
            select(GuardianConsentModel).where(
                GuardianConsentModel.revocation_token_hash == token_hash
            )
        )
        return GuardianConsentMapper.to_domain(model) if model is not None else None

    def add(self, consent: GuardianConsent) -> None:
        self._session.add(GuardianConsentMapper.to_model(consent))
        self._session.flush()

    def update(self, consent: GuardianConsent) -> None:
        self._session.merge(GuardianConsentMapper.to_model(consent))

    def remove_by_account_id(self, account_id: str) -> None:
        self._session.execute(
            delete(GuardianConsentModel).where(
                GuardianConsentModel.account_id == account_id
            )
        )

    def find_many_with_pending_confirmation(
        self, after_account_id: str | None, limit: int
    ) -> list[GuardianConsent]:
        statement = select(GuardianConsentModel).where(
            GuardianConsentModel.revocation_link_envelope.is_not(None)
        )
        if after_account_id is not None:
            statement = statement.where(
                GuardianConsentModel.account_id > after_account_id
            )
        models = self._session.scalars(
            statement.order_by(GuardianConsentModel.account_id).limit(limit)
        ).all()
        return [GuardianConsentMapper.to_domain(model) for model in models]

    def clear_revocation_link_envelope(self, account_id: str) -> None:
        self._session.execute(
            update(GuardianConsentModel)
            .where(GuardianConsentModel.account_id == account_id)
            .values(revocation_link_envelope=None)
        )
