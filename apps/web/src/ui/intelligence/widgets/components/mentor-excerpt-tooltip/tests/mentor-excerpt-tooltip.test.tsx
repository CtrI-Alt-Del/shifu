import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { MentorExcerptTooltip } from '..'
import { useMentorExcerptTooltip } from '../use-mentor-excerpt-tooltip'

vi.mock('../use-mentor-excerpt-tooltip', () => ({ useMentorExcerptTooltip: vi.fn() }))

const useMentorExcerptTooltipMock = vi.mocked(useMentorExcerptTooltip)
const handleAddExcerptMock = vi.fn()
const handleTooltipMouseDownMock = vi.fn()

describe('MentorExcerptTooltip', () => {
  beforeEach(() => {
    useMentorExcerptTooltipMock.mockReturnValue({
      containerRef: { current: null },
      excerpt: null,
      handleAddExcerpt: handleAddExcerptMock,
      handleTooltipMouseDown: handleTooltipMouseDownMock,
    })
  })

  afterEach(() => {
    cleanup()
    vi.clearAllMocks()
  })

  it('renders the content without the action while nothing is selected', () => {
    render(
      <MentorExcerptTooltip>
        <p>Um algoritmo é uma sequência de passos.</p>
      </MentorExcerptTooltip>,
    )

    expect(screen.getByText('Um algoritmo é uma sequência de passos.')).toBeVisible()
    expect(
      screen.queryByRole('button', { name: 'Adicionar ao Mentor' }),
    ).not.toBeInTheDocument()
  })

  it('offers the action above the selection and delegates it', () => {
    useMentorExcerptTooltipMock.mockReturnValue({
      containerRef: { current: null },
      excerpt: { left: 120, text: 'cada instrução', top: 80 },
      handleAddExcerpt: handleAddExcerptMock,
      handleTooltipMouseDown: handleTooltipMouseDownMock,
    })
    render(
      <MentorExcerptTooltip>
        <p>cada instrução</p>
      </MentorExcerptTooltip>,
    )

    const action = screen.getByRole('button', { name: 'Adicionar ao Mentor' })
    expect(action.parentElement).toHaveStyle({ left: '120px', top: '80px' })
    fireEvent.mouseDown(action)
    fireEvent.click(action)

    expect(handleTooltipMouseDownMock).toHaveBeenCalledOnce()
    expect(handleAddExcerptMock).toHaveBeenCalledOnce()
  })
})
