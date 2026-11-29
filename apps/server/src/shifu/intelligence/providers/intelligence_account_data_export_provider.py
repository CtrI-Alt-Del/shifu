from sqlalchemy import Engine, select

from shifu.intelligence.database.sqlalchemy.models import (
    AiQuotaMonthModel,
    LearnerMemoryModel,
    MentorAttachmentModel,
    MentorMessageModel,
    MentorSessionModel,
)
from shifu.shared.database.sqlalchemy import AccountDataRows, Session


class IntelligenceAccountDataExportProvider:
    """Intelligence's part of the holder's data copy: Mentor talks and memories.

    Attachments are listed by metadata only; the files stay in private storage.
    Conversations the holder already deleted are left out.
    """

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def export(self, account_id: str) -> dict[str, object]:
        session_ids = select(MentorSessionModel.id).where(
            MentorSessionModel.account_id == account_id,
            MentorSessionModel.deleted_at.is_(None),
        )
        with Session.database_session(self._engine) as session:
            return {
                'mentor_conversations': AccountDataRows.read(
                    session,
                    select(
                        MentorSessionModel.id,
                        MentorSessionModel.title,
                        MentorSessionModel.created_at,
                        MentorSessionModel.last_activity_at,
                    )
                    .where(MentorSessionModel.id.in_(session_ids))
                    .order_by(MentorSessionModel.created_at, MentorSessionModel.id),
                ),
                'mentor_messages': AccountDataRows.read(
                    session,
                    select(
                        MentorMessageModel.id,
                        MentorMessageModel.session_id,
                        MentorMessageModel.role,
                        MentorMessageModel.content,
                        MentorMessageModel.created_at,
                    )
                    .where(MentorMessageModel.session_id.in_(session_ids))
                    .order_by(MentorMessageModel.created_at, MentorMessageModel.id),
                ),
                'mentor_attachments': AccountDataRows.read(
                    session,
                    select(
                        MentorAttachmentModel.id,
                        MentorAttachmentModel.session_id,
                        MentorAttachmentModel.filename,
                        MentorAttachmentModel.media_type,
                        MentorAttachmentModel.size_bytes,
                        MentorAttachmentModel.status,
                        MentorAttachmentModel.created_at,
                    )
                    .where(MentorAttachmentModel.account_id == account_id)
                    .order_by(
                        MentorAttachmentModel.created_at, MentorAttachmentModel.id
                    ),
                ),
                'learner_memories': AccountDataRows.read(
                    session,
                    select(
                        LearnerMemoryModel.id,
                        LearnerMemoryModel.category,
                        LearnerMemoryModel.content,
                        LearnerMemoryModel.created_at,
                        LearnerMemoryModel.updated_at,
                    )
                    .where(LearnerMemoryModel.account_id == account_id)
                    .order_by(LearnerMemoryModel.created_at, LearnerMemoryModel.id),
                ),
                'ai_usage_by_month': AccountDataRows.read(
                    session,
                    select(
                        AiQuotaMonthModel.month,
                        AiQuotaMonthModel.used_units,
                        AiQuotaMonthModel.limit_units,
                    )
                    .where(AiQuotaMonthModel.account_id == account_id)
                    .order_by(AiQuotaMonthModel.month),
                ),
            }
