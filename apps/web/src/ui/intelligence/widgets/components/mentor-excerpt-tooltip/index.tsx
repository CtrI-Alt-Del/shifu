import type { PropsWithChildren } from 'react'

import { Button } from '@/ui/shadcn/button'
import { Icon } from '@/ui/shared/widgets/components/icon'

import { useMentorExcerptTooltip } from './use-mentor-excerpt-tooltip'

export type MentorExcerptTooltipProps = PropsWithChildren

export const MentorExcerptTooltip = ({ children }: MentorExcerptTooltipProps) => {
  const { containerRef, excerpt, handleAddExcerpt, handleTooltipMouseDown } =
    useMentorExcerptTooltip()

  return (
    <div ref={containerRef}>
      {children}
      {excerpt ? (
        <div
          className='fixed z-40 -translate-x-1/2 -translate-y-full pb-2'
          style={{ left: excerpt.left, top: excerpt.top }}
        >
          <Button
            className='gap-2 text-sm shadow-card'
            onClick={handleAddExcerpt}
            onMouseDown={handleTooltipMouseDown}
          >
            <Icon className='size-4' name='sparkles' />
            Adicionar ao Mentor
          </Button>
        </div>
      ) : null}
    </div>
  )
}
