from sqlalchemy import Engine, select

from shifu.communication.database.sqlalchemy.models import (
    CommunicationModel,
    PushSubscriptionModel,
    StreakReminderPreferenceModel,
)
from shifu.shared.database.sqlalchemy import AccountDataRows, Session


class CommunicationAccountDataExportProvider:
    """Communication's part of the holder's data copy.

    Messages are listed without their content, which is encrypted and holds
    single-use links. Push devices are listed without endpoint or keys.
    """

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def export(self, account_id: str) -> dict[str, object]:
        with Session.database_session(self._engine) as session:
            preferences = AccountDataRows.read(
                session,
                select(
                    StreakReminderPreferenceModel.enabled,
                    StreakReminderPreferenceModel.updated_at,
                ).where(StreakReminderPreferenceModel.account_id == account_id),
            )
            return {
                'streak_reminder': preferences[0] if preferences else None,
                'push_devices': AccountDataRows.read(
                    session,
                    select(
                        PushSubscriptionModel.id,
                        PushSubscriptionModel.created_at,
                        PushSubscriptionModel.updated_at,
                    )
                    .where(PushSubscriptionModel.account_id == account_id)
                    .order_by(
                        PushSubscriptionModel.created_at, PushSubscriptionModel.id
                    ),
                ),
                'messages': AccountDataRows.read(
                    session,
                    select(
                        CommunicationModel.id,
                        CommunicationModel.type,
                        CommunicationModel.channel,
                        CommunicationModel.status,
                        CommunicationModel.created_at,
                        CommunicationModel.sent_at,
                    )
                    .where(CommunicationModel.account_id == account_id)
                    .order_by(CommunicationModel.created_at, CommunicationModel.id),
                ),
            }
