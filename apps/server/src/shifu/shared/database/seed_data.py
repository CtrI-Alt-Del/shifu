from dataclasses import replace
from datetime import UTC, date, datetime, time, timedelta
from hashlib import sha256
from itertools import pairwise, zip_longest
from decimal import Decimal
from zoneinfo import ZoneInfo

from shifu.intelligence.core.domain.entities import (
    LearnerMemory,
    MentorMessage,
    MentorSession,
)
from shifu.intelligence.core.domain.enums import (
    LearnerMemoryCategory,
    MentorMessageRole,
)
from shifu.intelligence.core.domain.structures import (
    LearnerMemoryConcept,
    LearnerMemoryDetails,
    LearnerMemoryOriginView,
)

from shifu.communication.core.domain.entities import Communication, DeliveryAttempt
from shifu.communication.core.domain.enums import (
    CommunicationChannel,
    CommunicationStatus,
    CommunicationType,
    DeliveryAttemptStatus,
)
from shifu.communication.core.domain.structures import MessageContent
from shifu.curriculum.core.domain.entities import (
    Activity,
    Competency,
    Concept,
    Material,
    Skill,
)
from shifu.fakers.curriculum.structures import PracticalPreparationQuestionFaker
from shifu.fakers.curriculum.entities import (
    ActivityFaker,
    CompetencyFaker,
    MaterialFaker,
    SkillFaker,
)
from shifu.curriculum.core.domain.structures import (
    ActivitySequenceItem,
    ActivityQuestion,
    CodeConceptCriterion,
    CodeInconclusiveObservation,
    CodeLevelObservation,
    ChoiceConceptCriterion,
    ChoiceOption,
    CodeInconclusiveComment,
    CodeRubricComment,
    CodeRubricCriterion,
    CodeRubricEvaluationPart,
    CorrectnessEvaluationPart,
    CurriculumSequence,
    EvaluationRule,
    JavascriptInitialFile,
    JavascriptPermittedCommand,
    JavascriptStdinQuestion,
    MaterialSequenceItem,
    PairMatchingConceptCriterion,
    PairMatchingItem,
    PairMatchingPair,
    PairMatchingQuestion,
    SkillFoundation,
    MultipleSelectionQuestion,
    SingleChoiceQuestion,
    TranslationInconclusiveComment,
    TranslationQuestion,
    TranslationRubricComment,
    TranslationRubricCriterion,
    TranslationRubricEvaluationPart,
)
from shifu.curriculum.core.domain.enums import (
    ActivityDifficulty,
    ActivityType,
    MaterialType,
)
from shifu.curriculum.database.logic_programming_seed import (
    LogicProgrammingSeed,
    LOGIC_SKILL_ID,
    build_logic_programming_seed,
)
from shifu.curriculum.database.cooking_question_formats_seed import (
    COOKING_COMPETENCY_ID,
    COOKING_SKILL_ID,
    build_cooking_question_formats_seed,
)
from shifu.curriculum.database.english_question_formats_seed import (
    ENGLISH_COMPETENCY_ID,
    ENGLISH_SKILL_ID,
    build_english_question_formats_seed,
)
from shifu.curriculum.database.roadmap_skills_seed import build_roadmap_skills_seed
from shifu.gamification.core.domain.achievement_catalog import ACHIEVEMENT_CATALOG
from shifu.gamification.core.domain.entities import (
    Achievement,
    ActivityXpBalance,
    ActivityXpRecognition,
    EarnedAchievement,
    GamificationProfile,
    PracticeDay,
    RewardedMilestone,
    XpGrant,
)
from shifu.gamification.core.domain.enums import (
    AchievementCriterionKind,
    MilestoneKind,
    XpSource,
)
from shifu.gamification.core.domain.structures import PracticeStreak, XpOrigin
from shifu.identity.core.domain.entities import Account, AccountActionToken
from shifu.fakers.identity.entities import AccountFaker
from shifu.identity.providers.auth.password_hashing.argon2id_hash_provider import (
    Argon2idHashProvider,
)
from shifu.learning.core.domain.entities import (
    ActivityAttempt,
    ActivityEvaluation,
    CompetencyProgress,
    Goal,
    SkillExperience,
)
from shifu.learning.core.domain.structures import (
    ActivityAnswer,
    ChoiceEvaluationResult,
    CompetencyCompletionSummary,
    ConceptCompletionSummary,
    ConceptObservation,
    MultipleSelectionAnswer,
    SingleChoiceAnswer,
    SkillCompletionSummary,
)
from shifu.fakers.learning.entities import (
    ActivityAttemptFaker,
    ActivityEvaluationFaker,
    CompetencyProgressFaker,
    GoalFaker,
    SkillExperienceFaker,
)
from shifu.learning.core.domain.enums import (
    ActivityAttemptKind,
    ActivityDifficulty as LearningActivityDifficulty,
    ActivityEvaluationStatus,
    CompetencyProgressStatus,
    SkillExperienceStatus,
)
from shifu.shared.core.domain.structures import structure
from shifu.shared.core.domain.structures import (
    CurriculumChoiceActivitySnapshot,
    CurriculumChoiceConceptCriterionSnapshot,
    CurriculumChoiceOptionSnapshot,
    CurriculumChoicePartSnapshot,
    CurriculumChoiceQuestionSnapshot,
)


SEED_ACCOUNT_ID = '01SHF000000000000000000001'
SEED_SKILL_LOGIC_ID = LOGIC_SKILL_ID
SEED_SKILL_PYTHON_ID = '01SHF000000000000000000003'
SEED_COMPETENCY_VARIABLES_ID = '01SHF000000000000000000004'
SEED_COMPETENCY_CONDITIONS_ID = '01SHF000000000000000000005'
SEED_COMPETENCY_FUNCTIONS_ID = '01SHF000000000000000000006'
SEED_COMPETENCY_REPETITION_ID = '01SHF000000000000000000020'
SEED_MATERIAL_LOGIC_ID = '01SHF000000000000000000007'
SEED_MATERIAL_PYTHON_ID = '01SHF000000000000000000008'
SEED_MATERIAL_REPETITION_INTRO_ID = '01SHF000000000000000000021'
SEED_MATERIAL_REPETITION_FOR_ID = '01SHF000000000000000000022'
SEED_ACTIVITY_VARIABLES_ID = '01SHF000000000000000000009'
SEED_ACTIVITY_CONDITIONS_ID = '01SHF000000000000000000010'
SEED_ACTIVITY_FUNCTIONS_ID = '01SHF000000000000000000011'
SEED_ACTIVITY_REPETITION_EASY_ID = '01SHF000000000000000000023'
SEED_ACTIVITY_REPETITION_MEDIUM_ID = '01SHF000000000000000000024'
SEED_ACTIVITY_REPETITION_HARD_ID = '01SHF000000000000000000025'
SEED_ACTIVITY_JAVASCRIPT_STDIN_ID = '01SHF000000000000000000991'
SEED_ACTIVITY_TRANSLATION_ID = '01SHF000000000000000000992'
SEED_ACTIVITY_PAIR_MATCHING_ID = '01SHF000000000000000000993'
SEED_ACTIVITY_PRACTICAL_PREPARATION_ID = '01SHF000000000000000000994'
SEED_GOAL_ID = '01SHF000000000000000000012'
SEED_LOGIC_EXPERIENCE_ID = '01SHF000000000000000000013'
SEED_PYTHON_EXPERIENCE_ID = '01SHF000000000000000000014'
SEED_PROGRESS_ID = '01SHF000000000000000000015'
SEED_ATTEMPT_ID = '01SHF000000000000000000016'
SEED_EVALUATION_ID = '01SHF000000000000000000017'
SEED_COMMUNICATION_ID = '01SHF000000000000000000018'
SEED_DELIVERY_ATTEMPT_ID = '01SHF000000000000000000019'
SEED_REPETITION_PROGRESS_ID = '01SHF000000000000000000026'
SEED_REPETITION_ATTEMPT_ID = '01SHF000000000000000000027'
SEED_REPETITION_EVALUATION_ID = '01SHF000000000000000000028'
SEED_CONDITIONS_PROGRESS_ID = '01SHF000000000000000000029'
SEED_CONDITIONS_ATTEMPT_ID = '01SHF000000000000000000030'
SEED_CONDITIONS_EVALUATION_ID = '01SHF000000000000000000031'
SEED_ADAPTIVE_SKILL_ID = '01SHF000000000000000000032'
SEED_ADAPTIVE_COMPETENCY_ID = '01SHF000000000000000000033'
SEED_ADAPTIVE_CONCEPT_ID = '01SHF000000000000000000034'
SEED_ADAPTIVE_MATERIAL_ID = '01SHF000000000000000000035'
SEED_ADAPTIVE_ACTIVITY_IDS = tuple(
    f'01SHF000000000000000000{number:03d}' for number in range(36, 45)
)
SEED_ADAPTIVE_LAB_SKILL_ID = '01SHF000000000000000000045'
SEED_ADAPTIVE_LAB_CONDITIONS_COMPETENCY_ID = '01SHF000000000000000000046'
SEED_ADAPTIVE_LAB_PRIORITY_COMPETENCY_ID = '01SHF000000000000000000047'
SEED_ADAPTIVE_LAB_CONDITIONS_CONCEPT_ID = '01SHF000000000000000000048'
SEED_ADAPTIVE_LAB_PRIORITY_CONCEPT_ID = '01SHF000000000000000000049'
SEED_ADAPTIVE_LAB_CONDITIONS_MATERIAL_ID = '01SHF000000000000000000050'
SEED_ADAPTIVE_LAB_PRIORITY_MATERIAL_ID = '01SHF000000000000000000051'
SEED_ADAPTIVE_LAB_CONDITIONS_ACTIVITY_IDS = tuple(
    f'01SHF000000000000000000{number:03d}' for number in range(52, 61)
)
SEED_ADAPTIVE_LAB_PRIORITY_ACTIVITY_IDS = tuple(
    f'01SHF000000000000000000{number:03d}' for number in range(61, 70)
)
SEED_ADAPTIVE_LAB_GOAL_ID = '01SHF000000000000000000070'
SEED_ADAPTIVE_LAB_EXPERIENCE_ID = '01SHF000000000000000000071'
SEED_ENGLISH_GOAL_ID = '01SHFEN0000000000000000201'
SEED_ENGLISH_EXPERIENCE_ID = '01SHFEN0000000000000000202'
SEED_ENGLISH_PROGRESS_ID = '01SHFEN0000000000000000203'
SEED_COOKING_GOAL_ID = '01SHFCK0000000000000000201'
SEED_COOKING_EXPERIENCE_ID = '01SHFCK0000000000000000202'
SEED_COOKING_PROGRESS_ID = '01SHFCK0000000000000000203'
SEED_COMPLETED_GOAL_ID = '01SHFDN0000000000000000001'
SEED_COMPLETED_EVOLUTION_EXPERIENCE_ID = '01SHFDN0000000000000000002'
SEED_COMPLETED_DIAGNOSTIC_EXPERIENCE_ID = '01SHFDN0000000000000000003'
SEED_COMPLETED_PARTIAL_EXPERIENCE_ID = '01SHFDN0000000000000000004'
SEED_ADAPTIVE_LAB_CONDITIONS_PROGRESS_ID = '01SHF000000000000000000072'
SEED_ADAPTIVE_LAB_PRIORITY_PROGRESS_ID = '01SHF000000000000000000073'
SEED_ADAPTIVE_LAB_BOOLEAN_CONCEPT_ID = '01SHF000000000000000000074'
SEED_ADAPTIVE_LAB_BOOLEAN_MATERIAL_ID = '01SHF000000000000000000075'
SEED_ADAPTIVE_LAB_BOOLEAN_ACTIVITY_IDS = tuple(
    f'01SHF000000000000000000{number:03d}' for number in range(76, 85)
)
SEED_GRAPH_GOAL_ID = '01SHF000000000000000000200'
SEED_GRAPH_DATA_STRUCTURES_SKILL_ID = '01SHF000000000000000000201'
SEED_GRAPH_SEARCH_SKILL_ID = '01SHF000000000000000000202'
SEED_GRAPH_DATA_MODELING_SKILL_ID = '01SHF000000000000000000203'
SEED_GRAPH_APIS_SKILL_ID = '01SHF000000000000000000204'
SEED_GRAPH_TESTING_SKILL_ID = '01SHF000000000000000000205'
SEED_GRAPH_PROJECT_SKILL_ID = '01SHF000000000000000000206'
SEED_GRAPH_JAVASCRIPT_SKILL_ID = '01SHF000000000000000000207'
SEED_GRAPH_HTML_CSS_SKILL_ID = '01SHF000000000000000000208'
SEED_GRAPH_REACT_SKILL_ID = '01SHF000000000000000000209'
SEED_GRAPH_SKILL_IDS = (
    SEED_GRAPH_JAVASCRIPT_SKILL_ID,
    SEED_GRAPH_HTML_CSS_SKILL_ID,
    SEED_GRAPH_REACT_SKILL_ID,
    SEED_GRAPH_APIS_SKILL_ID,
)
SEED_GRAPH_EXPERIENCE_IDS = (
    *(f'01SHF000000000000000000{number:03d}' for number in range(240, 243)),
    '01SHF000000000000000000233',
)
SEED_INITIAL_DIAGNOSTIC_GOAL_ID = '01SHF000000000000000000220'
SEED_INITIAL_DIAGNOSTIC_EXPERIENCE_ID = '01SHF000000000000000000221'
SEED_INITIAL_DIAGNOSTIC_CONDITIONS_PROGRESS_ID = '01SHF000000000000000000222'
SEED_INITIAL_DIAGNOSTIC_PRIORITY_PROGRESS_ID = '01SHF000000000000000000223'

SEED_CREATED_AT = datetime(2026, 1, 1, tzinfo=UTC)
SEED_ACCOUNT_TIME_ZONE = 'America/Sao_Paulo'
SEED_ACCOUNT_PASSWORD: str = 'ShifuSeed123!'


@structure
class DevelopmentSeed:
    mentor_sessions: tuple[MentorSession, ...]
    mentor_messages: tuple[MentorMessage, ...]
    learner_memories: tuple[LearnerMemoryDetails, ...]
    tombstoned_mentor_session_ids: tuple[str, ...]
    accounts: tuple[Account, ...]
    account_action_tokens: tuple[AccountActionToken, ...]
    skills: tuple[Skill, ...]
    skill_foundations: tuple[SkillFoundation, ...]
    competencies: tuple[Competency, ...]
    concepts: tuple[Concept, ...]
    materials: tuple[Material, ...]
    activities: tuple[Activity, ...]
    curriculum_sequences: tuple[CurriculumSequence, ...]
    goals: tuple[Goal, ...]
    skill_experiences: tuple[SkillExperience, ...]
    competency_progresses: tuple[CompetencyProgress, ...]
    activity_attempts: tuple[ActivityAttempt, ...]
    activity_evaluations: tuple[ActivityEvaluation, ...]
    concept_observations: tuple[ConceptObservation, ...]
    communications: tuple[Communication, ...]
    delivery_attempts: tuple[DeliveryAttempt, ...]
    gamification_profiles: tuple[GamificationProfile, ...] = ()
    practice_days: tuple[PracticeDay, ...] = ()
    earned_achievements: tuple[EarnedAchievement, ...] = ()
    xp_grants: tuple[XpGrant, ...] = ()
    rewarded_milestones: tuple[RewardedMilestone, ...] = ()
    activity_xp_balances: tuple[ActivityXpBalance, ...] = ()
    activity_xp_recognitions: tuple[ActivityXpRecognition, ...] = ()


@structure
class _MultipleSelectionSeedQuestion:
    prompt: str
    options: tuple[tuple[str, str, bool], ...]


def _translation_seed_part(question_key: str) -> TranslationRubricEvaluationPart:
    criteria = (
        ('semantic_preservation', 'Preservação semântica', 70),
        ('grammatical_adequacy', 'Adequação gramatical', 30),
    )
    return TranslationRubricEvaluationPart(
        question_key=question_key,
        weight_percentage=40,
        criteria=tuple(
            TranslationRubricCriterion(
                key=key,
                name=name,
                description=f'Avalia {name.lower()} da tradução.',
                weight_percentage=weight,
                required=True,
                fixed_comments=tuple(
                    TranslationRubricComment(
                        id=f'seed-{question_key}-{key}-{level}',
                        level=level,
                        text=(
                            f'{name}: a tradução ainda precisa de ajustes.'
                            if level < 100
                            else f'{name}: a tradução está adequada.'
                        ),
                    )
                    for level in (0, 25, 50, 75, 100)
                ),
                inconclusive_comment=TranslationInconclusiveComment(
                    id=f'seed-{question_key}-{key}-inconclusive',
                    text='Não foi possível avaliar a resposta; tente novamente.',
                ),
            )
            for key, name, weight in criteria
        ),
    )


def _translation_seed_concept_criteria() -> tuple[CodeConceptCriterion, ...]:
    return (
        CodeConceptCriterion(
            concept_id=SEED_ADAPTIVE_CONCEPT_ID,
            description='Preserva o sentido da frase ao traduzi-la.',
            level_observations=tuple(
                CodeLevelObservation(
                    id=f'seed-translation-concept-{level}',
                    level=level,
                    evidence=f'A tradução preserva o sentido no nível {level}.',
                    interpretation_limit='A tradução não mede domínio de vocabulário avançado.',
                )
                for level in (0, 25, 50, 75, 100)
            ),
            inconclusive_observation=CodeInconclusiveObservation(
                id='seed-translation-concept-inconclusive',
                text='Não há evidência suficiente para concluir.',
            ),
        ),
    )


