from sqlalchemy import Engine, select

from shifu.gamification.database.sqlalchemy.models import (
    EarnedAchievementModel,
    GamificationProfileModel,
    PracticeDayModel,
    XpGrantModel,
)
from shifu.shared.database.sqlalchemy import AccountDataRows, Session


class GamificationAccountDataExportProvider:
    """Gamification's part of the holder's data copy: XP, streak and achievements."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def export(self, account_id: str) -> dict[str, object]:
        with Session.database_session(self._engine) as session:
            profiles = AccountDataRows.read(
                session,
                select(
                    GamificationProfileModel.total_xp,
                    GamificationProfileModel.level,
                    GamificationProfileModel.streak_current,
                    GamificationProfileModel.streak_longest,
                    GamificationProfileModel.streak_latest_practice_date,
                    GamificationProfileModel.reminder_hour,
                    GamificationProfileModel.created_at,
                    GamificationProfileModel.updated_at,
                ).where(GamificationProfileModel.account_id == account_id),
            )
            return {
                'profile': profiles[0] if profiles else None,
                'xp_grants': AccountDataRows.read(
                    session,
                    select(
                        XpGrantModel.id,
                        XpGrantModel.amount,
                        XpGrantModel.origin,
                        XpGrantModel.occurred_at,
                        XpGrantModel.granted_at,
                    )
                    .where(XpGrantModel.account_id == account_id)
                    .order_by(XpGrantModel.granted_at, XpGrantModel.id),
                ),
                'achievements': AccountDataRows.read(
                    session,
                    select(
                        EarnedAchievementModel.achievement_id,
                        EarnedAchievementModel.achievement_name,
                        EarnedAchievementModel.xp_reward,
                        EarnedAchievementModel.achieved_at,
                    )
                    .where(EarnedAchievementModel.account_id == account_id)
                    .order_by(
                        EarnedAchievementModel.achieved_at, EarnedAchievementModel.id
                    ),
                ),
                'practice_days': AccountDataRows.read(
                    session,
                    select(
                        PracticeDayModel.practice_date,
                        PracticeDayModel.time_zone,
                        PracticeDayModel.practiced_at,
                    )
                    .where(PracticeDayModel.account_id == account_id)
                    .order_by(PracticeDayModel.practice_date),
                ),
            }
