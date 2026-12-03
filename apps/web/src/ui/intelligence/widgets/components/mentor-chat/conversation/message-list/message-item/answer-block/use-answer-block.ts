import { ROUTES } from '@/constants/routes'

export type AnswerLink =
  | { kind: 'learning-goals-new' }
  | { kind: 'learning-goal'; goalId: string }
  | { kind: 'learning-skill'; goalId: string; skillId: string }
  | { kind: 'learning-competency'; goalId: string; skillId: string; competencyId: string }
  | {
      kind: 'learning-material'
      goalId: string
      skillId: string
      competencyId: string
      materialId: string
    }
  | {
      kind: 'learning-activity'
      goalId: string
      skillId: string
      competencyId: string
      activityId: string
    }
  | { kind: 'curriculum' }
  | { kind: 'external'; href: string }
  | { kind: 'text' }

const EXTERNAL_LINK = /^https?:\/\//i
const TEXT_LINK: AnswerLink = { kind: 'text' }

// Compares a path with a route pattern segment by segment and returns the named
// params, or null when the path is not an instance of the pattern.
function matchRoute(path: string, pattern: string): Record<string, string> | null {
  const pathSegments = path.split('/')
  const patternSegments = pattern.split('/')
  if (pathSegments.length !== patternSegments.length) return null
  const params: Record<string, string> = {}
  for (const [index, patternSegment] of patternSegments.entries()) {
    const pathSegment = pathSegments[index] ?? ''
    if (patternSegment.startsWith('$')) {
      if (!pathSegment) return null
      try {
        params[patternSegment.slice(1)] = decodeURIComponent(pathSegment)
      } catch {
        return null
      }
    } else if (patternSegment !== pathSegment) return null
  }
  return params
}

export function useAnswerBlock() {
  // The closed list of internal destinations a Mentor answer may link to. Any other
  // application path renders as text so a stale or invented path never navigates.
  function resolveLink(href: string | undefined): AnswerLink {
    if (!href) return TEXT_LINK
    if (EXTERNAL_LINK.test(href)) return { kind: 'external', href }
    if (/[?#]/.test(href)) return TEXT_LINK
    if (matchRoute(href, ROUTES.learningGoalsNew)) return { kind: 'learning-goals-new' }
    if (matchRoute(href, ROUTES.curriculum)) return { kind: 'curriculum' }
    const material = matchRoute(href, ROUTES.learningMaterial)
    if (
      material?.goalId &&
      material.skillId &&
      material.competencyId &&
      material.materialId
    )
      return {
        kind: 'learning-material',
        goalId: material.goalId,
        skillId: material.skillId,
        competencyId: material.competencyId,
        materialId: material.materialId,
      }
    const activity = matchRoute(href, ROUTES.learningActivity)
    if (
      activity?.goalId &&
      activity.skillId &&
      activity.competencyId &&
      activity.activityId
    )
      return {
        kind: 'learning-activity',
        goalId: activity.goalId,
        skillId: activity.skillId,
        competencyId: activity.competencyId,
        activityId: activity.activityId,
      }
    const competency = matchRoute(href, ROUTES.learningCompetency)
    if (competency?.goalId && competency.skillId && competency.competencyId)
      return {
        kind: 'learning-competency',
        goalId: competency.goalId,
        skillId: competency.skillId,
        competencyId: competency.competencyId,
      }
    const skill = matchRoute(href, ROUTES.learningSkill)
    if (skill?.goalId && skill.skillId)
      return { kind: 'learning-skill', goalId: skill.goalId, skillId: skill.skillId }
    const goal = matchRoute(href, ROUTES.learningGoal)
    if (goal?.goalId) return { kind: 'learning-goal', goalId: goal.goalId }
    return TEXT_LINK
  }

  return { resolveLink }
}