def _translation_seed_activity() -> Activity:
    return Activity.create(
        id=SEED_ACTIVITY_TRANSLATION_ID,
        competency_id=SEED_ADAPTIVE_COMPETENCY_ID,
        activity_type=ActivityType.LEARNING,
        difficulty=ActivityDifficulty.EASY,
        title='Tradução de português para inglês',
        objective='Traduzir frases curtas do português para o inglês.',
        questions=(
            SingleChoiceQuestion(
                key='q1',
                prompt='Qual é a tradução de "obrigado" para o inglês?',
                options=(
                    ChoiceOption(key='a', text='Thank you', is_correct=True),
                    ChoiceOption(key='b', text='Please', is_correct=False),
                ),
                correct_explanation='"Obrigado" é "thank you" em inglês.',
                incorrect_explanation='Pense na expressão usada para agradecer.',
                concept_criteria=(
                    ChoiceConceptCriterion(
                        concept_id=SEED_ADAPTIVE_CONCEPT_ID,
                        criterion='Reconhece a tradução de uma expressão simples.',
                        examples='Thank you',
                        limits='A escolha não mede produção escrita.',
                        correct_score=100,
                        incorrect_score=0,
                    ),
                ),
            ),
            TranslationQuestion(
                key='q2',
                prompt='Traduza a frase a seguir para o inglês.',
                source_language='pt-BR',
                target_language='en-US',
                source_text='Bom dia, como você está?',
                reference_translations=(
                    'Good morning, how are you?',
                    'Good morning, how is it going?',
                ),
                concept_criteria=_translation_seed_concept_criteria(),
            ),
            TranslationQuestion(
                key='q3',
                prompt='Traduza a frase a seguir para o inglês.',
                source_language='pt-BR',
                target_language='en-US',
                source_text='Eu gosto de estudar programação à noite.',
                reference_translations=(
                    'I like to study programming at night.',
                    'I like studying programming at night.',
                ),
                concept_criteria=_translation_seed_concept_criteria(),
            ),
        ),
        evaluation_rule=EvaluationRule(
            parts=(
                CorrectnessEvaluationPart(question_key='q1', weight_percentage=20),
                _translation_seed_part('q2'),
                _translation_seed_part('q3'),
            )
        ),
    )


def _opaque_pair_key(question_key: str, role: str, text: str) -> str:
    """Item keys are derived from the text, so they never reveal the pairing."""
    digest = sha256(f'{question_key}:{role}:{text}'.encode()).hexdigest()
    return f'{role}-{digest[:8]}'


def _pair_matching_seed_question(
    key: str,
    prompt: str,
    pairs: tuple[tuple[str, str], ...],
    display_order: tuple[int, ...],
    explanations: tuple[str, str, str],
) -> PairMatchingQuestion:
    words = tuple(
        PairMatchingItem(key=_opaque_pair_key(key, 'w', word), text=word)
        for word, _ in pairs
    )
    translations = tuple(
        PairMatchingItem(key=_opaque_pair_key(key, 't', translation), text=translation)
        for _, translation in pairs
    )
    return PairMatchingQuestion(
        key=key,
        prompt=prompt,
        source_language='en-US',
        target_language='pt-BR',
        words=words,
        translations=tuple(translations[index] for index in display_order),
        correct_pairs=tuple(
            PairMatchingPair(word_key=word.key, translation_key=translation.key)
            for word, translation in zip(words, translations, strict=True)
        ),
        full_explanation=explanations[0],
        partial_explanation=explanations[1],
        incorrect_explanation=explanations[2],
        concept_criteria=(
            PairMatchingConceptCriterion(
                concept_id=SEED_ADAPTIVE_CONCEPT_ID,
                criterion='Associa vocabulário básico à tradução correta.',
                examples='dog e cachorro',
                limits='A associação não mede produção escrita.',
                full_score=100,
                partial_score=50,
                incorrect_score=0,
            ),
        ),
    )


def _pair_matching_seed_activity() -> Activity:
    return Activity.create(
        id=SEED_ACTIVITY_PAIR_MATCHING_ID,
        competency_id=SEED_ADAPTIVE_COMPETENCY_ID,
        activity_type=ActivityType.LEARNING,
        difficulty=ActivityDifficulty.EASY,
        title='Associação de palavras e traduções',
        objective='Associar palavras em inglês às traduções em português.',
        questions=(
            SingleChoiceQuestion(
                key='q1',
                prompt='Qual é a tradução de "thank you" para o português?',
                options=(
                    ChoiceOption(key='a', text='Obrigado', is_correct=True),
                    ChoiceOption(key='b', text='Por favor', is_correct=False),
                ),
                correct_explanation='"Thank you" é "obrigado" em português.',
                incorrect_explanation='Pense na expressão usada para agradecer.',
            ),
            _pair_matching_seed_question(
                'q2',
                'Associe cada palavra em inglês à sua tradução.',
                (
                    ('dog', 'cachorro'),
                    ('house', 'casa'),
                    ('water', 'água'),
                    ('book', 'livro'),
                ),
                (2, 0, 3, 1),
                (
                    'Você associou corretamente todas as palavras.',
                    'Você associou algumas palavras corretamente. Revise o vocabulário.',
                    'Nenhuma associação está correta. Revise o vocabulário.',
                ),
            ),
            _pair_matching_seed_question(
                'q3',
                'Associe cada palavra em inglês à sua tradução.',
                (('sun', 'sol'), ('moon', 'lua'), ('star', 'estrela')),
                (1, 2, 0),
                (
                    'Você associou corretamente todas as palavras.',
                    'Você associou algumas palavras corretamente. Revise o vocabulário.',
                    'Nenhuma associação está correta. Revise o vocabulário.',
                ),
            ),
        ),
        evaluation_rule=EvaluationRule(
            parts=(
                CorrectnessEvaluationPart(question_key='q1', weight_percentage=20),
                CorrectnessEvaluationPart(question_key='q2', weight_percentage=40),
                CorrectnessEvaluationPart(question_key='q3', weight_percentage=40),
            )
        ),
    )


def _practical_preparation_seed_activity() -> Activity:
    """Isolated demonstration data (sauteed vegetables); not a published Skill."""
    question = PracticalPreparationQuestionFaker.fake(
        concept_criteria=(
            PracticalPreparationQuestionFaker.concept_criterion(
                SEED_ADAPTIVE_CONCEPT_ID
            ),
        ),
    )
    return Activity.create(
        id=SEED_ACTIVITY_PRACTICAL_PREPARATION_ID,
        competency_id=SEED_ADAPTIVE_COMPETENCY_ID,
        activity_type=ActivityType.LEARNING,
        difficulty=ActivityDifficulty.EASY,
        title='Preparação prática: legumes salteados',
        objective='Preparar legumes salteados e registrar o resultado em fotos.',
        questions=(question,),
        evaluation_rule=EvaluationRule(
            parts=(
                CorrectnessEvaluationPart(
                    question_key=question.key, weight_percentage=100
                ),
            )
        ),
    )


def _adaptive_choice_activity(
    *,
    activity_id: str,
    competency_id: str,
    concept_id: str,
    activity_type: ActivityType,
    difficulty: ActivityDifficulty,
    title: str,
    objective: str,
    items: tuple[tuple[str, str, str, str] | _MultipleSelectionSeedQuestion, ...],
    required_concept_ids: tuple[str, ...] = (),
) -> Activity:
    questions: list[ActivityQuestion] = []
    for index, item in enumerate(items, start=1):
        if isinstance(item, _MultipleSelectionSeedQuestion):
            options = tuple(
                ChoiceOption(key=key, text=label, is_correct=is_correct)
                for key, label, is_correct in item.options
            )
            questions.append(
                MultipleSelectionQuestion(
                    key=f'q{index}',
                    prompt=item.prompt,
                    options=options,
                    correct_explanation='Todas e somente as afirmações verdadeiras foram selecionadas.',
                    incorrect_explanation='Reavalie cada afirmação; a seleção deve ser completa e exata.',
                    concept_criteria=(
                        ChoiceConceptCriterion(
                            concept_id=concept_id,
                            criterion='Identifica todas as condições verdadeiras sem incluir as falsas.',
                            examples=', '.join(
                                option.text for option in options if option.is_correct
                            ),
                            limits='A seleção não mede implementação de código.',
                            correct_score=100,
                            incorrect_score=0,
                        ),
                    ),
                )
            )
            continue

        prompt, option_a, option_b, correct_key = item
        questions.append(
            SingleChoiceQuestion(
                key=f'q{index}',
                prompt=prompt,
                options=(
                    ChoiceOption(key='a', text=option_a, is_correct=correct_key == 'a'),
                    ChoiceOption(key='b', text=option_b, is_correct=correct_key == 'b'),
                ),
                correct_explanation='A alternativa segue a condição definida no enunciado.',
                incorrect_explanation='Revise a condição e o ramo executado.',
                concept_criteria=(
                    ChoiceConceptCriterion(
                        concept_id=concept_id,
                        criterion='Identifica o ramo executado a partir da condição explícita.',
                        examples=option_a if correct_key == 'a' else option_b,
                        limits='Esta resposta não mede implementação de código.',
                        correct_score=100,
                        incorrect_score=0,
                    ),
                ),
            )
        )
    base_weight, extra_weights = divmod(100, len(questions))
    weights = tuple(
        base_weight + (1 if index < extra_weights else 0)
        for index in range(len(questions))
    )
    return Activity(
        id=activity_id,
        competency_id=competency_id,
        activity_type=activity_type,
        difficulty=difficulty,
        title=title,
        objective=objective,
        required_concept_ids=required_concept_ids,
        questions=tuple(questions),
        evaluation_rule=EvaluationRule(
            parts=tuple(
                CorrectnessEvaluationPart(
                    question_key=question.key, weight_percentage=weight
                )
                for question, weight in zip(questions, weights, strict=True)
            )
        ),
    )


def _adaptive_boolean_code_diagnostic(
    *,
    activity_id: str,
    competency_id: str,
    concept_id: str,
    difficulty: ActivityDifficulty,
    title: str,
    objective: str,
    requires_input: bool = True,
) -> Activity:
    question_key = 'q1'
    operator = 'and' if requires_input else 'or'
    concept_description = (
        'Aplica E lógico para exigir senha e documento.'
        if requires_input
        else 'Aplica OU lógico para aceitar qualquer uma das alternativas.'
    )
    criterion_key = f'{operator}-logic'
    expected_behavior = (
        'A solução imprime true somente quando senha e documento são true.'
        if requires_input
        else 'A função retorna true quando ingresso ou convite é true.'
    )
    concept_criterion = CodeConceptCriterion(
        concept_id=concept_id,
        description=concept_description,
        level_observations=tuple(
            CodeLevelObservation(
                id=f'seed-diagnostic-{operator}-{level}',
                level=level,
                evidence=(
                    expected_behavior
                    if level == 100
                    else f'A implementação demonstra o nível {level} de aplicação da regra {operator.upper()}.'
                ),
                interpretation_limit='Avalia somente a lógica observável nesta resposta.',
            )
            for level in (0, 25, 50, 75, 100)
        ),
        inconclusive_observation=CodeInconclusiveObservation(
            id=f'seed-diagnostic-{operator}-inconclusive',
            text=f'Não foi possível determinar se a resposta aplica a regra {operator.upper()}.',
        ),
    )
    if requires_input:
        prompt = (
            'Complete e execute o programa. Ele deve imprimir `true` somente quando '
            'a pessoa tiver senha e documento. Teste combinações de `true` e `false`.'
        )
        initial_content = (
            "let entrada = ''\n"
            "process.stdin.on('data', (trecho) => { entrada += trecho })\n"
            "process.stdin.on('end', () => {\n"
            '  const [senha, documento] = entrada.trim().split(/\\s+/)\n'
            "  const temSenha = senha === 'true'\n"
            "  const temDocumento = documento === 'true'\n"
            '  const podeEntrar = false // Complete a regra E.\n'
            '  console.log(podeEntrar)\n'
            '})\n'
        )
    else:
        prompt = (
            'Complete a função `podeEntrar`. O programa executa os casos abaixo '
            'automaticamente; não é necessário ler dados de entrada. Avaliaremos '
            'somente a lógica implementada na função.'
        )
        initial_content = (
            'function podeEntrar(temIngresso, temConvite) {\n'
            '  // Complete a regra OU.\n'
            '  return false\n'
            '}\n\n'
            'const casos = [[false, false], [false, true], [true, false], [true, true]]\n'
            'for (const [ingresso, convite] of casos) {\n'
            '  console.log(podeEntrar(ingresso, convite))\n'
            '}\n'
        )
    question = JavascriptStdinQuestion(
        key=question_key,
        prompt=prompt,
        initial_files=(
            JavascriptInitialFile(
                path='src/main.js',
                content=initial_content,
                editable=True,
            ),
        ),
        entrypoint='src/main.js',
        fixed_dependencies=(),
        permitted_commands=(
            JavascriptPermittedCommand(
                id='run-main',
                executable='node',
                arguments=('src/main.js',),
            ),
        ),
        concept_criteria=(concept_criterion,),
    )
    rubric = CodeRubricCriterion(
        key=criterion_key,
        name=f'Regra {operator.upper()}',
        description=(
            'Exige senha e documento para permitir a entrada.'
            if requires_input
            else 'Permite a entrada quando houver ingresso ou convite.'
        ),
        weight_percentage=100,
        required=True,
        fixed_comments=tuple(
            CodeRubricComment(
                id=f'seed-diagnostic-{operator}-comment-{level}',
                level=level,
                text={
                    0: 'A solução não aplica a regra lógica pedida.',
                    25: 'A solução reconhece uma das condições, mas não aplica a regra completa.',
                    50: 'A solução aplica parte da regra, mas falha em alguns casos.',
                    75: 'A solução está quase correta; revise os casos de teste.',
                    100: expected_behavior,
                }[level],
            )
            for level in (0, 25, 50, 75, 100)
        ),
        inconclusive_comment=CodeInconclusiveComment(
            id=f'seed-diagnostic-{operator}-rubric-inconclusive',
            text='Não foi possível avaliar a implementação; tente enviar novamente.',
        ),
    )
    return Activity(
        id=activity_id,
        competency_id=competency_id,
        activity_type=ActivityType.DIAGNOSTIC,
        difficulty=difficulty,
        title=title,
        objective=objective,
        required_concept_ids=(),
        questions=(question,),
        evaluation_rule=EvaluationRule(
            parts=(
                CodeRubricEvaluationPart(
                    question_key=question_key,
                    weight_percentage=100,
                    criteria=(rubric,),
                ),
            ),
        ),
    )


def _adaptive_activities() -> tuple[Activity, ...]:
    scenarios = (
        (
            ActivityType.DIAGNOSTIC,
            ActivityDifficulty.EASY,
            'Diagnóstico: decisão direta',
            'Identificar um ramo simples.',
            (
                (
                    'Se idade 17 é menor que 18, qual saída?',
                    'Menor de idade',
                    'Maior de idade',
                    'a',
                ),
            ),
        ),
        (
            ActivityType.DIAGNOSTIC,
            ActivityDifficulty.MEDIUM,
            'Diagnóstico: condições conjuntas',
            'Aplicar duas condições.',
            (
                (
                    'A entrada exige ingresso e documento; há ingresso, mas não documento. Entra?',
                    'Sim',
                    'Não',
                    'b',
                ),
            ),
        ),
        (
            ActivityType.DIAGNOSTIC,
            ActivityDifficulty.HARD,
            'Diagnóstico: precedência de regras',
            'Resolver regras com prioridade.',
            (
                (
                    'Urgência tem prioridade sobre ordem de chegada; a pessoa chegou depois e é urgente. Quem vai primeiro?',
                    'A pessoa urgente',
                    'Quem chegou antes',
                    'a',
                ),
            ),
        ),
        (
            ActivityType.LEARNING,
            ActivityDifficulty.EASY,
            'Decisões na fila',
            'Escolher ramos em uma fila de atendimento.',
            (
                ('Se a fila está vazia, o atendente chama alguém?', 'Não', 'Sim', 'a'),
                (
                    'Se há senha preferencial, qual fila é chamada primeiro?',
                    'Preferencial',
                    'Comum',
                    'a',
                ),
                (
                    'Sem senha preferencial, qual fila é chamada?',
                    'Comum',
                    'Nenhuma',
                    'a',
                ),
            ),
        ),
        (
            ActivityType.LEARNING,
            ActivityDifficulty.EASY,
            'Entrada no cinema',
            'Aplicar condições de entrada.',
            (
                (
                    'A sessão exige ingresso; Ana não tem ingresso. Ela entra?',
                    'Sim',
                    'Não',
                    'b',
                ),
                (
                    'A classificação é 16; Beto tem 18. A idade permite entrada?',
                    'Permite',
                    'Impede',
                    'a',
                ),
                (
                    'A classificação é 18; Cris tem 17. A idade permite entrada?',
                    'Permite',
                    'Impede',
                    'b',
                ),
            ),
        ),
        (
            ActivityType.LEARNING,
            ActivityDifficulty.MEDIUM,
            'Faixas de frete',
            'Interpretar condições por faixas de valor.',
            (
                (
                    'Frete grátis vale para pedido de R$ 100 ou mais; pedido de R$ 99 recebe?',
                    'Sim',
                    'Não',
                    'b',
                ),
                ('Pedido de R$ 100 recebe frete grátis?', 'Sim', 'Não', 'a'),
                (
                    'Cupom exige frete pago; pedido com frete grátis usa o cupom?',
                    'Sim',
                    'Não',
                    'b',
                ),
            ),
        ),
        (
            ActivityType.LEARNING,
            ActivityDifficulty.MEDIUM,
            'Credenciais de evento',
            'Combinar condições de acesso.',
            (
                (
                    'Acesso exige convite e documento; Rui tem ambos. Entra?',
                    'Entra',
                    'Não entra',
                    'a',
                ),
                (
                    'Lia tem convite, mas não documento. Entra?',
                    'Entra',
                    'Não entra',
                    'b',
                ),
                (
                    'Noa tem documento, mas não convite. Entra?',
                    'Entra',
                    'Não entra',
                    'b',
                ),
            ),
        ),
        (
            ActivityType.LEARNING,
            ActivityDifficulty.HARD,
            'Triagem de suporte',
            'Aplicar prioridade e exceções.',
            (
                (
                    'Incidente crítico tem prioridade sobre horário; chegou por último. Vai primeiro?',
                    'Sim',
                    'Não',
                    'a',
                ),
                (
                    'Sem incidentes críticos, a regra é ordem de chegada. A última pessoa vai primeiro?',
                    'Sim',
                    'Não',
                    'b',
                ),
                (
                    'Um chamado crítico foi resolvido; outro comum chegou antes de um novo crítico. Qual segue?',
                    'Novo crítico',
                    'Comum antigo',
                    'a',
                ),
            ),
        ),
        (
            ActivityType.LEARNING,
            ActivityDifficulty.HARD,
            'Promoções combinadas',
            'Aplicar precedência entre regras comerciais.',
            (
                (
                    'Regra: cupom VIP substitui desconto comum. Cliente VIP tem ambos; qual vale?',
                    'VIP',
                    'Comum',
                    'a',
                ),
                (
                    'Sem cupom VIP, o desconto comum de 10% está ativo. Qual vale?',
                    'Nenhum',
                    'Comum',
                    'b',
                ),
                (
                    'Regra: produto em liquidação não aceita cupons. Há cupom VIP e liquidação; qual vale?',
                    'Liquidação',
                    'VIP',
                    'a',
                ),
            ),
        ),
    )
    return tuple(
        _adaptive_choice_activity(
            activity_id=activity_id,
            competency_id=SEED_ADAPTIVE_COMPETENCY_ID,
            concept_id=SEED_ADAPTIVE_CONCEPT_ID,
            activity_type=activity_type,
            difficulty=difficulty,
            title=title,
            objective=objective,
            items=items,
        )
        for activity_id, (activity_type, difficulty, title, objective, items) in zip(
            SEED_ADAPTIVE_ACTIVITY_IDS, scenarios, strict=True
        )
    )


