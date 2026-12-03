import { motion } from 'motion/react'

import {
  ENTRANCE_CARD,
  ENTRANCE_RISE,
  ENTRANCE_SECTION,
} from '@/constants/motion-variants'
import { MentorExcerptTooltip } from '@/ui/intelligence/widgets/components/mentor-excerpt-tooltip'
import { MotionEntrance } from '@/ui/shared/widgets/components/motion-entrance'

import { MaterialContent } from './material-content'
import { MaterialFeedback } from './material-feedback'
import { MaterialHeader } from './material-header'
import { MaterialRecommendation } from './material-recommendation'
import { type MaterialPageProps, useMaterialPage } from './use-material-page'

export type { MaterialPageProps } from './use-material-page'

export const MaterialPage = (props: MaterialPageProps) => {
  const {
    detail,
    handleOpenRecommendation,
    handleRetry,
    hasActivityFailure,
    isLoading,
    isOpeningActivity,
    isPrivateAbsence,
    isRecoverableError,
  } = useMaterialPage(props)

  if (isLoading) {
    return <MaterialFeedback state='loading' />
  }

  if (isPrivateAbsence) {
    return <MaterialFeedback state='private-absence' />
  }

  if (isRecoverableError || !detail) {
    return <MaterialFeedback onRetry={() => void handleRetry()} state='error' />
  }

  if (detail.availability === 'unavailable') {
    return (
      <MaterialFeedback
        competencyId={props.competencyId}
        competencyName={detail.competencyName}
        focusCompetencyId={detail.focusCompetencyId}
        focusCompetencyName={detail.focusCompetencyName}
        goalId={props.goalId}
        skillId={props.skillId}
        state='unavailable'
      />
    )
  }

  const { recommendation } = detail

  return (
    <article className='mx-auto max-w-7xl'>
      <MotionEntrance className='space-y-8'>
        <motion.div variants={ENTRANCE_SECTION}>
          <MaterialHeader
            competencyId={detail.competencyId}
            competencyName={detail.competencyName}
            goalId={detail.goalId}
            materialTitle={detail.materialTitle}
            skillId={detail.skillId}
            skillName={detail.skillName}
          />
        </motion.div>
        <motion.div variants={ENTRANCE_SECTION}>
          <MentorExcerptTooltip>
            <MaterialContent content={detail.content} />
          </MentorExcerptTooltip>
        </motion.div>
        <motion.p className='text-sm text-muted-foreground' variants={ENTRANCE_RISE}>
          A leitura é opcional e não altera seu progresso. Você pode praticar a qualquer
          momento.
        </motion.p>
        {recommendation ? (
          <motion.div variants={ENTRANCE_CARD}>
            <MaterialRecommendation
              competencyName={detail.competencyName}
              hasFailure={hasActivityFailure}
              isPending={isOpeningActivity}
              onOpen={() => void handleOpenRecommendation(recommendation.activityId)}
              recommendation={recommendation}
            />
          </motion.div>
        ) : null}
      </MotionEntrance>
    </article>
  )
}
