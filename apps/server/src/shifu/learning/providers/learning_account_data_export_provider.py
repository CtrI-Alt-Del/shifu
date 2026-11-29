from sqlalchemy import Engine, or_, select

from shifu.learning.database.sqlalchemy.models import (
    ActivityAttemptModel,
    ActivityEvaluationModel,
    CompetencyProgressModel,
    GoalModel,
    PracticeDraftModel,
    PracticePhotoModel,
    SkillExperienceModel,
)
from shifu.shared.database.sqlalchemy import AccountDataRows, Session


class LearningAccountDataExportProvider:
    """Learning's part of the holder's data copy: goals, practice and progress.

    Photos are listed by metadata only; the files stay in private storage.
    """

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def export(self, account_id: str) -> dict[str, object]:
        goal_ids = select(GoalModel.id).where(GoalModel.account_id == account_id)
        experience_ids = select(SkillExperienceModel.id).where(
            SkillExperienceModel.goal_id.in_(goal_ids)
        )
        attempt_ids = select(ActivityAttemptModel.id).where(
            ActivityAttemptModel.skill_experience_id.in_(experience_ids)
        )
        draft_ids = select(PracticeDraftModel.id).where(
            PracticeDraftModel.skill_experience_id.in_(experience_ids)
        )
        with Session.database_session(self._engine) as session:
            return {
                'goals': AccountDataRows.read(
                    session,
                    select(
                        GoalModel.id,
                        GoalModel.title,
                        GoalModel.description,
                        GoalModel.created_at,
                        GoalModel.updated_at,
                    )
                    .where(GoalModel.account_id == account_id)
                    .order_by(GoalModel.created_at, GoalModel.id),
                ),
                'skills': AccountDataRows.read(
                    session,
                    select(
                        SkillExperienceModel.id,
                        SkillExperienceModel.goal_id,
                        SkillExperienceModel.skill_id,
                        SkillExperienceModel.inclusion_reason,
                        SkillExperienceModel.status,
                        SkillExperienceModel.created_at,
                        SkillExperienceModel.started_at,
                        SkillExperienceModel.completed_at,
                        SkillExperienceModel.completion_summary,
                    )
                    .where(SkillExperienceModel.id.in_(experience_ids))
                    .order_by(SkillExperienceModel.created_at, SkillExperienceModel.id),
                ),
                'competency_progress': AccountDataRows.read(
                    session,
                    select(
                        CompetencyProgressModel.skill_experience_id,
                        CompetencyProgressModel.competency_id,
                        CompetencyProgressModel.initial_progress,
                        CompetencyProgressModel.current_progress,
                        CompetencyProgressModel.status,
                        CompetencyProgressModel.mastered_at,
                        CompetencyProgressModel.updated_at,
                    )
                    .where(
                        CompetencyProgressModel.skill_experience_id.in_(experience_ids)
                    )
                    .order_by(
                        CompetencyProgressModel.created_at, CompetencyProgressModel.id
                    ),
                ),
                'activity_attempts': AccountDataRows.read(
                    session,
                    select(
                        ActivityAttemptModel.id,
                        ActivityAttemptModel.skill_experience_id,
                        ActivityAttemptModel.competency_id,
                        ActivityAttemptModel.activity_id,
                        ActivityAttemptModel.kind,
                        ActivityAttemptModel.answers,
                        ActivityAttemptModel.submitted_at,
                    )
                    .where(ActivityAttemptModel.id.in_(attempt_ids))
                    .order_by(
                        ActivityAttemptModel.submitted_at, ActivityAttemptModel.id
                    ),
                ),
                'activity_evaluations': AccountDataRows.read(
                    session,
                    select(
                        ActivityEvaluationModel.id,
                        ActivityEvaluationModel.attempt_id,
                        ActivityEvaluationModel.status,
                        ActivityEvaluationModel.score,
                        ActivityEvaluationModel.parts,
                        ActivityEvaluationModel.started_at,
                        ActivityEvaluationModel.completed_at,
                    )
                    .where(ActivityEvaluationModel.attempt_id.in_(attempt_ids))
                    .order_by(
                        ActivityEvaluationModel.started_at, ActivityEvaluationModel.id
                    ),
                ),
                'practice_drafts': AccountDataRows.read(
                    session,
                    select(
                        PracticeDraftModel.id,
                        PracticeDraftModel.skill_experience_id,
                        PracticeDraftModel.activity_id,
                        PracticeDraftModel.reflection,
                        PracticeDraftModel.status,
                    )
                    .where(PracticeDraftModel.id.in_(draft_ids))
                    .order_by(PracticeDraftModel.id),
                ),
                'practice_photos': AccountDataRows.read(
                    session,
                    select(
                        PracticePhotoModel.id,
                        PracticePhotoModel.owner_kind,
                        PracticePhotoModel.draft_id,
                        PracticePhotoModel.attempt_id,
                        PracticePhotoModel.media_type,
                        PracticePhotoModel.size_bytes,
                        PracticePhotoModel.state,
                    )
                    .where(
                        or_(
                            PracticePhotoModel.draft_id.in_(draft_ids),
                            PracticePhotoModel.attempt_id.in_(attempt_ids),
                        )
                    )
                    .order_by(PracticePhotoModel.id),
                ),
            }