def _adaptive_lab_activities() -> tuple[Activity, ...]:
    # Three diagnostic levels plus two independent learning Activities per level
    # let a learner observe coverage, replacement, mastery and regression.
    conditions = (
        (
            'Diagnóstico: comparar valores',
            'Reconhecer uma condição simples',
            (
                (
                    'Considere o código:\n\n```python\nidade = 17\nlimite = 18\npode_entrar = idade >= limite\n```\n\nQual é o valor de `pode_entrar`?',
                    'True',
                    'False',
                    'b',
                ),
            ),
        ),
        (
            'Diagnóstico: incluir o limite',
            'Verificar um limite inclusivo',
            (('100 é maior ou igual a 100?', 'Sim', 'Não', 'a'),),
        ),
        (
            'Diagnóstico: combinar condições',
            'Avaliar uma conjunção',
            (
                (
                    'Acesso exige crachá e código; há só crachá. Libera?',
                    'Sim',
                    'Não',
                    'b',
                ),
            ),
        ),
        (
            'Entrada por idade',
            'Aplicar comparações simples',
            (
                ('18 é maior que 16?', 'Sim', 'Não', 'a'),
                ('15 é maior que 16?', 'Sim', 'Não', 'b'),
                ('16 é igual a 16?', 'Sim', 'Não', 'a'),
                _MultipleSelectionSeedQuestion(
                    prompt=(
                        'Considere o código:\n\n```python\n'
                        'idade = 16\nidade_minima = 16\n'
                        'pode_entrar = idade >= idade_minima\n'
                        '```\n\nQuais afirmações são verdadeiras?'
                    ),
                    options=(
                        ('a', 'idade == idade_minima é True.', True),
                        ('b', 'pode_entrar é True.', True),
                        ('c', 'idade > idade_minima é True.', False),
                        ('d', 'idade < idade_minima é True.', False),
                    ),
                ),
                _MultipleSelectionSeedQuestion(
                    prompt=(
                        'Considere o código:\n\n```python\n'
                        'idade = 17\nlimite = 18\n'
                        'menor_de_idade = idade < limite\n'
                        '```\n\nQuais afirmações são verdadeiras?'
                    ),
                    options=(
                        ('a', 'menor_de_idade é True.', True),
                        ('b', 'idade <= limite é True.', True),
                        ('c', 'idade == limite é True.', False),
                        ('d', 'idade > limite é True.', False),
                    ),
                ),
            ),
        ),
        (
            'Fila com limite',
            'Testar condições de lotação',
            (
                ('A fila aceita até 5; há 4. Cabe mais uma?', 'Sim', 'Não', 'a'),
                ('A fila aceita até 5; há 5. Cabe mais uma?', 'Sim', 'Não', 'b'),
                ('A fila aceita até 5; há 6. Está acima do limite?', 'Sim', 'Não', 'a'),
            ),
        ),
        (
            'Faixa de desconto',
            'Avaliar limites inclusivos',
            (
                (
                    'Desconto começa em R$ 50; compra de R$ 49 recebe?',
                    'Sim',
                    'Não',
                    'b',
                ),
                ('Compra de R$ 50 recebe desconto?', 'Sim', 'Não', 'a'),
                ('Compra de R$ 51 recebe desconto?', 'Sim', 'Não', 'a'),
            ),
        ),
        (
            'Acesso com duas condições',
            'Aplicar uma conjunção',
            (
                (
                    'Acesso exige ingresso e documento; há os dois. Entra?',
                    'Sim',
                    'Não',
                    'a',
                ),
                ('Há ingresso, mas falta documento. Entra?', 'Sim', 'Não', 'b'),
                ('Há documento, mas falta ingresso. Entra?', 'Sim', 'Não', 'b'),
            ),
        ),
        (
            'Condições com negação',
            'Combinar requisitos e bloqueios',
            (
                (
                    'Libera se tem senha e não está bloqueado; tem senha e bloqueio. Libera?',
                    'Sim',
                    'Não',
                    'b',
                ),
                ('Tem senha e não está bloqueado. Libera?', 'Sim', 'Não', 'a'),
                ('Não tem senha e não está bloqueado. Libera?', 'Sim', 'Não', 'b'),
            ),
        ),
        (
            'Limites combinados',
            'Resolver intervalos e exceções',
            (
                (
                    'Faixa aceita de 10 a 20, inclusive; valor 10 entra?',
                    'Sim',
                    'Não',
                    'a',
                ),
                ('Valor 21 entra na faixa?', 'Sim', 'Não', 'b'),
                ('Valor 20 entra na faixa?', 'Sim', 'Não', 'a'),
            ),
        ),
    )
    boolean = (
        (
            'Diagnóstico: regra E',
            'Exigir duas condições verdadeiras',
            (),
        ),
        (
            'Diagnóstico: regra OU',
            'Aceitar uma alternativa válida',
            (),
        ),
        (
            'Diagnóstico: negação',
            'Combinar uma condição com impedimento',
            (
                (
                    'Libera com senha e sem bloqueio; há senha e bloqueio. Libera?',
                    'Sim',
                    'Não',
                    'b',
                ),
            ),
        ),
        (
            'Duas exigências',
            'Praticar conjunção',
            (
                _MultipleSelectionSeedQuestion(
                    prompt=(
                        'Considere o código:\n\n```python\n'
                        'tem_cracha = True\ntem_senha = False\n'
                        'pode_entrar = tem_cracha and tem_senha\n'
                        '```\n\nQuais afirmações são verdadeiras?'
                    ),
                    options=(
                        ('a', 'tem_cracha é True.', True),
                        ('b', 'tem_senha é True.', False),
                        ('c', 'pode_entrar é False.', True),
                        ('d', 'pode_entrar é True.', False),
                    ),
                ),
                ('Há só crachá. Entra?', 'Sim', 'Não', 'b'),
                ('Há só senha. Entra?', 'Sim', 'Não', 'b'),
            ),
        ),
        (
            'Cadastro completo',
            'Verificar requisitos simultâneos',
            (
                ('Exige nome e e-mail; há os dois. Conclui?', 'Sim', 'Não', 'a'),
                ('Há nome, mas falta e-mail. Conclui?', 'Sim', 'Não', 'b'),
                ('Há e-mail, mas falta nome. Conclui?', 'Sim', 'Não', 'b'),
            ),
        ),
        (
            'Alternativas de entrada',
            'Praticar disjunção',
            (
                ('Aceita QR ou cartão; há QR. Entra?', 'Sim', 'Não', 'a'),
                ('Há cartão, mas não QR. Entra?', 'Sim', 'Não', 'a'),
                ('Não há QR nem cartão. Entra?', 'Sim', 'Não', 'b'),
            ),
        ),
        (
            'Contato disponível',
            'Usar uma de duas alternativas',
            (
                ('Basta telefone ou e-mail; há telefone. Contata?', 'Sim', 'Não', 'a'),
                ('Há só e-mail. Contata?', 'Sim', 'Não', 'a'),
                ('Não há nenhum contato. Contata?', 'Sim', 'Não', 'b'),
            ),
        ),
        (
            'Permissão com bloqueio',
            'Combinar E, OU e NÃO',
            (
                (
                    'Aceita cartão ou QR, mas bloqueio impede; há QR e bloqueio. Entra?',
                    'Sim',
                    'Não',
                    'b',
                ),
                ('Há cartão e nenhum bloqueio. Entra?', 'Sim', 'Não', 'a'),
                ('Não há cartão nem QR, e não há bloqueio. Entra?', 'Sim', 'Não', 'b'),
            ),
        ),
        (
            'Regra de envio',
            'Resolver expressão composta',
            (
                (
                    'Envia com e-mail verificado e consentimento; há ambos. Envia?',
                    'Sim',
                    'Não',
                    'a',
                ),
                (
                    'Há consentimento, mas e-mail não verificado. Envia?',
                    'Sim',
                    'Não',
                    'b',
                ),
                (
                    'Há e-mail verificado, mas consentimento foi revogado. Envia?',
                    'Sim',
                    'Não',
                    'b',
                ),
            ),
        ),
    )
    priority = (
        (
            'Diagnóstico: urgência',
            'Reconhecer uma prioridade',
            (
                (
                    'Urgência passa antes da ordem de chegada. Quem segue?',
                    'Urgente',
                    'Primeiro da fila',
                    'a',
                ),
            ),
        ),
        (
            'Diagnóstico: exceção VIP',
            'Aplicar uma exceção',
            (
                (
                    'Regra VIP substitui a comum; ambas valem. Qual usar?',
                    'VIP',
                    'Comum',
                    'a',
                ),
            ),
        ),
        (
            'Diagnóstico: bloqueio final',
            'Resolver regras concorrentes',
            (
                (
                    'Bloqueio impede acesso até para VIP. VIP bloqueado entra?',
                    'Entra',
                    'Não entra',
                    'b',
                ),
            ),
        ),
        (
            'Prioridade de atendimento',
            'Escolher a fila prioritária',
            (
                ('Há um caso urgente e um comum. Quem segue?', 'Urgente', 'Comum', 'a'),
                ('Sem urgentes, quem segue?', 'Primeiro comum', 'Último comum', 'a'),
                (
                    'Urgente chegou depois. Quem segue?',
                    'Urgente',
                    'Primeiro comum',
                    'a',
                ),
            ),
        ),
        (
            'Ordem com exceção',
            'Aplicar prioridade condicional',
            (
                (
                    'Regra: VIP antes do comum. Há VIP e comum. Quem segue?',
                    'VIP',
                    'Comum',
                    'a',
                ),
                ('Não há VIP. Quem segue?', 'Comum', 'Ninguém', 'a'),
                ('VIP chegou depois do comum. Quem segue?', 'VIP', 'Comum', 'a'),
            ),
        ),
        (
            'Cupons concorrentes',
            'Distinguir regra especial',
            (
                (
                    'Cupom especial substitui comum; há ambos. Qual vale?',
                    'Especial',
                    'Comum',
                    'a',
                ),
                ('Sem especial, há comum. Qual vale?', 'Comum', 'Nenhum', 'a'),
                (
                    'Especial expirou, comum está válido. Qual vale?',
                    'Especial',
                    'Comum',
                    'b',
                ),
            ),
        ),
        (
            'Escala de incidentes',
            'Ordenar categorias',
            (
                (
                    'Crítico antes de alto; há ambos. Qual segue?',
                    'Crítico',
                    'Alto',
                    'a',
                ),
                ('Alto antes de comum; há ambos. Qual segue?', 'Alto', 'Comum', 'a'),
                ('Sem crítico nem alto, qual segue?', 'Comum', 'Nenhum', 'a'),
            ),
        ),
        (
            'Bloqueio acima do benefício',
            'Aplicar uma proibição prioritária',
            (
                ('Bloqueio supera VIP; VIP bloqueado entra?', 'Sim', 'Não', 'b'),
                ('VIP sem bloqueio entra antes do comum?', 'Sim', 'Não', 'a'),
                ('Comum bloqueado entra?', 'Sim', 'Não', 'b'),
            ),
        ),
        (
            'Exceções em cascata',
            'Resolver prioridade e impedimento',
            (
                (
                    'Emergência supera fila; emergência chegou depois. Quem segue?',
                    'Emergência',
                    'Fila',
                    'a',
                ),
                (
                    'Bloqueio supera emergência; emergência bloqueada entra?',
                    'Sim',
                    'Não',
                    'b',
                ),
                ('Sem emergência, a fila segue ordem de chegada?', 'Sim', 'Não', 'a'),
            ),
        ),
    )
    levels = (
        ActivityDifficulty.EASY,
        ActivityDifficulty.MEDIUM,
        ActivityDifficulty.HARD,
        ActivityDifficulty.EASY,
        ActivityDifficulty.EASY,
        ActivityDifficulty.MEDIUM,
        ActivityDifficulty.MEDIUM,
        ActivityDifficulty.HARD,
        ActivityDifficulty.HARD,
    )
    result: list[Activity] = []
    for competency_id, concept_id, ids, scenarios, prerequisites in (
        (
            SEED_ADAPTIVE_LAB_CONDITIONS_COMPETENCY_ID,
            SEED_ADAPTIVE_LAB_CONDITIONS_CONCEPT_ID,
            SEED_ADAPTIVE_LAB_CONDITIONS_ACTIVITY_IDS,
            conditions,
            (),
        ),
        (
            SEED_ADAPTIVE_LAB_CONDITIONS_COMPETENCY_ID,
            SEED_ADAPTIVE_LAB_BOOLEAN_CONCEPT_ID,
            SEED_ADAPTIVE_LAB_BOOLEAN_ACTIVITY_IDS,
            boolean,
            (SEED_ADAPTIVE_LAB_CONDITIONS_CONCEPT_ID,),
        ),
        (
            SEED_ADAPTIVE_LAB_PRIORITY_COMPETENCY_ID,
            SEED_ADAPTIVE_LAB_PRIORITY_CONCEPT_ID,
            SEED_ADAPTIVE_LAB_PRIORITY_ACTIVITY_IDS,
            priority,
            (SEED_ADAPTIVE_LAB_CONDITIONS_CONCEPT_ID,),
        ),
    ):
        for index, (activity_id, difficulty, scenario) in enumerate(
            zip(ids, levels, scenarios, strict=True)
        ):
            title, objective, items = scenario
            is_diagnostic = index < 3
            if (
                competency_id == SEED_ADAPTIVE_LAB_CONDITIONS_COMPETENCY_ID
                and concept_id == SEED_ADAPTIVE_LAB_BOOLEAN_CONCEPT_ID
                and index == 0
            ):
                result.append(
                    _adaptive_boolean_code_diagnostic(
                        activity_id=activity_id,
                        competency_id=competency_id,
                        concept_id=concept_id,
                        difficulty=difficulty,
                        title=title,
                        objective=objective,
                    )
                )
                continue
            if (
                competency_id == SEED_ADAPTIVE_LAB_CONDITIONS_COMPETENCY_ID
                and concept_id == SEED_ADAPTIVE_LAB_BOOLEAN_CONCEPT_ID
                and index == 1
            ):
                result.append(
                    _adaptive_boolean_code_diagnostic(
                        activity_id=activity_id,
                        competency_id=competency_id,
                        concept_id=concept_id,
                        difficulty=difficulty,
                        title=title,
                        objective=objective,
                        requires_input=False,
                    )
                )
                continue
            result.append(
                _adaptive_choice_activity(
                    activity_id=activity_id,
                    competency_id=competency_id,
                    concept_id=concept_id,
                    activity_type=(
                        ActivityType.DIAGNOSTIC
                        if is_diagnostic
                        else ActivityType.LEARNING
                    ),
                    difficulty=difficulty,
                    title=title,
                    objective=objective,
                    items=items,
                    required_concept_ids=() if is_diagnostic else prerequisites,
                )
            )
    return tuple(result)


def _build_mentor_seed() -> tuple[tuple[MentorSession, ...], tuple[MentorMessage, ...]]:
    conversations = (
        (
            'Organização dos estudos',
            'Como posso organizar meus estudos de programação durante a semana?',
            'Separe pequenos blocos de estudo e alterne teoria com exercícios. Comece por uma meta concreta para cada dia.',
        ),
        (
            'Dúvidas sobre variáveis',
            'Qual é a diferença entre declarar uma variável e atribuir um valor?',
            'Declarar apresenta a variável; atribuir define seu valor. Em JavaScript, let pontos = 10 faz as duas coisas.',
        ),
        (
            'Prática de lógica',
            'Quero praticar condições booleanas. Por onde devo começar?',
            None,
        ),
    )
    sessions: list[MentorSession] = []
    messages: list[MentorMessage] = []
    for index, (title, prompt, response) in enumerate(conversations):
        session_id = f'01SHF000000000000000000{800 + index:03d}'
        message_id = f'01SHF000000000000000000{810 + index * 2:03d}'
        created_at = SEED_CREATED_AT + timedelta(days=index)
        replied_at = created_at + timedelta(minutes=1)
        activity_at = replied_at if response else created_at
        sessions.append(
            MentorSession(
                id=session_id,
                account_id=SEED_ACCOUNT_ID,
                title=title,
                created_at=created_at,
                updated_at=activity_at,
                last_activity_at=activity_at,
            )
        )
        messages.append(
            MentorMessage(
                id=message_id,
                session_id=session_id,
                role=MentorMessageRole.LEARNER,
                content=prompt,
                created_at=created_at,
                in_reply_to_message_id=None,
            )
        )
        if response:
            messages.append(
                MentorMessage(
                    id=f'01SHF000000000000000000{811 + index * 2:03d}',
                    session_id=session_id,
                    role=MentorMessageRole.MENTOR,
                    content=response,
                    created_at=replied_at,
                    in_reply_to_message_id=message_id,
                )
            )
    summary_session, summary_messages = _build_long_mentor_conversation_seed(
        len(conversations)
    )
    sessions.append(summary_session)
    messages.extend(summary_messages)
    removed_session, removed_messages = _build_removed_mentor_conversation_seed()
    sessions.append(removed_session)
    messages.extend(removed_messages)
    return tuple(sessions), tuple(messages)


SEED_REMOVED_MENTOR_SESSION_ID = '01SHF000000000000000000804'
SEED_REMOVED_MENTOR_MESSAGE_ID = '01SHF000000000000000000850'


def _build_removed_mentor_conversation_seed() -> tuple[
    MentorSession, tuple[MentorMessage, ...]
]:
    """Create the conversation that the seeder deletes to show an unavailable origin."""
    created_at = SEED_CREATED_AT + timedelta(days=4)
    replied_at = created_at + timedelta(minutes=1)
    session = MentorSession(
        id=SEED_REMOVED_MENTOR_SESSION_ID,
        account_id=SEED_ACCOUNT_ID,
        title='Índices de listas',
        created_at=created_at,
        updated_at=replied_at,
        last_activity_at=replied_at,
    )
    messages = (
        MentorMessage(
            id=SEED_REMOVED_MENTOR_MESSAGE_ID,
            session_id=session.id,
            role=MentorMessageRole.LEARNER,
            content='Sempre me confundo com os índices de uma lista. Como pensar neles?',
            created_at=created_at,
            in_reply_to_message_id=None,
        ),
        MentorMessage(
            id='01SHF000000000000000000851',
            session_id=session.id,
            role=MentorMessageRole.MENTOR,
            content='Pense no índice como a distância desde o início. O primeiro item tem distância zero.',
            created_at=replied_at,
            in_reply_to_message_id=SEED_REMOVED_MENTOR_MESSAGE_ID,
        ),
    )
    return session, messages


