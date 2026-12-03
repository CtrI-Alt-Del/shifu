from pathlib import Path

from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy.orm import Session as SqlalchemySession

from shifu.communication.database import CommunicationSeeder
from shifu.communication.database.sqlalchemy.repositories import (
    SqlalchemyCommunicationsRepository,
    SqlalchemyDeliveryAttemptsRepository,
)
from shifu.curriculum.database import CurriculumSeeder
from shifu.curriculum.database.sqlalchemy.repositories import (
    SqlalchemyActivitiesRepository,
    SqlalchemyCompetenciesRepository,
    SqlalchemyConceptsRepository,
    SqlalchemyCurriculumSequencesRepository,
    SqlalchemyMaterialsRepository,
    SqlalchemySkillFoundationsRepository,
    SqlalchemySkillsRepository,
)
from shifu.gamification.database import GamificationSeeder
from shifu.gamification.database.sqlalchemy.repositories import (
    SqlalchemyActivityXpBalancesRepository,
    SqlalchemyActivityXpRecognitionsRepository,
    SqlalchemyEarnedAchievementsRepository,
    SqlalchemyGamificationProfilesRepository,
    SqlalchemyPracticeDaysRepository,
    SqlalchemyRewardedMilestonesRepository,
    SqlalchemyXpGrantsRepository,
)
from shifu.identity.database import IdentitySeeder
from shifu.identity.database.sqlalchemy.repositories import (
    SqlalchemyAccountActionTokensRepository,
    SqlalchemyAccountsRepository,
)
from shifu.intelligence.database import IntelligenceSeeder
from shifu.intelligence.database.sqlalchemy.repositories import (
    SqlalchemyLearnerMemoriesRepository,
    SqlalchemyLearnerMemoryChangesRepository,
    SqlalchemyMentorMessagesRepository,
    SqlalchemyMentorSessionsRepository,
)
from shifu.learning.database import LearningSeeder
from shifu.learning.database.sqlalchemy.repositories import (
    SqlalchemyActivityAttemptsRepository,
    SqlalchemyActivityEvaluationsRepository,
    SqlalchemyCompetencyProgressesRepository,
    SqlalchemyConceptObservationsRepository,
    SqlalchemyGoalsRepository,
    SqlalchemySkillExperiencesRepository,
)
from shifu.shared.database.seed_data import DevelopmentSeed, build_development_seed
from shifu.shared.database.sqlalchemy.repositories import SqlalchemyEventsRepository
from shifu.shared.database.sqlalchemy.session import Session
from shifu.shared.database.sqlalchemy.settings import DatabaseSettings, SeedSettings


class SeedOrchestrator:
    def __init__(
        self,
        identity_seeder: IdentitySeeder,
        curriculum_seeder: CurriculumSeeder,
        learning_seeder: LearningSeeder,
        communication_seeder: CommunicationSeeder,
        events_repository: SqlalchemyEventsRepository,
        intelligence_seeder: IntelligenceSeeder,
        gamification_seeder: GamificationSeeder,
    ) -> None:
        self._identity_seeder = identity_seeder
        self._curriculum_seeder = curriculum_seeder
        self._learning_seeder = learning_seeder
        self._communication_seeder = communication_seeder
        self._events_repository = events_repository
        self._intelligence_seeder: IntelligenceSeeder = intelligence_seeder
        self._gamification_seeder: GamificationSeeder = gamification_seeder

    def clear(self, account_ids: list[str]) -> None:
        self._events_repository.remove_all()
        self._gamification_seeder.clear(account_ids)
        self._communication_seeder.clear()
        self._learning_seeder.clear()
        self._intelligence_seeder.clear()
        self._identity_seeder.clear()
        self._curriculum_seeder.clear()

    def run(self, seed: DevelopmentSeed | None = None) -> None:
        development_seed = seed or build_development_seed()

        self.clear([account.id for account in development_seed.accounts])
        self._identity_seeder.run(
            list(development_seed.accounts),
            list(development_seed.account_action_tokens),
        )
        self._curriculum_seeder.run(
            list(development_seed.skills),
            list(development_seed.skill_foundations),
            list(development_seed.competencies),
            list(development_seed.concepts),
            list(development_seed.materials),
            list(development_seed.activities),
            list(development_seed.curriculum_sequences),
        )
        self._learning_seeder.run(
            list(development_seed.goals),
            list(development_seed.skill_experiences),
            list(development_seed.competency_progresses),
            list(development_seed.activity_attempts),
            list(development_seed.activity_evaluations),
            list(development_seed.concept_observations),
        )
        self._intelligence_seeder.run(
            list(development_seed.mentor_sessions),
            list(development_seed.mentor_messages),
            list(development_seed.learner_memories),
            list(development_seed.tombstoned_mentor_session_ids),
        )
        self._communication_seeder.run(
            list(development_seed.communications),
            list(development_seed.delivery_attempts),
        )
        self._gamification_seeder.run(
            list(development_seed.gamification_profiles),
            list(development_seed.practice_days),
            list(development_seed.earned_achievements),
            list(development_seed.xp_grants),
            list(development_seed.rewarded_milestones),
            list(development_seed.activity_xp_balances),
            list(development_seed.activity_xp_recognitions),
        )


