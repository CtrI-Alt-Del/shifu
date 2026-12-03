import type { MentorDraftExcerpt } from '@/ui/intelligence/contexts/mentor-context/types'
import { Button } from '@/ui/shadcn/button'
import { Icon } from '@/ui/shared/widgets/components/icon'

export type ExcerptListProps = {
  disabled: boolean
  excerpts: MentorDraftExcerpt[]
  onRemove(id: string): void
}

export const ExcerptList = ({ disabled, excerpts, onRemove }: ExcerptListProps) =>
  excerpts.length === 0 ? null : (
    <ul aria-label='Trechos adicionados' className='flex flex-wrap gap-2'>
      {excerpts.map((excerpt) => (
        <li
          className='flex min-w-0 max-w-full items-center gap-1.5 rounded-full border border-border bg-surface py-1 pl-3 pr-1 text-sm'
          key={excerpt.id}
        >
          <Icon className='size-3.5 shrink-0 text-muted-foreground' name='scroll-text' />
          <span className='min-w-0 max-w-64 truncate' title={excerpt.text}>
            {excerpt.text}
          </span>
          <Button
            aria-label={`Remover trecho "${excerpt.text}"`}
            className='-my-2 size-11 shrink-0 rounded-full px-0!'
            disabled={disabled}
            onClick={() => onRemove(excerpt.id)}
            type='button'
            variant='ghost'
          >
            <Icon className='size-3.5' name='x' />
          </Button>
        </li>
      ))}
    </ul>
  )