def _build_learner_memories_seed() -> tuple[LearnerMemoryDetails, ...]:
    """Create sample memories whose origins point at the seeded conversations."""
    preference = LearnerMemoryCategory.EXPLANATION_PREFERENCE
    knowledge = LearnerMemoryCategory.DECLARED_KNOWLEDGE
    interest = LearnerMemoryCategory.INTEREST_OR_INTENTION
    difficulty = LearnerMemoryCategory.RECURRING_DIFFICULTY
    samples: tuple[
        tuple[
            LearnerMemoryCategory,
            str,
            tuple[tuple[str, str], ...],
            tuple[tuple[str, str], ...],
        ],
        ...,
    ] = (
        (
            preference,
            'Prefiro respostas com tabelas comparativas.',
            (('tabela comparativa', 'Tabelas comparativas'), ('resposta', 'Respostas')),
            (('01SHF000000000000000000800', '01SHF000000000000000000810'),),
        ),
        (
            preference,
            'Aprendo melhor com analogias do dia a dia.',
            (('analogia', 'Analogias do dia a dia'),),
            (('01SHF000000000000000000801', '01SHF000000000000000000812'),),
        ),
        (
            knowledge,
            'Já sei declarar variáveis em JavaScript.',
            (('variavel', 'Variáveis'), ('javascript', 'JavaScript')),
            (('01SHF000000000000000000801', '01SHF000000000000000000812'),),
        ),
        (
            knowledge,
            'Conheço o básico de listas em Python.',
            (('lista', 'Listas'), ('python', 'Python')),
            (
                ('01SHF000000000000000000803', '01SHF000000000000000000820'),
                ('01SHF000000000000000000803', '01SHF000000000000000000822'),
            ),
        ),
        (
            interest,
            'Quero criar um jogo simples usando condições.',
            (('jogo simples', 'Jogo simples'), ('condicao', 'Condições')),
            (('01SHF000000000000000000802', '01SHF000000000000000000814'),),
        ),
        (
            interest,
            'Pretendo me preparar para uma vaga de analista de dados.',
            (('analista de dados', 'Analista de dados'),),
            (('01SHF000000000000000000800', '01SHF000000000000000000810'),),
        ),
        (
            difficulty,
            'Tenho dificuldade em saber quando usar while ou for.',
            (('lacos while', 'Laços while'), ('lacos for', 'Laços for')),
            (('01SHF000000000000000000803', '01SHF000000000000000000840'),),
        ),
        (
            difficulty,
            'Sempre me confundo com os índices de uma lista.',
            (('indice', 'Índices'), ('lista', 'Listas')),
            ((SEED_REMOVED_MENTOR_SESSION_ID, SEED_REMOVED_MENTOR_MESSAGE_ID),),
        ),
    )
    memories: list[LearnerMemoryDetails] = []
    for index, (category, content, concepts, origins) in enumerate(samples):
        declared_at = SEED_CREATED_AT + timedelta(days=index, hours=12)
        memories.append(
            LearnerMemoryDetails(
                memory=LearnerMemory(
                    id=f'01SHF000000000000000000{900 + index:03d}',
                    account_id=SEED_ACCOUNT_ID,
                    category=category,
                    content=content,
                    version=1,
                    last_declared_at=declared_at,
                    created_at=declared_at,
                    updated_at=declared_at,
                ),
                origins=tuple(
                    LearnerMemoryOriginView(
                        session_id=session_id,
                        message_id=message_id,
                        conversation_title=None,
                        is_available=True,
                        declared_at=declared_at,
                    )
                    for session_id, message_id in origins
                ),
                concepts=tuple(
                    LearnerMemoryConcept(key=key, label=label)
                    for key, label in concepts
                ),
            )
        )
    return tuple(memories)


def _build_long_mentor_conversation_seed(
    index: int,
) -> tuple[MentorSession, tuple[MentorMessage, ...]]:
    """Create a conversation one learner message short of the summary threshold.

    Thirty messages (fifteen answered pairs) plus the next learner message make 31;
    excluding the ten most recent leaves 21, which reaches the 20-message threshold,
    so sending any message in this conversation summarizes its older part first.
    """
    pairs = (
        (
            'O que é uma lista em Python e para que ela serve?',
            'Uma lista guarda vários valores em ordem dentro de uma única variável. Use colchetes, como em notas = [7, 9, 10].',
        ),
        (
            'Como eu acesso o primeiro item de uma lista?',
            'Use o índice zero. Lembre-se de que a contagem dos índices começa em 0, então notas[0] devolve o primeiro item.',
        ),
        (
            'Meu laço não mostra o último item da lista. O que esqueci?',
            'Veja quais índices range produz e compare com o tamanho da lista. O limite final de range não é incluído.',
        ),
        (
            'Então range(5) vai de 0 até 5 ou até 4?',
            'Ele vai de 0 até 4. Teste imprimir list(range(5)) para ver os cinco números que range produz.',
        ),
        (
            'Como faço para percorrer todos os itens com for?',
            'Escreva for nota in notas: e use a variável nota dentro do bloco. Assim você não precisa controlar o índice.',
        ),
        (
            'Qual a diferença entre percorrer pelos itens e percorrer pelos índices?',
            'Percorrer pelos itens entrega o valor direto. Percorrer pelos índices com range(len(notas)) é útil quando você precisa da posição.',
        ),
        (
            'O que significa um índice negativo em uma lista?',
            'Índice negativo conta a partir do fim. Observe que notas[-1] devolve o último item da lista.',
        ),
        (
            'Como adiciono um item no final da lista?',
            'Use o método append. Por exemplo, notas.append(8) coloca o valor 8 depois do último item.',
        ),
        (
            'Como removo um item da lista pelo valor?',
            'Use o método remove com o valor desejado. Lembre-se de que ele apaga apenas a primeira ocorrência encontrada.',
        ),
        (
            'O que acontece se eu pedir um índice que não existe?',
            'O Python mostra um IndexError. Verifique o tamanho da lista com len antes de acessar uma posição.',
        ),
        (
            'Qual a diferença entre while e for em um laço?',
            'O for repete para cada item de uma sequência. O while repete enquanto uma condição for verdadeira, então você controla a parada.',
        ),
        (
            'Como evito um laço while infinito?',
            'Garanta que a condição mude dentro do bloco. Atualize a variável de controle a cada repetição para o laço terminar.',
        ),
        (
            'Como somo todos os valores de uma lista?',
            'Crie uma variável total começando em zero e adicione cada item dentro do for. A função sum também faz isso.',
        ),
        (
            'Como encontro o maior valor de uma lista?',
            'Compare cada item com o maior valor visto até agora. A função max devolve esse valor diretamente.',
        ),
        (
            'Como verifico se um valor está dentro da lista?',
            'Use o operador in. A expressão 9 in notas devolve True quando o valor existe na lista.',
        ),
    )
    session_id = f'01SHF000000000000000000{800 + index:03d}'
    created_at = SEED_CREATED_AT + timedelta(days=index, hours=9)
    messages: list[MentorMessage] = []
    for position, (question, answer) in enumerate(pairs):
        learner_id = f'01SHF000000000000000000{820 + position * 2:03d}'
        asked_at = created_at + timedelta(minutes=position * 3)
        messages.append(
            MentorMessage(
                id=learner_id,
                session_id=session_id,
                role=MentorMessageRole.LEARNER,
                content=question,
                created_at=asked_at,
                in_reply_to_message_id=None,
            )
        )
        messages.append(
            MentorMessage(
                id=f'01SHF000000000000000000{821 + position * 2:03d}',
                session_id=session_id,
                role=MentorMessageRole.MENTOR,
                content=answer,
                created_at=asked_at + timedelta(minutes=1),
                in_reply_to_message_id=learner_id,
            )
        )
    last_activity_at = messages[-1].created_at
    session = MentorSession(
        id=session_id,
        account_id=SEED_ACCOUNT_ID,
        title='Listas e laços em Python',
        created_at=created_at,
        updated_at=last_activity_at,
        last_activity_at=last_activity_at,
    )
    return session, tuple(messages)


def _is_choice_activity(activity: Activity) -> bool:
    return all(
        isinstance(question, (SingleChoiceQuestion, MultipleSelectionQuestion))
        for question in activity.questions
    )


def _choice_activity_record(
    *,
    attempt_id: str,
    evaluation_id: str,
    skill_experience_id: str,
    activity: Activity,
    kind: ActivityAttemptKind,
    submitted_at: datetime,
    diagnostic_run_id: str | None = None,
    incorrect_question_keys: frozenset[str] = frozenset(),
) -> tuple[ActivityAttempt, ActivityEvaluation]:
    """Create one submitted choice attempt and its completed evaluation."""
    weights = {
        part.question_key: Decimal(part.weight_percentage)
        for part in activity.evaluation_rule.parts
    }
    answers: list[ActivityAnswer] = []
    snapshot_questions: list[CurriculumChoiceQuestionSnapshot] = []
    result_parts: list[ChoiceEvaluationResult] = []
    score = Decimal('0')
    for question in activity.questions:
        if not isinstance(question, (SingleChoiceQuestion, MultipleSelectionQuestion)):
            raise TypeError('Seeded choice records require choice activities.')

        is_correct = question.key not in incorrect_question_keys
        selected_keys = tuple(
            option.key for option in question.options if option.is_correct is is_correct
        )
        if isinstance(question, SingleChoiceQuestion):
            answers.append(
                SingleChoiceAnswer(
                    question_key=question.key,
                    selected_option_key=selected_keys[0],
                )
            )
            kind_name = 'single_choice'
        else:
            answers.append(
                MultipleSelectionAnswer(
                    question_key=question.key,
                    selected_option_keys=selected_keys,
                )
            )
            kind_name = 'multiple_selection'

        if is_correct:
            score += weights.get(question.key, Decimal('0'))
        result_parts.append(
            ChoiceEvaluationResult(
                question_key=question.key,
                score=Decimal('100') if is_correct else Decimal('0'),
                is_correct=is_correct,
                explanation=(
                    question.correct_explanation or 'Resposta correta.'
                    if is_correct
                    else question.incorrect_explanation
                    or 'Revise o conceito e tente novamente.'
                ),
            )
        )
        snapshot_questions.append(
            CurriculumChoiceQuestionSnapshot(
                key=question.key,
                kind=kind_name,
                prompt=question.prompt,
                options=tuple(
                    CurriculumChoiceOptionSnapshot(
                        key=option.key,
                        text=option.text,
                        is_correct=option.is_correct,
                    )
                    for option in question.options
                ),
                correct_explanation=question.correct_explanation or 'Resposta correta.',
                incorrect_explanation=question.incorrect_explanation
                or 'Revise o conceito e tente novamente.',
                concept_criteria=tuple(
                    CurriculumChoiceConceptCriterionSnapshot(
                        concept_id=criterion.concept_id,
                        criterion=criterion.criterion,
                        examples=criterion.examples,
                        limits=criterion.limits,
                        correct_score=(
                            Decimal(criterion.correct_score)
                            if criterion.correct_score is not None
                            else None
                        ),
                        incorrect_score=(
                            Decimal(criterion.incorrect_score)
                            if criterion.incorrect_score is not None
                            else None
                        ),
                    )
                    for criterion in question.concept_criteria
                ),
            )
        )

    attempt = ActivityAttempt(
        id=attempt_id,
        skill_experience_id=skill_experience_id,
        competency_id=activity.competency_id,
        activity_id=activity.id,
        kind=kind,
        answers=tuple(answers),
        submitted_at=submitted_at,
        grading_snapshot=CurriculumChoiceActivitySnapshot(
            id=activity.id,
            competency_id=activity.competency_id,
            difficulty=activity.difficulty.value,
            title=activity.title,
            questions=tuple(snapshot_questions),
            parts=tuple(
                CurriculumChoicePartSnapshot(
                    question_key=part.question_key,
                    weight_percentage=Decimal(part.weight_percentage),
                )
                for part in activity.evaluation_rule.parts
            ),
            required_concept_ids=activity.required_concept_ids,
            activity_type=activity.activity_type.value,
        ),
        diagnostic_run_id=diagnostic_run_id,
    )
    evaluation = ActivityEvaluation(
        id=evaluation_id,
        attempt_id=attempt_id,
        status=ActivityEvaluationStatus.COMPLETED,
        parts=tuple(result_parts),
        started_at=submitted_at - timedelta(minutes=2),
        score=score,
        completed_at=submitted_at,
        effect_applied_at=submitted_at,
    )
    return attempt, evaluation


def _build_logic_learning_records(
    curriculum: LogicProgrammingSeed,
) -> tuple[tuple[ActivityAttempt, ...], tuple[ActivityEvaluation, ...]]:
    """Create reproducible completed diagnostic and learning activity records."""
    activities = curriculum.activities
    diagnostic_ids = set(curriculum.skill.initial_diagnostic_activity_ids)
    diagnostic_activities = tuple(
        activity for activity in activities if activity.id in diagnostic_ids
    )
    learning_activities = tuple(
        activity
        for activity in activities
        if activity.activity_type is ActivityType.LEARNING
        and _is_choice_activity(activity)
    )[:2]
    completed_activities = (*diagnostic_activities, *learning_activities)

    attempts: list[ActivityAttempt] = []
    evaluations: list[ActivityEvaluation] = []
    for index, activity in enumerate(completed_activities):
        is_diagnostic = activity.id in diagnostic_ids
        attempt, evaluation = _choice_activity_record(
            attempt_id=f'01SHF000000000000000000{600 + index:03d}',
            evaluation_id=f'01SHF000000000000000000{700 + index:03d}',
            skill_experience_id=SEED_LOGIC_EXPERIENCE_ID,
            activity=activity,
            kind=(
                ActivityAttemptKind.DIAGNOSTIC
                if is_diagnostic
                else ActivityAttemptKind.LEARNING
            ),
            submitted_at=SEED_CREATED_AT + timedelta(days=1, minutes=index * 5),
            diagnostic_run_id=(
                'seed-logic-initial-diagnostic' if is_diagnostic else None
            ),
        )
        attempts.append(attempt)
        evaluations.append(evaluation)

    return tuple(attempts), tuple(evaluations)


def _choice_concept_observations(
    attempts: tuple[ActivityAttempt, ...],
    evaluations: tuple[ActivityEvaluation, ...],
) -> tuple[ConceptObservation, ...]:
    """Concept evidence that grading these choice attempts records.

    Mirrors the choice evaluation: each answered question adds, per Concept
    criterion, its correct or incorrect score, and diagnostic attempts produce
    diagnostic evidence. The diagnostic result and evolution pages read only
    this evidence, so a seeded diagnosis without it shows no starting point.
    """
    evaluations_by_attempt = {item.attempt_id: item for item in evaluations}
    observations: list[ConceptObservation] = []
    for attempt in attempts:
        evaluation = evaluations_by_attempt.get(attempt.id)
        snapshot = attempt.grading_snapshot
        if (
            evaluation is None
            or evaluation.completed_at is None
            or not isinstance(snapshot, CurriculumChoiceActivitySnapshot)
        ):
            continue

        correct_by_question = {
            part.question_key: part.is_correct
            for part in evaluation.parts
            if isinstance(part, ChoiceEvaluationResult)
        }
        scores: dict[str, list[Decimal | None]] = {}
        for question in snapshot.questions:
            is_correct = correct_by_question[question.key]
            for criterion in question.concept_criteria:
                scores.setdefault(criterion.concept_id, []).append(
                    criterion.correct_score if is_correct else criterion.incorrect_score
                )
        first_submitted_at = min(
            item.submitted_at
            for item in attempts
            if item.skill_experience_id == attempt.skill_experience_id
            and item.activity_id == attempt.activity_id
            and item.diagnostic_run_id == attempt.diagnostic_run_id
        )
        observations.extend(
            ConceptObservation(
                attempt_id=attempt.id,
                activity_id=attempt.activity_id,
                concept_id=concept_id,
                difficulty=LearningActivityDifficulty(snapshot.difficulty),
                first_submitted_at=first_submitted_at,
                submitted_at=attempt.submitted_at,
                completed_at=evaluation.completed_at,
                question_scores=tuple(concept_scores),
                diagnostic=attempt.kind is ActivityAttemptKind.DIAGNOSTIC,
            )
            for concept_id, concept_scores in sorted(scores.items())
        )
    return tuple(observations)


_ALL_LEARNING_DIFFICULTIES = tuple(LearningActivityDifficulty)


@structure
class _CompletedCompetencyPlan:
    competency_id: str
    initial_progress: Decimal | None
    final_progress: Decimal
    mastered_at: datetime
    initial_difficulties: tuple[LearningActivityDifficulty, ...] = (
        _ALL_LEARNING_DIFFICULTIES
    )


@structure
class _CompletedSkillsSeed:
    goal: Goal
    skill_experiences: tuple[SkillExperience, ...]
    competency_progresses: tuple[CompetencyProgress, ...]
    activity_attempts: tuple[ActivityAttempt, ...]
    activity_evaluations: tuple[ActivityEvaluation, ...]


class _CompletedRecords:
    """Collect reproducible attempts and evaluations for the completed Skills."""

    def __init__(self) -> None:
        self.attempts: list[ActivityAttempt] = []
        self.evaluations: list[ActivityEvaluation] = []

    def add(
        self,
        *,
        skill_experience_id: str,
        activity: Activity,
        kind: ActivityAttemptKind,
        submitted_at: datetime,
        diagnostic_run_id: str | None = None,
        incorrect_question_keys: frozenset[str] = frozenset(),
    ) -> None:
        number = len(self.attempts)
        attempt, evaluation = _choice_activity_record(
            attempt_id=f'01SHFDN{2000 + number:019d}',
            evaluation_id=f'01SHFDN{3000 + number:019d}',
            skill_experience_id=skill_experience_id,
            activity=activity,
            kind=kind,
            submitted_at=submitted_at,
            diagnostic_run_id=diagnostic_run_id,
            incorrect_question_keys=incorrect_question_keys,
        )
        self.attempts.append(attempt)
        self.evaluations.append(evaluation)

    def add_learning_path(
        self,
        *,
        skill_experience_id: str,
        activities: tuple[Activity, ...],
        plans: tuple[_CompletedCompetencyPlan, ...],
        started_at: datetime,
    ) -> None:
        """Practice three Learning Activities per Competency until its mastery.

        The first Activity is retried after a partial answer, so each Competency
        counts three Activities and four learning attempts.
        """
        previous_mastery = started_at
        for plan in plans:
            practiced = tuple(
                activity
                for activity in activities
                if activity.competency_id == plan.competency_id
                and activity.activity_type is ActivityType.LEARNING
                and _is_choice_activity(activity)
            )[:3]
            step = (plan.mastered_at - previous_mastery) / (len(practiced) + 2)
            for index, activity in enumerate((practiced[0], *practiced), start=1):
                self.add(
                    skill_experience_id=skill_experience_id,
                    activity=activity,
                    kind=ActivityAttemptKind.LEARNING,
                    submitted_at=previous_mastery + step * index,
                    incorrect_question_keys=(
                        frozenset({activity.questions[0].key})
                        if index == 1
                        else frozenset()
                    ),
                )
            previous_mastery = plan.mastered_at