def _require_current_schema(session: SqlalchemySession) -> None:
    config = Config()
    config.set_main_option(
        'script_location',
        str(Path(__file__).resolve().parents[4] / 'migrations'),
    )
    expected_heads = set(ScriptDirectory.from_config(config).get_heads())
    current_heads = set(
        MigrationContext.configure(session.connection()).get_current_heads()
    )
    if current_heads != expected_heads:
        current = ', '.join(sorted(current_heads)) or 'none'
        expected = ', '.join(sorted(expected_heads))
        raise RuntimeError(
            f'Database schema is at {current}; seed requires {expected}. '
            'Run `uv run poe db:upgrade` from apps/server first.'
        )


def _require_seed_allowed(settings: SeedSettings) -> None:
    """Refuse to delete data outside the environments approved for reseeding.

    Local always allows it. Staging allows it only when the deploy step sets
    SHIFU_ALLOW_STAGING_SEED=true. Production never does.
    """
    if settings.server_app_mode == 'local':
        return

    if settings.server_app_mode == 'staging' and settings.allow_staging_seed:
        return

    raise RuntimeError(
        'Database seeding is only allowed in local mode, or in staging when '
        'SHIFU_ALLOW_STAGING_SEED is true.'
    )


def seed() -> None:
    settings = SeedSettings.from_environment()
    _require_seed_allowed(settings)

    with Session.database_session(
        engine=Session.create_database_engine(
            DatabaseSettings(url=settings.database_url)
        )
    ) as session:
        _require_current_schema(session)
        orchestrator = SeedOrchestrator(
            IdentitySeeder(
                SqlalchemyAccountsRepository(session),
                SqlalchemyAccountActionTokensRepository(session),
            ),
            CurriculumSeeder(
                SqlalchemySkillsRepository(session),
                SqlalchemySkillFoundationsRepository(session),
                SqlalchemyCompetenciesRepository(session),
                SqlalchemyConceptsRepository(session),
                SqlalchemyMaterialsRepository(session),
                SqlalchemyActivitiesRepository(session),
                SqlalchemyCurriculumSequencesRepository(session),
            ),
            LearningSeeder(
                SqlalchemyGoalsRepository(session),
                SqlalchemySkillExperiencesRepository(session),
                SqlalchemyCompetencyProgressesRepository(session),
                SqlalchemyActivityAttemptsRepository(session),
                SqlalchemyActivityEvaluationsRepository(session),
                SqlalchemyConceptObservationsRepository(session),
            ),
            CommunicationSeeder(
                SqlalchemyCommunicationsRepository(session),
                SqlalchemyDeliveryAttemptsRepository(session),
            ),
            SqlalchemyEventsRepository(session),
            IntelligenceSeeder(
                SqlalchemyMentorSessionsRepository(session),
                SqlalchemyMentorMessagesRepository(session),
                SqlalchemyLearnerMemoriesRepository(session),
                SqlalchemyLearnerMemoryChangesRepository(session),
            ),
            GamificationSeeder(
                SqlalchemyGamificationProfilesRepository(session),
                SqlalchemyXpGrantsRepository(session),
                SqlalchemyEarnedAchievementsRepository(session),
                SqlalchemyRewardedMilestonesRepository(session),
                SqlalchemyPracticeDaysRepository(session),
                SqlalchemyActivityXpBalancesRepository(session),
                SqlalchemyActivityXpRecognitionsRepository(session),
            ),
        )
        orchestrator.run()


if __name__ == '__main__':
    seed()
