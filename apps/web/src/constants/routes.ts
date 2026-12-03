export const ROUTES = {
  root: '/',
  dashboard: '/',
  login: '/login',
  register: '/register',
  privacy: '/privacy',
  forgotPassword: '/forgot-password',
  resetPassword: '/reset-password',
  pendingConfirmation: '/pending-confirmation',
  confirmEmail: '/confirm-email',
  curriculum: '/curriculum',
  learning: '/learning',
  learningGoalsNew: '/learning/goals/new',
  learningGoal: '/learning/goals/$goalId',
  learningSkill: '/learning/goals/$goalId/skills/$skillId',
  learningGoalSkillsAdd: '/learning/goals/$goalId/skills/add',
  learningCompetency:
    '/learning/goals/$goalId/skills/$skillId/competencies/$competencyId',
  learningMaterial:
    '/learning/goals/$goalId/skills/$skillId/competencies/$competencyId/materials/$materialId',
  gamification: '/gamification',
  gamificationOverview: '/gamification/overview',
  gamificationCalendar: '/gamification/calendar',
  gamificationAchievements: '/gamification/achievements',
  gamificationXpHistory: '/gamification/xp-history',
  intelligence: '/intelligence',
  intelligenceMemories: '/intelligence/memories',
  intelligencePlanner: '/intelligence/planner/$planningId',
  account: '/account',
  accountProfile: '/account/profile',
  accountSecurity: '/account/security',
  accountAiUsage: '/account/ai-usage',
  accountDelete: '/account/delete',
  learningActivity:
    '/learning/goals/$goalId/skills/$skillId/competencies/$competencyId/activities/$activityId',
  learningAttempt:
    '/learning/goals/$goalId/skills/$skillId/competencies/$competencyId/activities/$activityId/attempts/$attemptId',
  learningDiagnosticResult: '/learning/goals/$goalId/skills/$skillId/diagnostic/result',
} as const

type StaticRouteName = Exclude<
  keyof typeof ROUTES,
  | 'learningGoal'
  | 'learningSkill'
  | 'learningCompetency'
  | 'learningMaterial'
  | 'learningActivity'
  | 'learningAttempt'
  | 'learningDiagnosticResult'
  | 'intelligencePlanner'
>

type LearningActivityRouteIds = {
  goalId: string
  skillId: string
  competencyId: string
  activityId: string
}

export function learningGoalPath({ goalId }: { goalId: string }) {
  return ROUTES.learningGoal.replace('$goalId', encodeURIComponent(goalId))
}

export function learningSkillPath({
  goalId,
  skillId,
}: {
  goalId: string
  skillId: string
}) {
  return ROUTES.learningSkill
    .replace('$goalId', encodeURIComponent(goalId))
    .replace('$skillId', encodeURIComponent(skillId))
}

export function learningActivityPath({
  goalId,
  skillId,
  competencyId,
  activityId,
}: LearningActivityRouteIds) {
  return ROUTES.learningActivity
    .replace('$goalId', encodeURIComponent(goalId))
    .replace('$skillId', encodeURIComponent(skillId))
    .replace('$competencyId', encodeURIComponent(competencyId))
    .replace('$activityId', encodeURIComponent(activityId))
}

export function learningAttemptPath(
  ids: LearningActivityRouteIds & { attemptId: string },
) {
  return ROUTES.learningAttempt
    .replace('$goalId', encodeURIComponent(ids.goalId))
    .replace('$skillId', encodeURIComponent(ids.skillId))
    .replace('$competencyId', encodeURIComponent(ids.competencyId))
    .replace('$activityId', encodeURIComponent(ids.activityId))
    .replace('$attemptId', encodeURIComponent(ids.attemptId))
}

export function learningAttemptsPath(ids: LearningActivityRouteIds) {
  return `${learningActivityPath(ids)}/attempts`
}

export function learningDiagnosticResultPath({
  goalId,
  skillId,
}: {
  goalId: string
  skillId: string
}) {
  return ROUTES.learningDiagnosticResult
    .replace('$goalId', encodeURIComponent(goalId))
    .replace('$skillId', encodeURIComponent(skillId))
}

export function intelligencePlannerPath(planningId: string) {
  return ROUTES.intelligencePlanner.replace('$planningId', encodeURIComponent(planningId))
}

export type RouteName = StaticRouteName
export type RoutePath = (typeof ROUTES)[RouteName]

export function buildMentorResponseEventsPath(sessionId: string): string {
  return `/api/intelligence/mentor-sessions/${encodeURIComponent(sessionId)}/events`
}

export function buildMentorAttachmentUploadPath(batchId: string): string {
  return `/api/intelligence/mentor-attachment-batches/${encodeURIComponent(batchId)}/attachments`
}

export function buildMentorAttachmentFilePath(
  sessionId: string,
  attachmentId: string,
): string {
  return `/api/intelligence/mentor-sessions/${encodeURIComponent(sessionId)}/attachments/${encodeURIComponent(attachmentId)}/file`
}

export function buildPracticePhotoPath(
  ids: LearningActivityRouteIds & { recordKey: string },
): string {
  return `/api${learningActivityPath(ids)}/practice-photos/${encodeURIComponent(ids.recordKey)}`
}

export function buildAttemptPracticePhotoPath(
  ids: LearningActivityRouteIds & { attemptId: string; photoId: string },
): string {
  return `/api${learningAttemptsPath(ids)}/${encodeURIComponent(ids.attemptId)}/practice-photos/${encodeURIComponent(ids.photoId)}`
}