def _completion_summary(
    *,
    plans: tuple[_CompletedCompetencyPlan, ...],
    concepts: tuple[Concept, ...],
    started_at: datetime,
    completed_at: datetime,
) -> SkillCompletionSummary:
    competencies = tuple(
        CompetencyCompletionSummary(
            competency_id=plan.competency_id,
            initial_progress=plan.initial_progress,
            final_progress=plan.final_progress,
            initial_coverage_complete=(
                plan.initial_progress is not None
                and plan.initial_difficulties == _ALL_LEARNING_DIFFICULTIES
            ),
            concepts=tuple(
                ConceptCompletionSummary(
                    concept_id=concept.id,
                    initial_progress=plan.initial_progress,
                    final_progress=plan.final_progress,
                    initial_observed_difficulties=(
                        plan.initial_difficulties
                        if plan.initial_progress is not None
                        else ()
                    ),
                    final_observed_difficulties=_ALL_LEARNING_DIFFICULTIES,
                )
                for concept in concepts
                if concept.competency_id == plan.competency_id
            ),
        )
        for plan in plans
    )
    known_starts = tuple(
        plan.initial_progress for plan in plans if plan.initial_progress is not None
    )
    return SkillCompletionSummary(
        competencies=competencies,
        initial_progress=(
            sum(known_starts, start=Decimal('0')) / len(known_starts)
            if known_starts
            else None
        ),
        final_progress=sum((plan.final_progress for plan in plans), start=Decimal('0'))
        / len(plans),
        started_at=started_at,
        completed_at=completed_at,
        initial_coverage_complete=all(
            item.initial_coverage_complete for item in competencies
        ),
    )


def _completed_progresses(
    *,
    skill_experience_id: str,
    plans: tuple[_CompletedCompetencyPlan, ...],
    first_id: int,
    started_at: datetime,
) -> tuple[CompetencyProgress, ...]:
    return tuple(
        CompetencyProgress(
            id=f'01SHFDN{first_id + index:019d}',
            skill_experience_id=skill_experience_id,
            competency_id=plan.competency_id,
            content_released=True,
            created_at=started_at,
            updated_at=plan.mastered_at,
            initial_progress=plan.initial_progress,
            current_progress=plan.final_progress,
            status=CompetencyProgressStatus.MASTERED,
            mastered_at=plan.mastered_at,
            hard_activity_score=plan.final_progress,
            coverage_complete=True,
        )
        for index, plan in enumerate(plans)
    )


def _build_completed_skills_seed(
    *,
    concepts: tuple[Concept, ...],
    activities: tuple[Activity, ...],
    logic_diagnostic_activity_ids: tuple[str, ...],
) -> _CompletedSkillsSeed:
    """Create three completed Skills, one per state of the completed Skill page.

    Each one lives in the same Goal: a full evolution with review practice, a Skill
    completed directly by its diagnostic, and a partial or unknown starting point.
    """
    activities_by_id = {activity.id: activity for activity in activities}
    records = _CompletedRecords()

    # Evolution: five Competencies mastered over five weeks, then reviewed twice.
    evolution_started_at = datetime(2026, 2, 2, 12, tzinfo=UTC)
    evolution_completed_at = datetime(2026, 3, 10, 21, tzinfo=UTC)
    evolution_plans = tuple(
        _CompletedCompetencyPlan(
            competency_id=competency_id,
            initial_progress=Decimal(initial),
            final_progress=Decimal(final),
            mastered_at=mastered_at,
        )
        for competency_id, initial, final, mastered_at in (
            (
                '01SHF000000000000000000310',
                60,
                100,
                datetime(2026, 2, 9, 22, tzinfo=UTC),
            ),
            (
                '01SHF000000000000000000311',
                45,
                96,
                datetime(2026, 2, 17, 22, tzinfo=UTC),
            ),
            (
                '01SHF000000000000000000312',
                30,
                92,
                datetime(2026, 2, 26, 22, tzinfo=UTC),
            ),
            (
                '01SHF000000000000000000313',
                20,
                90,
                datetime(2026, 3, 4, 22, tzinfo=UTC),
            ),
            ('01SHF000000000000000000314', 10, 88, evolution_completed_at),
        )
    )
    for index, activity_id in enumerate(logic_diagnostic_activity_ids):
        records.add(
            skill_experience_id=SEED_COMPLETED_EVOLUTION_EXPERIENCE_ID,
            activity=activities_by_id[activity_id],
            kind=ActivityAttemptKind.DIAGNOSTIC,
            submitted_at=evolution_started_at + timedelta(minutes=2 + index * 2),
            diagnostic_run_id='seed-completed-evolution-diagnostic',
        )
    records.add_learning_path(
        skill_experience_id=SEED_COMPLETED_EVOLUTION_EXPERIENCE_ID,
        activities=activities,
        plans=evolution_plans,
        started_at=evolution_started_at + timedelta(hours=1),
    )
    review_activity = next(
        activity
        for activity in activities
        if activity.competency_id == '01SHF000000000000000000312'
        and activity.activity_type is ActivityType.LEARNING
        and _is_choice_activity(activity)
        and len(activity.questions) > 1
    )
    for submitted_at, incorrect_question_keys in (
        (datetime(2026, 3, 14, 13, tzinfo=UTC), frozenset[str]()),
        (
            datetime(2026, 3, 18, 13, tzinfo=UTC),
            frozenset({review_activity.questions[0].key}),
        ),
    ):
        records.add(
            skill_experience_id=SEED_COMPLETED_EVOLUTION_EXPERIENCE_ID,
            activity=review_activity,
            kind=ActivityAttemptKind.REVIEW,
            submitted_at=submitted_at,
            incorrect_question_keys=incorrect_question_keys,
        )

    # Completed by the diagnostic: the start equals the end and no learning happened.
    diagnostic_started_at = datetime(2026, 3, 2, 13, tzinfo=UTC)
    diagnostic_completed_at = diagnostic_started_at + timedelta(minutes=25)
    diagnostic_plans = (
        _CompletedCompetencyPlan(
            competency_id=SEED_ADAPTIVE_COMPETENCY_ID,
            initial_progress=Decimal('94'),
            final_progress=Decimal('94'),
            mastered_at=diagnostic_completed_at,
        ),
    )
    for index, activity_id in enumerate(SEED_ADAPTIVE_ACTIVITY_IDS[:3]):
        records.add(
            skill_experience_id=SEED_COMPLETED_DIAGNOSTIC_EXPERIENCE_ID,
            activity=activities_by_id[activity_id],
            kind=ActivityAttemptKind.DIAGNOSTIC,
            submitted_at=diagnostic_started_at + timedelta(minutes=5 + index * 8),
            diagnostic_run_id='seed-completed-by-diagnostic',
        )

    # Partial starting point: one Competency was only partly diagnosed and the
    # other one had no starting estimate at all.
    partial_started_at = datetime(2026, 2, 16, 12, tzinfo=UTC)
    partial_completed_at = datetime(2026, 3, 6, 20, tzinfo=UTC)
    partial_plans = (
        _CompletedCompetencyPlan(
            competency_id=SEED_ADAPTIVE_LAB_CONDITIONS_COMPETENCY_ID,
            initial_progress=Decimal('40'),
            final_progress=Decimal('95'),
            mastered_at=datetime(2026, 2, 27, 21, tzinfo=UTC),
            initial_difficulties=(
                LearningActivityDifficulty.EASY,
                LearningActivityDifficulty.MEDIUM,
            ),
        ),
        _CompletedCompetencyPlan(
            competency_id=SEED_ADAPTIVE_LAB_PRIORITY_COMPETENCY_ID,
            initial_progress=None,
            final_progress=Decimal('90'),
            mastered_at=partial_completed_at,
            initial_difficulties=(),
        ),
    )
    for index, activity_id in enumerate(SEED_ADAPTIVE_LAB_CONDITIONS_ACTIVITY_IDS[:2]):
        records.add(
            skill_experience_id=SEED_COMPLETED_PARTIAL_EXPERIENCE_ID,
            activity=activities_by_id[activity_id],
            kind=ActivityAttemptKind.DIAGNOSTIC,
            submitted_at=partial_started_at + timedelta(minutes=3 + index * 4),
            diagnostic_run_id='seed-completed-partial-diagnostic',
        )
    records.add_learning_path(
        skill_experience_id=SEED_COMPLETED_PARTIAL_EXPERIENCE_ID,
        activities=activities,
        plans=partial_plans,
        started_at=partial_started_at + timedelta(hours=1),
    )

    scenarios = (
        (
            SEED_COMPLETED_EVOLUTION_EXPERIENCE_ID,
            LOGIC_SKILL_ID,
            'Comparar o ponto de partida com a evolução e praticar revisões.',
            evolution_plans,
            evolution_started_at,
            evolution_completed_at,
            'seed-completed-evolution-diagnostic',
            100,
        ),
        (
            SEED_COMPLETED_DIAGNOSTIC_EXPERIENCE_ID,
            SEED_ADAPTIVE_SKILL_ID,
            'Ver uma Habilidade concluída diretamente pelo diagnóstico.',
            diagnostic_plans,
            diagnostic_started_at,
            diagnostic_completed_at,
            'seed-completed-by-diagnostic',
            110,
        ),
        (
            SEED_COMPLETED_PARTIAL_EXPERIENCE_ID,
            SEED_ADAPTIVE_LAB_SKILL_ID,
            'Ver um resumo com ponto de partida parcial e desconhecido.',
            partial_plans,
            partial_started_at,
            partial_completed_at,
            'seed-completed-partial-diagnostic',
            120,
        ),
    )
    return _CompletedSkillsSeed(
        goal=Goal(
            id=SEED_COMPLETED_GOAL_ID,
            account_id=SEED_ACCOUNT_ID,
            title='Habilidades concluídas',
            description=(
                'Confira o resumo final de Habilidades concluídas em três situações.'
            ),
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
        ),
        skill_experiences=tuple(
            SkillExperience(
                id=experience_id,
                goal_id=SEED_COMPLETED_GOAL_ID,
                skill_id=skill_id,
                inclusion_reason=reason,
                status=SkillExperienceStatus.COMPLETED,
                created_at=started_at,
                updated_at=completed_at,
                started_at=started_at,
                completed_at=completed_at,
                completion_summary=_completion_summary(
                    plans=plans,
                    concepts=concepts,
                    started_at=started_at,
                    completed_at=completed_at,
                ),
                diagnostic_run_id=diagnostic_run_id,
            )
            for (
                experience_id,
                skill_id,
                reason,
                plans,
                started_at,
                completed_at,
                diagnostic_run_id,
                _,
            ) in scenarios
        ),
        competency_progresses=tuple(
            progress
            for (experience_id, _, _, plans, started_at, _, _, first_id) in scenarios
            for progress in _completed_progresses(
                skill_experience_id=experience_id,
                plans=plans,
                first_id=first_id,
                started_at=started_at,
            )
        ),
        activity_attempts=tuple(records.attempts),
        activity_evaluations=tuple(records.evaluations),
    )


# Days before the seed's local "today" on which the student practiced. Runs
# break and restart: an older 32-day run is the record and earns Consistência
# III, gaps of one or more missed days follow, and the current 12-day run ends
# yesterday so today still shows as pending (RP-05, RP-06). Every offset stays
# inside the overview's 12-week XP window.
_SEED_RECORD_RUN_OFFSETS = tuple(range(77, 45, -1))
_SEED_SCATTERED_PRACTICE_OFFSETS = (43, 40, 39, 34, 30, 28, 25, 22, 20, 19)
_SEED_CURRENT_RUN_OFFSETS = tuple(range(12, 0, -1))
# Each recent Activity is first answered partially and retried in full a few
# evaluations later, so both answers earn XP and the XP spreads across weeks.
_SEED_FIRST_ATTEMPT_SCORES = tuple(
    Decimal(score) for score in ('60', '80', '50', '90', '70')
)
_SEED_RETRY_LAG = 4
_SEED_RECOGNITION_DELAY = timedelta(minutes=1)
_SEED_MAXIMUM_ACTIVITY_XP = {
    ActivityDifficulty.EASY: 10,
    ActivityDifficulty.MEDIUM: 20,
    ActivityDifficulty.HARD: 30,
}
_SEED_MILESTONE_SOURCES = {
    MilestoneKind.DIAGNOSIS: XpSource.DIAGNOSIS,
    MilestoneKind.COMPETENCY_MASTERY: XpSource.COMPETENCY_MASTERY,
    MilestoneKind.SKILL_COMPLETION: XpSource.SKILL_COMPLETION,
}
_SEED_ACHIEVEMENT_MILESTONES = {
    AchievementCriterionKind.DIAGNOSTICS_COMPLETED: MilestoneKind.DIAGNOSIS,
    AchievementCriterionKind.COMPETENCIES_MASTERED: MilestoneKind.COMPETENCY_MASTERY,
    AchievementCriterionKind.SKILLS_COMPLETED: MilestoneKind.SKILL_COMPLETION,
}


def _seed_gamification_id(kind: str, index: int) -> str:
    return f'01SHFG{kind}{index:019d}'


@structure
class _SeedActivityFact:
    occurred_at: datetime
    attempt_id: str
    activity: Activity
    score: Decimal
    goal_id: str
    skill_experience_id: str


@structure
class _SeedMilestoneFact:
    occurred_at: datetime
    kind: MilestoneKind
    subject_id: str
    label: str
    fact_id: str
    diagnosed_competencies: int = 0


type _SeedGamificationFact = _SeedActivityFact | _SeedMilestoneFact


class _GamificationLedger:
    """Replay seeded Learning facts through the Gamification recognition rules.

    The facts arrive in chronological order and follow the same path as the
    practice-day, Activity XP, milestone and XP cascade use cases, so the
    seeded level, XP history, achievements and streak are the ones the
    application itself would have produced from those facts.
    """

    def __init__(
        self, *, account_id: str, time_zone: str, created_at: datetime
    ) -> None:
        self._account_id: str = account_id
        self._time_zone: str = time_zone
        self.profile: GamificationProfile = GamificationProfile.create(
            id=_seed_gamification_id('P', 1),
            account_id=account_id,
            created_at=created_at,
        )
        self.practice_days: list[PracticeDay] = []
        self.earned_achievements: list[EarnedAchievement] = []
        self.xp_grants: list[XpGrant] = []
        self.rewarded_milestones: list[RewardedMilestone] = []
        self.activity_xp_recognitions: list[ActivityXpRecognition] = []
        self.activity_xp_balances: dict[str, ActivityXpBalance] = {}

    def recognize(self, fact: _SeedGamificationFact) -> None:
        if isinstance(fact, _SeedActivityFact):
            self._recognize_activity(fact)
            return
        self._recognize_milestone(fact)

    def finish(self, now: datetime) -> None:
        """Store the streak as read at the seed's own instant."""
        today = now.astimezone(ZoneInfo(self._time_zone)).date()
        self.profile.update_streak(self._streak(today), updated_at=now)

    def _recognize_activity(self, fact: _SeedActivityFact) -> None:
        self._practice(fact.occurred_at)

        recognized_at = fact.occurred_at + _SEED_RECOGNITION_DELAY
        balance = self.activity_xp_balances.get(fact.activity.id)
        if balance is None:
            balance = ActivityXpBalance.create(
                id=_seed_gamification_id('B', len(self.activity_xp_balances) + 1),
                account_id=self._account_id,
                activity_id=fact.activity.id,
                maximum_xp=_SEED_MAXIMUM_ACTIVITY_XP[fact.activity.difficulty],
                created_at=recognized_at,
            )
            self.activity_xp_balances[fact.activity.id] = balance
        additional = balance.recognize_score(fact.score, recognized_at=recognized_at)
        grant_id = self._next_grant_id() if additional else None
        self.activity_xp_recognitions.append(
            ActivityXpRecognition.create(
                id=_seed_gamification_id('R', len(self.activity_xp_recognitions) + 1),
                account_id=self._account_id,
                activity_id=fact.activity.id,
                attempt_id=fact.attempt_id,
                granted_xp=additional,
                xp_grant_id=grant_id,
                occurred_at=fact.occurred_at,
                recognized_at=recognized_at,
            )
        )
        if grant_id is None:
            return

        self._grant(
            grant_id,
            additional,
            XpOrigin(
                source=XpSource.ACTIVITY,
                reference_id=fact.activity.id,
                label=fact.activity.title,
                goal_id=fact.goal_id,
                skill_experience_id=fact.skill_experience_id,
            ),
            fact.attempt_id,
            occurred_at=fact.occurred_at,
            granted_at=recognized_at,
        )

    def _recognize_milestone(self, fact: _SeedMilestoneFact) -> None:
        if any(
            milestone.kind is fact.kind and milestone.subject_id == fact.subject_id
            for milestone in self.rewarded_milestones
        ):
            return

        rewarded_at = fact.occurred_at + _SEED_RECOGNITION_DELAY
        grant_id = self._next_grant_id()
        self.rewarded_milestones.append(
            RewardedMilestone.create(
                id=_seed_gamification_id('M', len(self.rewarded_milestones) + 1),
                account_id=self._account_id,
                fact_id=fact.fact_id,
                kind=fact.kind,
                subject_id=fact.subject_id,
                xp_grant_id=grant_id,
                occurred_at=fact.occurred_at,
                rewarded_at=rewarded_at,
            )
        )
        self._grant(
            grant_id,
            RewardedMilestone.xp_for(
                fact.kind, diagnosed_competencies=fact.diagnosed_competencies
            ),
            XpOrigin(
                source=_SEED_MILESTONE_SOURCES[fact.kind],
                reference_id=fact.subject_id,
                label=fact.label,
            ),
            fact.fact_id,
            occurred_at=fact.occurred_at,
            granted_at=rewarded_at,
        )

    def _practice(self, practiced_at: datetime) -> None:
        recognized_at = practiced_at + _SEED_RECOGNITION_DELAY
        practice_day = PracticeDay.create(
            id=_seed_gamification_id('D', len(self.practice_days) + 1),
            account_id=self._account_id,
            time_zone=self._time_zone,
            practiced_at=practiced_at,
            recognized_at=recognized_at,
        )
        if any(
            day.practice_date == practice_day.practice_date
            for day in self.practice_days
        ):
            return

        self.practice_days.append(practice_day)
        self.profile.update_streak(
            self._streak(practice_day.practice_date), updated_at=recognized_at
        )

    def _streak(self, today: date) -> PracticeStreak:
        ordered = sorted(day.practice_date for day in self.practice_days)
        longest = run = 1
        for previous, following in pairwise(ordered):
            run = run + 1 if (following - previous).days == 1 else 1
            longest = max(longest, run)

        current = 0
        if ordered[-1] >= today - timedelta(days=1):
            current = 1
            while (
                current < len(ordered)
                and (ordered[-current] - ordered[-current - 1]).days == 1
            ):
                current += 1
        return PracticeStreak(
            current=current, longest=longest, latest_practice_date=ordered[-1]
        )

    def _next_grant_id(self) -> str:
        return _seed_gamification_id('X', len(self.xp_grants) + 1)

    def _grant(
        self,
        grant_id: str,
        amount: int,
        origin: XpOrigin,
        fact_id: str,
        *,
        occurred_at: datetime,
        granted_at: datetime,
    ) -> None:
        self.xp_grants.append(
            XpGrant.create(
                id=grant_id,
                account_id=self._account_id,
                fact_id=fact_id,
                amount=amount,
                origin=origin,
                occurred_at=occurred_at,
                granted_at=granted_at,
            )
        )
        self.profile.add_xp(amount, granted_at=granted_at)
        self._settle_achievements(occurred_at=occurred_at, granted_at=granted_at)

    def _settle_achievements(
        self, *, occurred_at: datetime, granted_at: datetime
    ) -> None:
        earned_ids = {earned.achievement_id for earned in self.earned_achievements}
        unlocked: list[tuple[Achievement, str]] = []
        for achievement in ACHIEVEMENT_CATALOG:
            if (
                not achievement.is_active
                or achievement.id in earned_ids
                or not self._is_satisfied(achievement)
            ):
                continue
            earned = EarnedAchievement.create(
                id=_seed_gamification_id('A', len(self.earned_achievements) + 1),
                account_id=self._account_id,
                achievement_id=achievement.id,
                achievement_name=achievement.name,
                criterion=achievement.criterion,
                xp_reward=achievement.xp_reward,
                achieved_at=occurred_at,
                granted_at=granted_at,
            )
            self.earned_achievements.append(earned)
            unlocked.append((achievement, earned.id))

        for achievement, earned_id in unlocked:
            self._grant(
                self._next_grant_id(),
                achievement.xp_reward,
                XpOrigin(
                    source=XpSource.ACHIEVEMENT,
                    reference_id=achievement.id,
                    label=achievement.name,
                ),
                earned_id,
                occurred_at=granted_at,
                granted_at=granted_at,
            )

    def _is_satisfied(self, achievement: Achievement) -> bool:
        kind = achievement.criterion.kind
        target = achievement.criterion.target
        if kind is AchievementCriterionKind.LEVEL:
            return self.profile.level >= target
        if kind is AchievementCriterionKind.LONGEST_STREAK:
            return self.profile.streak.longest >= target
        milestone_kind = _SEED_ACHIEVEMENT_MILESTONES.get(kind)
        if milestone_kind is None:
            return False
        rewarded = sum(
            1
            for milestone in self.rewarded_milestones
            if milestone.kind is milestone_kind
        )
        return rewarded >= target


def _historical_gamification_facts(
    seed: DevelopmentSeed,
) -> list[_SeedGamificationFact]:
    """The Gamification facts the seeded Learning history already implies.

    Every evaluated learning or review attempt earns Activity XP on its own
    practice day, and each diagnosed Skill, mastered Competency and completed
    Skill earns its milestone, dated when the seeded record says it happened.
    """
    skills = {skill.id: skill for skill in seed.skills}
    competencies = {competency.id: competency for competency in seed.competencies}
    activities = {activity.id: activity for activity in seed.activities}
    experiences = {experience.id: experience for experience in seed.skill_experiences}
    scores = {
        evaluation.attempt_id: evaluation.score
        for evaluation in seed.activity_evaluations
        if evaluation.score is not None
    }

    facts: list[_SeedGamificationFact] = []
    for attempt in seed.activity_attempts:
        experience = experiences.get(attempt.skill_experience_id)
        activity = activities.get(attempt.activity_id)
        score = scores.get(attempt.id)
        if (
            attempt.kind is ActivityAttemptKind.DIAGNOSTIC
            or experience is None
            or activity is None
            or score is None
        ):
            continue
        facts.append(
            _SeedActivityFact(
                occurred_at=attempt.submitted_at,
                attempt_id=attempt.id,
                activity=activity,
                score=score,
                goal_id=experience.goal_id,
                skill_experience_id=experience.id,
            )
        )

    for experience in seed.skill_experiences:
        skill = skills.get(experience.skill_id)
        diagnosed_at = max(
            (
                attempt.submitted_at
                for attempt in seed.activity_attempts
                if attempt.skill_experience_id == experience.id
                and attempt.kind is ActivityAttemptKind.DIAGNOSTIC
            ),
            default=None,
        )
        diagnosed_competencies = sum(
            1
            for competency in seed.competencies
            if competency.skill_id == experience.skill_id
        )
        if (
            skill is None
            or experience.diagnostic_run_id is None
            or diagnosed_at is None
            or not diagnosed_competencies
        ):
            continue
        facts.append(
            _SeedMilestoneFact(
                occurred_at=diagnosed_at,
                kind=MilestoneKind.DIAGNOSIS,
                subject_id=skill.id,
                label=skill.name,
                fact_id=experience.id,
                diagnosed_competencies=diagnosed_competencies,
            )
        )

    for progress in seed.competency_progresses:
        competency = competencies.get(progress.competency_id)
        if (
            progress.status is not CompetencyProgressStatus.MASTERED
            or progress.mastered_at is None
            or competency is None
        ):
            continue
        facts.append(
            _SeedMilestoneFact(
                occurred_at=progress.mastered_at,
                kind=MilestoneKind.COMPETENCY_MASTERY,
                subject_id=competency.id,
                label=competency.name,
                fact_id=progress.skill_experience_id,
            )
        )

    for experience in seed.skill_experiences:
        skill = skills.get(experience.skill_id)
        if (
            experience.status is not SkillExperienceStatus.COMPLETED
            or experience.completed_at is None
            or skill is None
        ):
            continue
        facts.append(
            _SeedMilestoneFact(
                occurred_at=experience.completed_at,
                kind=MilestoneKind.SKILL_COMPLETION,
                subject_id=skill.id,
                label=skill.name,
                fact_id=experience.id,
            )
        )
    return facts


def _recent_gamification_facts(
    seed: DevelopmentSeed, *, time_zone: str, now: datetime
) -> list[_SeedGamificationFact]:
    """Recent practice in the Skills being learned, relative to the seed's "today".

    These evaluations exist only on the Gamification side: their attempt ids
    are Gamification seed ids with no Learning attempt behind them, which
    keeps the seeded Learning pages unchanged.
    """
    zone = ZoneInfo(time_zone)
    today = now.astimezone(zone).date()
    skill_by_competency = {
        competency.id: competency.skill_id for competency in seed.competencies
    }
    attempted_activity_ids = {attempt.activity_id for attempt in seed.activity_attempts}
    pools = tuple(
        tuple(
            (experience, activity)
            for activity in seed.activities
            if skill_by_competency.get(activity.competency_id) == experience.skill_id
            and activity.activity_type is ActivityType.LEARNING
            and activity.id not in attempted_activity_ids
        )
        for experience in seed.skill_experiences
        if experience.status is SkillExperienceStatus.LEARNING
    )
    # Alternate between the Skills so the XP history mixes their Activities.
    pool = tuple(
        item
        for round_items in zip_longest(*pools)
        for item in round_items
        if item is not None
    )
    evaluations: list[tuple[SkillExperience, Activity, Decimal]] = []
    for index, (experience, activity) in enumerate(pool):
        evaluations.append(
            (
                experience,
                activity,
                _SEED_FIRST_ATTEMPT_SCORES[index % len(_SEED_FIRST_ATTEMPT_SCORES)],
            )
        )
        if index >= _SEED_RETRY_LAG:
            retried_experience, retried_activity = pool[index - _SEED_RETRY_LAG]
            evaluations.append((retried_experience, retried_activity, Decimal('100')))
    evaluations.extend(
        (experience, activity, Decimal('100'))
        for experience, activity in pool[-_SEED_RETRY_LAG:]
    )

    offsets = sorted(
        (
            *_SEED_RECORD_RUN_OFFSETS,
            *_SEED_SCATTERED_PRACTICE_OFFSETS,
            *_SEED_CURRENT_RUN_OFFSETS,
        ),
        reverse=True,
    )
    # Every practice day evaluates at least one Activity; the remaining
    # evaluations are spread evenly over the days.
    extra = max(0, len(evaluations) - len(offsets))
    facts: list[_SeedGamificationFact] = []
    for day_index, offset in enumerate(offsets):
        evening = datetime.combine(
            today - timedelta(days=offset), time(19), tzinfo=zone
        ).astimezone(UTC)
        per_day = 1 + (
            (day_index + 1) * extra // len(offsets) - day_index * extra // len(offsets)
        )
        for slot in range(per_day):
            index = len(facts)
            experience, activity, score = evaluations[index % len(evaluations)]
            facts.append(
                _SeedActivityFact(
                    occurred_at=evening + timedelta(minutes=12 * slot),
                    attempt_id=_seed_gamification_id('T', index + 1),
                    activity=activity,
                    score=score,
                    goal_id=experience.goal_id,
                    skill_experience_id=experience.id,
                )
            )
    return facts


def _with_gamification_seed(
    seed: DevelopmentSeed, *, account_id: str, time_zone: str, now: datetime
) -> DevelopmentSeed:
    facts = sorted(
        (
            *_historical_gamification_facts(seed),
            *_recent_gamification_facts(seed, time_zone=time_zone, now=now),
        ),
        key=lambda fact: fact.occurred_at,
    )
    ledger = _GamificationLedger(
        account_id=account_id,
        time_zone=time_zone,
        created_at=min(SEED_CREATED_AT, facts[0].occurred_at),
    )
    for fact in facts:
        ledger.recognize(fact)
    ledger.finish(now)

    return replace(
        seed,
        gamification_profiles=(ledger.profile,),
        practice_days=tuple(ledger.practice_days),
        earned_achievements=tuple(ledger.earned_achievements),
        xp_grants=tuple(ledger.xp_grants),
        rewarded_milestones=tuple(ledger.rewarded_milestones),
        activity_xp_balances=tuple(ledger.activity_xp_balances.values()),
        activity_xp_recognitions=tuple(ledger.activity_xp_recognitions),
    )


def build_development_seed(now: datetime | None = None) -> DevelopmentSeed:
    logic_curriculum = build_logic_programming_seed()
    logic_attempts, logic_evaluations = _build_logic_learning_records(logic_curriculum)
    account = AccountFaker.fake(
        id=SEED_ACCOUNT_ID,
        display_name='Pessoa Estudante',
        email='student.seed@shifu.com',
        password_hash=Argon2idHashProvider().hash(SEED_ACCOUNT_PASSWORD),
        access_version=1,
        time_zone=SEED_ACCOUNT_TIME_ZONE,
        created_at=SEED_CREATED_AT,
        updated_at=SEED_CREATED_AT,
        confirmed_at=SEED_CREATED_AT,
    )

    skills = (
        logic_curriculum.skill,
        SkillFaker.fake(
            id=SEED_SKILL_PYTHON_ID,
            name='Python essencial',
            description='Sintaxe e estruturas básicas para criar programas em Python.',
        ),
        Skill(
            id=SEED_ADAPTIVE_SKILL_ID,
            name='Decisões em algoritmos',
            description='Prática de condições com diagnóstico e evidência por Conceito.',
        ),
        Skill(
            id=SEED_ADAPTIVE_LAB_SKILL_ID,
            name='Laboratório de decisões adaptativas',
            description='Explore diagnóstico, pré-requisitos, cobertura, domínio e regressão em duas Competências.',
        ),
        Skill(
            id=SEED_GRAPH_DATA_STRUCTURES_SKILL_ID,
            name='Estruturas de dados',
            description='Organize coleções para consultar e transformar informações.',
        ),
        Skill(
            id=SEED_GRAPH_SEARCH_SKILL_ID,
            name='Algoritmos de busca',
            description='Encontre elementos e compare estratégias de busca.',
        ),
        Skill(
            id=SEED_GRAPH_DATA_MODELING_SKILL_ID,
            name='Modelagem de dados',
            description='Estruture informações para aplicações persistentes.',
        ),
        Skill(
            id=SEED_GRAPH_APIS_SKILL_ID,
            name='APIs web',
            description='Conecte dados e regras por interfaces HTTP.',
        ),
        Skill(
            id=SEED_GRAPH_TESTING_SKILL_ID,
            name='Testes automatizados',
            description='Verifique o comportamento de programas com testes.',
        ),
        Skill(
            id=SEED_GRAPH_PROJECT_SKILL_ID,
            name='Projeto integrador',
            description='Combine fundamentos, dados, APIs e testes em uma aplicação.',
        ),
        Skill(
            id=SEED_GRAPH_JAVASCRIPT_SKILL_ID,
            name='JavaScript essencial',
            description='Use JavaScript para construir comportamento em aplicações web.',
        ),
        Skill(
            id=SEED_GRAPH_HTML_CSS_SKILL_ID,
            name='HTML e CSS',
            description='Estruture páginas e defina sua apresentação visual.',
        ),
        Skill(
            id=SEED_GRAPH_REACT_SKILL_ID,
            name='React',
            description='Construa interfaces com componentes e estado.',
        ),
    )
    skill_foundations = (
        SkillFoundation(
            skill_id=SEED_SKILL_PYTHON_ID,
            foundation_skill_id=SEED_SKILL_LOGIC_ID,
        ),
        SkillFoundation(
            skill_id=SEED_ADAPTIVE_SKILL_ID,
            foundation_skill_id=SEED_SKILL_LOGIC_ID,
        ),
        SkillFoundation(
            skill_id=SEED_GRAPH_DATA_STRUCTURES_SKILL_ID,
            foundation_skill_id=SEED_SKILL_LOGIC_ID,
        ),
        SkillFoundation(
            skill_id=SEED_ADAPTIVE_LAB_SKILL_ID,
            foundation_skill_id=SEED_ADAPTIVE_SKILL_ID,
        ),
        SkillFoundation(
            skill_id=SEED_GRAPH_SEARCH_SKILL_ID,
            foundation_skill_id=SEED_GRAPH_DATA_STRUCTURES_SKILL_ID,
        ),
        SkillFoundation(
            skill_id=SEED_GRAPH_DATA_MODELING_SKILL_ID,
            foundation_skill_id=SEED_SKILL_PYTHON_ID,
        ),
        SkillFoundation(
            skill_id=SEED_GRAPH_APIS_SKILL_ID,
            foundation_skill_id=SEED_SKILL_PYTHON_ID,
        ),
        SkillFoundation(
            skill_id=SEED_GRAPH_APIS_SKILL_ID,
            foundation_skill_id=SEED_GRAPH_DATA_MODELING_SKILL_ID,
        ),
        SkillFoundation(
            skill_id=SEED_GRAPH_JAVASCRIPT_SKILL_ID,
            foundation_skill_id=SEED_SKILL_LOGIC_ID,
        ),
        SkillFoundation(
            skill_id=SEED_GRAPH_REACT_SKILL_ID,
            foundation_skill_id=SEED_GRAPH_JAVASCRIPT_SKILL_ID,
        ),
        SkillFoundation(
            skill_id=SEED_GRAPH_REACT_SKILL_ID,
            foundation_skill_id=SEED_GRAPH_HTML_CSS_SKILL_ID,
        ),
        SkillFoundation(
            skill_id=SEED_GRAPH_APIS_SKILL_ID,
            foundation_skill_id=SEED_GRAPH_JAVASCRIPT_SKILL_ID,
        ),
        SkillFoundation(
            skill_id=SEED_GRAPH_TESTING_SKILL_ID,
            foundation_skill_id=SEED_SKILL_PYTHON_ID,
        ),
        SkillFoundation(
            skill_id=SEED_GRAPH_PROJECT_SKILL_ID,
            foundation_skill_id=SEED_GRAPH_SEARCH_SKILL_ID,
        ),
        SkillFoundation(
            skill_id=SEED_GRAPH_PROJECT_SKILL_ID,
            foundation_skill_id=SEED_GRAPH_APIS_SKILL_ID,
        ),
        SkillFoundation(
            skill_id=SEED_GRAPH_PROJECT_SKILL_ID,
            foundation_skill_id=SEED_GRAPH_TESTING_SKILL_ID,
        ),
    )
    competencies = (
        CompetencyFaker.fake(
            id=SEED_COMPETENCY_VARIABLES_ID,
            skill_id=SEED_SKILL_LOGIC_ID,
            name='Variáveis e valores',
            description='Representar valores e atualizar seu estado.',
            position=1,
        ),
        CompetencyFaker.fake(
            id=SEED_COMPETENCY_CONDITIONS_ID,
            skill_id=SEED_SKILL_LOGIC_ID,
            name='Condições',
            description='Escolher caminhos diferentes durante a execução.',
            position=3,
        ),
        CompetencyFaker.fake(
            id=SEED_COMPETENCY_REPETITION_ID,
            skill_id=SEED_SKILL_LOGIC_ID,
            name='Estruturas de repetição',
            description='Repetir instruções com controle e previsibilidade.',
            position=2,
        ),
        CompetencyFaker.fake(
            id=SEED_COMPETENCY_FUNCTIONS_ID,
            skill_id=SEED_SKILL_PYTHON_ID,
            name='Funções',
            description='Organizar lógica reutilizável em funções Python.',
            position=1,
        ),
        Competency(
            id=SEED_ADAPTIVE_COMPETENCY_ID,
            skill_id=SEED_ADAPTIVE_SKILL_ID,
            name='Escolher caminhos',
            description='Aplicar condições para escolher o ramo de um algoritmo.',
            position=1,
        ),
        Competency(
            id=SEED_ADAPTIVE_LAB_CONDITIONS_COMPETENCY_ID,
            skill_id=SEED_ADAPTIVE_LAB_SKILL_ID,
            name='Interpretar condições',
            description='Comparar valores, aplicar limites e combinar requisitos.',
            position=1,
        ),
        Competency(
            id=SEED_ADAPTIVE_LAB_PRIORITY_COMPETENCY_ID,
            skill_id=SEED_ADAPTIVE_LAB_SKILL_ID,
            name='Resolver prioridades',
            description='Escolher regras especiais, prioridades e bloqueios.',
            position=2,
        ),
    )
    concepts = (
        Concept(
            id=SEED_ADAPTIVE_CONCEPT_ID,
            competency_id=SEED_ADAPTIVE_COMPETENCY_ID,
            name='Avaliar condições',
            description='Determinar o ramo executado por condições explícitas.',
            position=1,
            observation_criteria='A resposta identifica o ramo executado com base nas condições e prioridades declaradas.',
        ),
        Concept(
            id=SEED_ADAPTIVE_LAB_CONDITIONS_CONCEPT_ID,
            competency_id=SEED_ADAPTIVE_LAB_CONDITIONS_COMPETENCY_ID,
            name='Condições e limites',
            description='Avaliar comparações, limites inclusivos e requisitos combinados.',
            position=1,
            observation_criteria='A resposta identifica corretamente o resultado de uma condição explícita.',
        ),
        Concept(
            id=SEED_ADAPTIVE_LAB_BOOLEAN_CONCEPT_ID,
            competency_id=SEED_ADAPTIVE_LAB_CONDITIONS_COMPETENCY_ID,
            name='Combinação e negação',
            description='Aplicar E, OU e NÃO em regras com requisitos e impedimentos.',
            position=2,
            observation_criteria='A resposta avalia corretamente a combinação de condições e bloqueios.',
            prerequisite_ids=(SEED_ADAPTIVE_LAB_CONDITIONS_CONCEPT_ID,),
        ),
        Concept(
            id=SEED_ADAPTIVE_LAB_PRIORITY_CONCEPT_ID,
            competency_id=SEED_ADAPTIVE_LAB_PRIORITY_COMPETENCY_ID,
            name='Prioridades e exceções',
            description='Resolver regras concorrentes após interpretar suas condições.',
            position=1,
            observation_criteria='A resposta aplica a prioridade ou o impedimento declarado.',
            prerequisite_ids=(SEED_ADAPTIVE_LAB_BOOLEAN_CONCEPT_ID,),
        ),
    )
    materials = (
        MaterialFaker.fake(
            id=SEED_MATERIAL_LOGIC_ID,
            skill_id=SEED_SKILL_LOGIC_ID,
            title='Introdução aos algoritmos',
            content='Um algoritmo descreve passos finitos para resolver um problema.',
        ),
        MaterialFaker.fake(
            id=SEED_MATERIAL_PYTHON_ID,
            skill_id=SEED_SKILL_PYTHON_ID,
            title='Primeiros passos com Python',
            content='Python permite expressar soluções com uma sintaxe direta e legível.',
        ),
        MaterialFaker.fake(
            id=SEED_MATERIAL_REPETITION_INTRO_ID,
            skill_id=SEED_SKILL_LOGIC_ID,
            title='Por que repetir instruções?',
            content=(
                'Estruturas de repetição automatizam passos que seguem um padrão.\n'
                'Em vez de escrever a mesma instrução várias vezes, você descreve o\n'
                'passo uma vez e diz quantas vezes ele deve acontecer.\n'
                '\n'
                'Repetir à mão funciona para três itens e falha para mil. O laço\n'
                'mantém o programa legível mesmo quando os dados crescem.\n'
                '\n'
                '```python\n'
                'for numero in [1, 2, 3]:\n'
                '    print(numero)\n'
                '```\n'
                '\n'
                'O bloco acima percorre a lista e executa `print` uma vez para cada\n'
                'elemento.'
            ),
            material_type=MaterialType.THEORY,
        ),
        MaterialFaker.fake(
            id=SEED_MATERIAL_REPETITION_FOR_ID,
            skill_id=SEED_SKILL_LOGIC_ID,
            title='Repetição com for',
            content=(
                'O laço `for` percorre uma sequência de valores de forma previsível.\n'
                'Ele pede à sequência o próximo item até que não exista mais nenhum.\n'
                '\n'
                '```python\n'
                'total = 0\n'
                'for valor in [10, 20, 30]:\n'
                '    total = total + valor\n'
                '```\n'
                '\n'
                'Como o número de passos vem da própria sequência, o laço termina\n'
                'sozinho.'
            ),
            material_type=MaterialType.REFERENCE,
        ),
        Material(
            id=SEED_ADAPTIVE_MATERIAL_ID,
            skill_id=SEED_ADAPTIVE_SKILL_ID,
            title='Como avaliar uma condição',
            content='Leia a regra e seus limites; verifique cada condição e, quando houver exceções, aplique a prioridade declarada antes de escolher o ramo.',
            material_type=MaterialType.THEORY,
            concept_ids=(SEED_ADAPTIVE_CONCEPT_ID,),
        ),
        Material(
            id=SEED_ADAPTIVE_LAB_CONDITIONS_MATERIAL_ID,
            skill_id=SEED_ADAPTIVE_LAB_SKILL_ID,
            title='Condições, limites e combinações',
            content=(
                'Uma condição compara valores e produz `True` ou `False`. Para decidir '
                'qual resultado será produzido, observe o operador: `==` verifica se '
                'dois valores são iguais; `!=` verifica se são diferentes; `<` e `>` '
                'comparam valores sem incluir o limite; `<=` e `>=` também incluem '
                'a igualdade.\n\n'
                'Por exemplo, se a idade mínima é 18, `idade >= idade_minima` aceita '
                '18 e qualquer valor maior. Já `idade > idade_minima` só aceita valores '
                'acima de 18. A diferença aparece exatamente no limite.\n\n'
                '```python\n'
                'idade = 18\n'
                'idade_minima = 18\n'
                'pode_entrar = idade >= idade_minima\n'
                'print(pode_entrar)\n'
                '```\n\n'
                'Esse código imprime `True`, porque os dois valores são iguais e o '
                'operador `>=` inclui a igualdade. Se a regra exigisse uma idade '
                'estritamente maior que 18, o operador seria `>`.\n\n'
                'O mesmo raciocínio vale para faixas. Para aceitar valores entre 10 e '
                '20, incluindo as duas pontas, compare cada limite: o valor precisa ser '
                'maior ou igual a 10 e menor ou igual a 20. Com `and`, as duas '
                'comparações precisam ser verdadeiras.\n\n'
                '```python\n'
                'valor = 20\n'
                'dentro_da_faixa = valor >= 10 and valor <= 20\n'
                'print(dentro_da_faixa)\n'
                '```\n\n'
                'O resultado é `True`: 20 está no limite superior e a condição o inclui. '
                'Com 21, a segunda comparação seria falsa e o resultado seria `False`. '
                'Se o limite superior não fosse inclusivo, use `< 20` no lugar de '
                '`<= 20`.\n\n'
                'Ao analisar uma regra, substitua cada variável pelo valor recebido, '
                'resolva cada comparação e só então combine os resultados. Confira '
                'especialmente o valor imediatamente abaixo do limite, o próprio limite '
                'e o valor imediatamente acima dele.'
            ),
            material_type=MaterialType.THEORY,
            concept_ids=(SEED_ADAPTIVE_LAB_CONDITIONS_CONCEPT_ID,),
        ),
        Material(
            id=SEED_ADAPTIVE_LAB_BOOLEAN_MATERIAL_ID,
            skill_id=SEED_ADAPTIVE_LAB_SKILL_ID,
            title='Como combinar condições',
            content='Na regra E, todos os requisitos precisam valer. Na regra OU, basta uma alternativa. Na regra NÃO, a condição negada impede o resultado mesmo quando há outros requisitos satisfeitos.',
            material_type=MaterialType.THEORY,
            concept_ids=(SEED_ADAPTIVE_LAB_BOOLEAN_CONCEPT_ID,),
        ),
        Material(
            id=SEED_ADAPTIVE_LAB_PRIORITY_MATERIAL_ID,
            skill_id=SEED_ADAPTIVE_LAB_SKILL_ID,
            title='Prioridades, exceções e bloqueios',
            content='Primeiro identifique as condições de cada regra. Depois aplique a ordem de prioridade declarada: uma exceção substitui a regra comum, mas um bloqueio explícito pode impedir até a exceção.',
            material_type=MaterialType.THEORY,
            concept_ids=(SEED_ADAPTIVE_LAB_PRIORITY_CONCEPT_ID,),
        ),
    )
    activities = (
        ActivityFaker.fake(
            id=SEED_ACTIVITY_VARIABLES_ID,
            competency_id=SEED_COMPETENCY_VARIABLES_ID,
            title='Nomeie os valores do algoritmo',
            objective='Reconhecer o papel de uma variável em um algoritmo.',
            difficulty=ActivityDifficulty.HARD,
        ),
        ActivityFaker.fake(
            id=SEED_ACTIVITY_CONDITIONS_ID,
            competency_id=SEED_COMPETENCY_CONDITIONS_ID,
            title='Escolha o caminho correto',
            objective='Identificar quando uma condição deve ser aplicada.',
            difficulty=ActivityDifficulty.HARD,
        ),
        ActivityFaker.fake(
            id=SEED_ACTIVITY_FUNCTIONS_ID,
            competency_id=SEED_COMPETENCY_FUNCTIONS_ID,
            title='Extraia uma função',
            objective='Reconhecer uma oportunidade de reutilizar lógica em Python.',
        ),
        ActivityFaker.fake(
            id=SEED_ACTIVITY_REPETITION_EASY_ID,
            competency_id=SEED_COMPETENCY_REPETITION_ID,
            title='Repita os passos básicos',
            objective='Identificar quando uma repetição simples resolve um problema.',
            difficulty=ActivityDifficulty.EASY,
        ),
        ActivityFaker.fake(
            id=SEED_ACTIVITY_REPETITION_MEDIUM_ID,
            competency_id=SEED_COMPETENCY_REPETITION_ID,
            title='Controle a condição de parada',
            objective='Escolher uma condição de parada para um laço.',
            difficulty=ActivityDifficulty.MEDIUM,
        ),
        ActivityFaker.fake(
            id=SEED_ACTIVITY_REPETITION_HARD_ID,
            competency_id=SEED_COMPETENCY_REPETITION_ID,
            title='Combine estruturas de repetição',
            objective='Resolver um problema usando estruturas de repetição.',
            difficulty=ActivityDifficulty.HARD,
        ),
        Activity.create(
            id=SEED_ACTIVITY_JAVASCRIPT_STDIN_ID,
            competency_id=SEED_COMPETENCY_REPETITION_ID,
            activity_type=ActivityType.LEARNING,
            difficulty=ActivityDifficulty.MEDIUM,
            title='Prática mista de JavaScript',
            objective='Praticar cálculos e processar uma entrada em um programa JavaScript.',
            questions=(
                SingleChoiceQuestion(
                    key='q1',
                    prompt='Quanto é 2 + 2?',
                    options=(
                        ChoiceOption(key='a', text='4', is_correct=True),
                        ChoiceOption(key='b', text='5', is_correct=False),
                    ),
                    correct_explanation='A soma de 2 e 2 é 4.',
                    incorrect_explanation='Some os dois valores.',
                ),
                SingleChoiceQuestion(
                    key='q2',
                    prompt='Quanto é 4 + 4?',
                    options=(
                        ChoiceOption(key='a', text='8', is_correct=True),
                        ChoiceOption(key='b', text='9', is_correct=False),
                    ),
                    correct_explanation='A soma de 4 e 4 é 8.',
                    incorrect_explanation='Some os dois valores.',
                ),
                JavascriptStdinQuestion(
                    key='q3',
                    prompt='Leia a entrada e mostre o resultado no terminal.',
                    initial_files=(
                        JavascriptInitialFile(
                            path='src/main.js', content='', editable=True
                        ),
                    ),
                    entrypoint='src/main.js',
                    fixed_dependencies=(),
                    permitted_commands=(
                        JavascriptPermittedCommand(
                            id='run-main',
                            executable='node',
                            arguments=('src/main.js',),
                        ),
                    ),
                    concept_criteria=(),
                ),
            ),
            evaluation_rule=EvaluationRule(
                parts=(
                    CorrectnessEvaluationPart(question_key='q1', weight_percentage=30),
                    CorrectnessEvaluationPart(question_key='q2', weight_percentage=30),
                    CodeRubricEvaluationPart(
                        question_key='q3',
                        weight_percentage=40,
                        criteria=(
                            CodeRubricCriterion(
                                key='correctness',
                                name='Correção',
                                description='Processa a entrada e apresenta a saída esperada.',
                                weight_percentage=100,
                                required=True,
                                fixed_comments=tuple(
                                    CodeRubricComment(
                                        id=f'seed-js-correctness-{level}',
                                        level=level,
                                        text=(
                                            'A solução ainda não processa a entrada corretamente.'
                                            if level < 100
                                            else 'A solução processa a entrada e apresenta a saída corretamente.'
                                        ),
                                    )
                                    for level in (0, 25, 50, 75, 100)
                                ),
                                inconclusive_comment=CodeInconclusiveComment(
                                    id='seed-js-correctness-inconclusive',
                                    text='Não foi possível avaliar a resposta; tente novamente.',
                                ),
                            ),
                        ),
                    ),
                )
            ),
        ),
        _translation_seed_activity(),
        _pair_matching_seed_activity(),
        _practical_preparation_seed_activity(),
        *_adaptive_activities(),
        *_adaptive_lab_activities(),
    )
    curriculum_sequences = (
        CurriculumSequence(
            competency_id=SEED_COMPETENCY_VARIABLES_ID,
            items=(
                MaterialSequenceItem(position=1, material_id=SEED_MATERIAL_LOGIC_ID),
                ActivitySequenceItem(
                    position=2, activity_id=SEED_ACTIVITY_VARIABLES_ID
                ),
            ),
        ),
        CurriculumSequence(
            competency_id=SEED_COMPETENCY_CONDITIONS_ID,
            items=(
                ActivitySequenceItem(
                    position=1, activity_id=SEED_ACTIVITY_CONDITIONS_ID
                ),
            ),
        ),
        CurriculumSequence(
            competency_id=SEED_COMPETENCY_REPETITION_ID,
            items=(
                MaterialSequenceItem(
                    position=1,
                    material_id=SEED_MATERIAL_REPETITION_INTRO_ID,
                ),
                ActivitySequenceItem(
                    position=2,
                    activity_id=SEED_ACTIVITY_REPETITION_EASY_ID,
                ),
                MaterialSequenceItem(
                    position=3,
                    material_id=SEED_MATERIAL_REPETITION_FOR_ID,
                ),
                ActivitySequenceItem(
                    position=4,
                    activity_id=SEED_ACTIVITY_REPETITION_MEDIUM_ID,
                ),
                ActivitySequenceItem(
                    position=5,
                    activity_id=SEED_ACTIVITY_REPETITION_HARD_ID,
                ),
                ActivitySequenceItem(
                    position=6,
                    activity_id=SEED_ACTIVITY_JAVASCRIPT_STDIN_ID,
                ),
            ),
        ),
        CurriculumSequence(
            competency_id=SEED_COMPETENCY_FUNCTIONS_ID,
            items=(
                MaterialSequenceItem(position=1, material_id=SEED_MATERIAL_PYTHON_ID),
                ActivitySequenceItem(
                    position=2, activity_id=SEED_ACTIVITY_FUNCTIONS_ID
                ),
            ),
        ),
        CurriculumSequence(
            competency_id=SEED_ADAPTIVE_COMPETENCY_ID,
            items=(
                MaterialSequenceItem(position=1, material_id=SEED_ADAPTIVE_MATERIAL_ID),
                *(
                    ActivitySequenceItem(position=position, activity_id=activity_id)
                    for position, activity_id in enumerate(
                        SEED_ADAPTIVE_ACTIVITY_IDS[3:], start=2
                    )
                ),
                ActivitySequenceItem(
                    position=len(SEED_ADAPTIVE_ACTIVITY_IDS[3:]) + 2,
                    activity_id=SEED_ACTIVITY_TRANSLATION_ID,
                ),
                ActivitySequenceItem(
                    position=len(SEED_ADAPTIVE_ACTIVITY_IDS[3:]) + 3,
                    activity_id=SEED_ACTIVITY_PAIR_MATCHING_ID,
                ),
                ActivitySequenceItem(
                    position=len(SEED_ADAPTIVE_ACTIVITY_IDS[3:]) + 4,
                    activity_id=SEED_ACTIVITY_PRACTICAL_PREPARATION_ID,
                ),
            ),
        ),
        CurriculumSequence(
            competency_id=SEED_ADAPTIVE_LAB_CONDITIONS_COMPETENCY_ID,
            items=(
                MaterialSequenceItem(
                    position=1, material_id=SEED_ADAPTIVE_LAB_CONDITIONS_MATERIAL_ID
                ),
                *(
                    ActivitySequenceItem(position=position, activity_id=activity_id)
                    for position, activity_id in enumerate(
                        SEED_ADAPTIVE_LAB_CONDITIONS_ACTIVITY_IDS[3:], start=2
                    )
                ),
                MaterialSequenceItem(
                    position=8, material_id=SEED_ADAPTIVE_LAB_BOOLEAN_MATERIAL_ID
                ),
                *(
                    ActivitySequenceItem(position=position, activity_id=activity_id)
                    for position, activity_id in enumerate(
                        SEED_ADAPTIVE_LAB_BOOLEAN_ACTIVITY_IDS[3:], start=9
                    )
                ),
            ),
        ),
        CurriculumSequence(
            competency_id=SEED_ADAPTIVE_LAB_PRIORITY_COMPETENCY_ID,
            items=(
                MaterialSequenceItem(
                    position=1, material_id=SEED_ADAPTIVE_LAB_PRIORITY_MATERIAL_ID
                ),
                *(
                    ActivitySequenceItem(position=position, activity_id=activity_id)
                    for position, activity_id in enumerate(
                        SEED_ADAPTIVE_LAB_PRIORITY_ACTIVITY_IDS[3:], start=2
                    )
                ),
            ),
        ),
    )

    goals = (
        GoalFaker.fake(
            id=SEED_GOAL_ID,
            account_id=SEED_ACCOUNT_ID,
            title='Aprender a programar',
            description='Construir uma base prática para resolver problemas com código.',
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
        ),
        Goal(
            id=SEED_ADAPTIVE_LAB_GOAL_ID,
            account_id=SEED_ACCOUNT_ID,
            title='Laboratório de progresso adaptativo',
            description='Comece pelo diagnóstico e acompanhe a evolução de duas Competências.',
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
        ),
        Goal(
            id=SEED_INITIAL_DIAGNOSTIC_GOAL_ID,
            account_id=SEED_ACCOUNT_ID,
            title='Testar diagnóstico inicial',
            description='Percurso limpo para testar o diagnóstico nas competências, conceitos e recomendações.',
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
        ),
        Goal(
            id=SEED_GRAPH_GOAL_ID,
            account_id=SEED_ACCOUNT_ID,
            title='Mapa de desenvolvimento de software',
            description='Explore uma trilha de programação com fundamentos, ramificações e caminhos que se encontram em um projeto.',
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
        ),
    )
    skill_experiences = (
        SkillExperience(
            id=SEED_LOGIC_EXPERIENCE_ID,
            goal_id=SEED_GOAL_ID,
            skill_id=SEED_SKILL_LOGIC_ID,
            inclusion_reason='Fundamento para todo o restante do percurso.',
            status=SkillExperienceStatus.LEARNING,
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT + timedelta(days=1),
            started_at=SEED_CREATED_AT,
            diagnostic_run_id='seed-logic-initial-diagnostic',
        ),
        SkillExperienceFaker.fake(
            id=SEED_PYTHON_EXPERIENCE_ID,
            goal_id=SEED_GOAL_ID,
            skill_id=SEED_SKILL_PYTHON_ID,
            inclusion_reason='Aplicar a lógica em uma linguagem prática.',
            status=SkillExperienceStatus.NOT_STARTED,
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
        ),
        SkillExperience(
            id=SEED_ADAPTIVE_LAB_EXPERIENCE_ID,
            goal_id=SEED_ADAPTIVE_LAB_GOAL_ID,
            skill_id=SEED_ADAPTIVE_LAB_SKILL_ID,
            inclusion_reason='Explorar diagnóstico, evidência por Conceito e recomendações.',
            status=SkillExperienceStatus.NOT_STARTED,
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
        ),
        SkillExperience(
            id=SEED_INITIAL_DIAGNOSTIC_EXPERIENCE_ID,
            goal_id=SEED_INITIAL_DIAGNOSTIC_GOAL_ID,
            skill_id=SEED_ADAPTIVE_LAB_SKILL_ID,
            inclusion_reason='Testar o diagnóstico inicial em duas competências e seus conceitos.',
            status=SkillExperienceStatus.NOT_STARTED,
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
        ),
        *(
            SkillExperience(
                id=experience_id,
                goal_id=SEED_GOAL_ID,
                skill_id=skill_id,
                inclusion_reason='Etapa ilustrativa da trilha de programação.',
                status=SkillExperienceStatus.NOT_STARTED,
                created_at=SEED_CREATED_AT,
                updated_at=SEED_CREATED_AT,
            )
            for experience_id, skill_id in zip(
                SEED_GRAPH_EXPERIENCE_IDS, SEED_GRAPH_SKILL_IDS, strict=True
            )
        ),
    )
    competency_progresses = (
        CompetencyProgressFaker.fake(
            id=SEED_PROGRESS_ID,
            skill_experience_id=SEED_LOGIC_EXPERIENCE_ID,
            competency_id=SEED_COMPETENCY_VARIABLES_ID,
            status=CompetencyProgressStatus.MASTERED,
            hard_activity_score=Decimal('100'),
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
        ),
        CompetencyProgressFaker.fake(
            id=SEED_REPETITION_PROGRESS_ID,
            skill_experience_id=SEED_LOGIC_EXPERIENCE_ID,
            competency_id=SEED_COMPETENCY_REPETITION_ID,
            status=CompetencyProgressStatus.DEVELOPING,
            current_progress=Decimal('55'),
            initial_progress=Decimal('35'),
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
        ),
        CompetencyProgressFaker.fake(
            id=SEED_CONDITIONS_PROGRESS_ID,
            skill_experience_id=SEED_LOGIC_EXPERIENCE_ID,
            competency_id=SEED_COMPETENCY_CONDITIONS_ID,
            status=CompetencyProgressStatus.MASTERED,
            hard_activity_score=Decimal('100'),
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
        ),
        CompetencyProgress(
            id=SEED_ADAPTIVE_LAB_CONDITIONS_PROGRESS_ID,
            skill_experience_id=SEED_ADAPTIVE_LAB_EXPERIENCE_ID,
            competency_id=SEED_ADAPTIVE_LAB_CONDITIONS_COMPETENCY_ID,
            content_released=False,
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
            status=CompetencyProgressStatus.LEARNING,
        ),
        CompetencyProgress(
            id=SEED_ADAPTIVE_LAB_PRIORITY_PROGRESS_ID,
            skill_experience_id=SEED_ADAPTIVE_LAB_EXPERIENCE_ID,
            competency_id=SEED_ADAPTIVE_LAB_PRIORITY_COMPETENCY_ID,
            content_released=False,
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
            status=CompetencyProgressStatus.LEARNING,
        ),
        CompetencyProgress(
            id=SEED_INITIAL_DIAGNOSTIC_CONDITIONS_PROGRESS_ID,
            skill_experience_id=SEED_INITIAL_DIAGNOSTIC_EXPERIENCE_ID,
            competency_id=SEED_ADAPTIVE_LAB_CONDITIONS_COMPETENCY_ID,
            content_released=False,
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
            status=CompetencyProgressStatus.LEARNING,
        ),
        CompetencyProgress(
            id=SEED_INITIAL_DIAGNOSTIC_PRIORITY_PROGRESS_ID,
            skill_experience_id=SEED_INITIAL_DIAGNOSTIC_EXPERIENCE_ID,
            competency_id=SEED_ADAPTIVE_LAB_PRIORITY_COMPETENCY_ID,
            content_released=False,
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
            status=CompetencyProgressStatus.LEARNING,
        ),
    )
    activity_attempts = (
        ActivityAttemptFaker.fake(
            id=SEED_ATTEMPT_ID,
            skill_experience_id=SEED_LOGIC_EXPERIENCE_ID,
            competency_id=SEED_COMPETENCY_VARIABLES_ID,
            activity_id=SEED_ACTIVITY_VARIABLES_ID,
            kind=ActivityAttemptKind.LEARNING,
            submitted_at=SEED_CREATED_AT,
        ),
        ActivityAttemptFaker.fake(
            id=SEED_REPETITION_ATTEMPT_ID,
            skill_experience_id=SEED_LOGIC_EXPERIENCE_ID,
            competency_id=SEED_COMPETENCY_REPETITION_ID,
            activity_id=SEED_ACTIVITY_REPETITION_EASY_ID,
            kind=ActivityAttemptKind.LEARNING,
            submitted_at=SEED_CREATED_AT,
        ),
        ActivityAttemptFaker.fake(
            id=SEED_CONDITIONS_ATTEMPT_ID,
            skill_experience_id=SEED_LOGIC_EXPERIENCE_ID,
            competency_id=SEED_COMPETENCY_CONDITIONS_ID,
            activity_id=SEED_ACTIVITY_CONDITIONS_ID,
            kind=ActivityAttemptKind.LEARNING,
            submitted_at=SEED_CREATED_AT,
        ),
    )
    activity_evaluations = (
        ActivityEvaluationFaker.fake(
            id=SEED_EVALUATION_ID,
            attempt_id=SEED_ATTEMPT_ID,
            status=ActivityEvaluationStatus.COMPLETED,
            started_at=SEED_CREATED_AT,
            completed_at=SEED_CREATED_AT,
            effect_applied_at=SEED_CREATED_AT,
            score=Decimal('100'),
        ),
        ActivityEvaluationFaker.fake(
            id=SEED_REPETITION_EVALUATION_ID,
            attempt_id=SEED_REPETITION_ATTEMPT_ID,
            status=ActivityEvaluationStatus.COMPLETED,
            started_at=SEED_CREATED_AT,
            completed_at=SEED_CREATED_AT,
            effect_applied_at=SEED_CREATED_AT,
            score=Decimal('65'),
        ),
        ActivityEvaluationFaker.fake(
            id=SEED_CONDITIONS_EVALUATION_ID,
            attempt_id=SEED_CONDITIONS_ATTEMPT_ID,
            status=ActivityEvaluationStatus.COMPLETED,
            started_at=SEED_CREATED_AT,
            completed_at=SEED_CREATED_AT,
            effect_applied_at=SEED_CREATED_AT,
            score=Decimal('100'),
        ),
    )

    communications = (
        Communication(
            id=SEED_COMMUNICATION_ID,
            account_id=SEED_ACCOUNT_ID,
            type=CommunicationType.ACCOUNT_CONFIRMATION,
            channel=CommunicationChannel.EMAIL,
            recipient_email=account.email,
            recipient_name=account.display_name,
            content=MessageContent(
                subject='Confirme seu e-mail no Shifu',
                html='<p>Confirme seu e-mail para continuar aprendendo.</p>',
                text='Confirme seu e-mail para continuar aprendendo.',
            ),
            status=CommunicationStatus.PENDING,
            idempotency_key='seed/account-confirmation/student',
            created_at=SEED_CREATED_AT,
            updated_at=SEED_CREATED_AT,
        ),
    )
    delivery_attempts = (
        DeliveryAttempt(
            id=SEED_DELIVERY_ATTEMPT_ID,
            communication_id=SEED_COMMUNICATION_ID,
            attempt_number=1,
            status=DeliveryAttemptStatus.STARTED,
            attempted_at=SEED_CREATED_AT,
        ),
    )

    # Keep this development fixture usable with the existing diagnostic-readiness
    # gate. Building the fixture does not execute the destructive db:seed command.
    ready_skill_ids = {
        SEED_SKILL_LOGIC_ID,
        SEED_ADAPTIVE_SKILL_ID,
        SEED_ADAPTIVE_LAB_SKILL_ID,
    }
    graph_only_skill_ids = set(SEED_GRAPH_SKILL_IDS)
    retained_skill_ids = ready_skill_ids | graph_only_skill_ids
    retained_goal_ids = {
        SEED_GOAL_ID,
        SEED_ADAPTIVE_LAB_GOAL_ID,
        SEED_INITIAL_DIAGNOSTIC_GOAL_ID,
    }
    legacy_logic_competency_ids = {
        SEED_COMPETENCY_VARIABLES_ID,
        SEED_COMPETENCY_CONDITIONS_ID,
        SEED_COMPETENCY_REPETITION_ID,
    }
    ready_competency_ids = {
        competency.id
        for competency in competencies
        if competency.skill_id in ready_skill_ids
        and competency.id not in legacy_logic_competency_ids
    }
    retained_experience_ids = {
        experience.id
        for experience in skill_experiences
        if experience.goal_id in retained_goal_ids
        and experience.skill_id in retained_skill_ids
    }
    retained_attempt_ids = {
        attempt.id
        for attempt in activity_attempts
        if attempt.skill_experience_id in retained_experience_ids
        and attempt.skill_experience_id != SEED_LOGIC_EXPERIENCE_ID
    }

    # Backend, cooking and English roadmap Skills with placeholder content, to
    # exercise the Planner.
    roadmap = build_roadmap_skills_seed(
        {
            'logic': SEED_SKILL_LOGIC_ID,
            'javascript': SEED_GRAPH_JAVASCRIPT_SKILL_ID,
            'apis': SEED_GRAPH_APIS_SKILL_ID,
            'vegetables': COOKING_SKILL_ID,
            'present_simple': ENGLISH_SKILL_ID,
        }
    )

    # An English Skill whose Learning Activities exercise fill-blanks, translation and
    # pair-matching questions, with a learner already in learning so the formats can be
    # tried without a diagnostic.
    english = build_english_question_formats_seed()
    english_goal = Goal(
        id=SEED_ENGLISH_GOAL_ID,
        account_id=SEED_ACCOUNT_ID,
        title='Inglês para o dia a dia',
        description=(
            'Pratique o presente simples completando, traduzindo e associando frases.'
        ),
        created_at=SEED_CREATED_AT,
        updated_at=SEED_CREATED_AT,
    )
    english_experience = SkillExperience(
        id=SEED_ENGLISH_EXPERIENCE_ID,
        goal_id=SEED_ENGLISH_GOAL_ID,
        skill_id=ENGLISH_SKILL_ID,
        inclusion_reason='Praticar lacunas, tradução e associação de pares em inglês.',
        status=SkillExperienceStatus.LEARNING,
        created_at=SEED_CREATED_AT,
        updated_at=SEED_CREATED_AT,
        started_at=SEED_CREATED_AT,
    )
    english_progress = CompetencyProgress(
        id=SEED_ENGLISH_PROGRESS_ID,
        skill_experience_id=SEED_ENGLISH_EXPERIENCE_ID,
        competency_id=ENGLISH_COMPETENCY_ID,
        content_released=True,
        created_at=SEED_CREATED_AT,
        updated_at=SEED_CREATED_AT,
        initial_progress=Decimal('0'),
        current_progress=Decimal('0'),
        status=CompetencyProgressStatus.LEARNING,
    )

    # A cooking Skill whose Learning Activities exercise step-ordering and image-choice
    # questions, also in learning so the formats open without a diagnostic.
    cooking = build_cooking_question_formats_seed()
    cooking_goal = Goal(
        id=SEED_COOKING_GOAL_ID,
        account_id=SEED_ACCOUNT_ID,
        title='Culinária para iniciantes',
        description='Pratique a ordem das etapas e o ponto de cocção em preparos simples.',
        created_at=SEED_CREATED_AT,
        updated_at=SEED_CREATED_AT,
    )
    cooking_experience = SkillExperience(
        id=SEED_COOKING_EXPERIENCE_ID,
        goal_id=SEED_COOKING_GOAL_ID,
        skill_id=COOKING_SKILL_ID,
        inclusion_reason='Praticar a ordem das etapas e o ponto de cocção de um preparo.',
        status=SkillExperienceStatus.LEARNING,
        created_at=SEED_CREATED_AT,
        updated_at=SEED_CREATED_AT,
        started_at=SEED_CREATED_AT,
    )
    cooking_progress = CompetencyProgress(
        id=SEED_COOKING_PROGRESS_ID,
        skill_experience_id=SEED_COOKING_EXPERIENCE_ID,
        competency_id=COOKING_COMPETENCY_ID,
        content_released=True,
        created_at=SEED_CREATED_AT,
        updated_at=SEED_CREATED_AT,
        initial_progress=Decimal('0'),
        current_progress=Decimal('0'),
        status=CompetencyProgressStatus.LEARNING,
    )

    # Three completed Skills in their own Goal, one per completed-page state.
    completed = _build_completed_skills_seed(
        concepts=(*concepts, *logic_curriculum.concepts),
        activities=(*activities, *logic_curriculum.activities),
        logic_diagnostic_activity_ids=(
            logic_curriculum.skill.initial_diagnostic_activity_ids
        ),
    )

    mentor_sessions, mentor_messages = _build_mentor_seed()
    seed = DevelopmentSeed(
        mentor_sessions=mentor_sessions,
        mentor_messages=mentor_messages,
        learner_memories=_build_learner_memories_seed(),
        tombstoned_mentor_session_ids=(SEED_REMOVED_MENTOR_SESSION_ID,),
        accounts=(account,),
        account_action_tokens=(),
        skills=tuple(skill for skill in skills if skill.id in retained_skill_ids)
        + roadmap.skills
        + (english.skill, cooking.skill),
        skill_foundations=tuple(
            foundation
            for foundation in skill_foundations
            if foundation.skill_id in retained_skill_ids
            and foundation.foundation_skill_id in retained_skill_ids
        )
        + roadmap.skill_foundations,
        competencies=tuple(
            competency
            for competency in competencies
            if competency.id in ready_competency_ids
        )
        + logic_curriculum.competencies
        + roadmap.competencies
        + (english.competency, cooking.competency),
        concepts=tuple(
            concept
            for concept in concepts
            if concept.competency_id in ready_competency_ids
        )
        + logic_curriculum.concepts
        + roadmap.concepts
        + (english.concept, cooking.concept),
        materials=tuple(
            material
            for material in materials
            if material.skill_id in ready_skill_ids
            and material.skill_id != SEED_SKILL_LOGIC_ID
        )
        + logic_curriculum.materials
        + roadmap.materials
        + (english.material, cooking.material),
        activities=tuple(
            activity
            for activity in activities
            if activity.competency_id in ready_competency_ids
        )
        + logic_curriculum.activities
        + roadmap.activities
        + english.activities
        + cooking.activities,
        curriculum_sequences=tuple(
            sequence
            for sequence in curriculum_sequences
            if sequence.competency_id in ready_competency_ids
        )
        + logic_curriculum.curriculum_sequences
        + roadmap.curriculum_sequences
        + (english.curriculum_sequence, cooking.curriculum_sequence),
        goals=(
            *(goal for goal in goals if goal.id in retained_goal_ids),
            english_goal,
            cooking_goal,
            completed.goal,
        ),
        skill_experiences=(
            *(
                experience
                for experience in skill_experiences
                if experience.id in retained_experience_ids
            ),
            english_experience,
            cooking_experience,
            *completed.skill_experiences,
        ),
        competency_progresses=tuple(
            progress
            for progress in competency_progresses
            if progress.skill_experience_id in retained_experience_ids
            and progress.skill_experience_id != SEED_LOGIC_EXPERIENCE_ID
        )
        + tuple(
            CompetencyProgress(
                id=f'01SHF000000000000000000{500 + index:03d}',
                skill_experience_id=SEED_LOGIC_EXPERIENCE_ID,
                competency_id=competency.id,
                content_released=True,
                created_at=SEED_CREATED_AT,
                updated_at=SEED_CREATED_AT + timedelta(days=1),
                initial_progress=Decimal('100'),
                current_progress=Decimal('100'),
                status=CompetencyProgressStatus.PROFICIENT,
            )
            for index, competency in enumerate(logic_curriculum.competencies)
        )
        + (english_progress, cooking_progress)
        + completed.competency_progresses,
        activity_attempts=tuple(
            attempt
            for attempt in activity_attempts
            if attempt.id in retained_attempt_ids
        )
        + logic_attempts
        + completed.activity_attempts,
        activity_evaluations=tuple(
            evaluation
            for evaluation in activity_evaluations
            if evaluation.attempt_id in retained_attempt_ids
        )
        + logic_evaluations
        + completed.activity_evaluations,
        # Only the active Logic experience gets Concept evidence: the completed
        # Skills read their starting point from their completion summary, and
        # evidence would take precedence over it.
        concept_observations=_choice_concept_observations(
            logic_attempts, logic_evaluations
        ),
        communications=communications,
        delivery_attempts=delivery_attempts,
    )
    return _with_gamification_seed(
        seed,
        account_id=account.id,
        time_zone=SEED_ACCOUNT_TIME_ZONE,
        now=now or datetime.now(UTC),
    )
