import { act, cleanup, renderHook } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { useMentorContext } from '@/ui/intelligence/hooks/use-mentor-context'

import {
  MENTOR_EXCERPT_MAX_LENGTH,
  useMentorExcerptTooltip,
} from '../use-mentor-excerpt-tooltip'

vi.mock('@/ui/intelligence/hooks/use-mentor-context', () => ({
  useMentorContext: vi.fn(),
}))

const useMentorContextMock = vi.mocked(useMentorContext)
const addDraftExcerptMock = vi.fn()
const openPanelMock = vi.fn()
const showPanelConversationMock = vi.fn()

function mockMentor() {
  useMentorContextMock.mockReturnValue({
    addDraftExcerpt: addDraftExcerptMock,
    openPanel: openPanelMock,
    showPanelConversation: showPanelConversationMock,
  } as unknown as ReturnType<typeof useMentorContext>)
}

function mountContent(text: string) {
  const container = document.createElement('div')
  const paragraph = document.createElement('p')
  paragraph.textContent = text
  container.append(paragraph)
  document.body.append(container)
  return { container, paragraph }
}

function select(node: Node, start = 0, end = node.textContent?.length ?? 0) {
  const range = document.createRange()
  range.setStart(node.firstChild ?? node, start)
  range.setEnd(node.firstChild ?? node, end)
  const selection = document.getSelection()
  selection?.removeAllRanges()
  selection?.addRange(range)
  act(() => {
    document.dispatchEvent(new Event('selectionchange'))
  })
}

// jsdom does not lay out text, so a selection has no position of its own.
const originalRangeRect = Range.prototype.getBoundingClientRect

describe('useMentorExcerptTooltip', () => {
  beforeEach(() => {
    mockMentor()
    Range.prototype.getBoundingClientRect = vi.fn(
      () => ({ height: 20, left: 100, top: 60, width: 80 }) as DOMRect,
    )
  })

  afterEach(() => {
    cleanup()
    document.getSelection()?.removeAllRanges()
    document.body.innerHTML = ''
    Range.prototype.getBoundingClientRect = originalRangeRect
    vi.clearAllMocks()
  })

  it('shows the selected text centered above a selection inside the content', () => {
    const { container, paragraph } = mountContent('Trocar a ordem muda o resultado.')
    const { result } = renderHook(() => useMentorExcerptTooltip())
    result.current.containerRef.current = container as HTMLDivElement

    select(paragraph, 0, 14)

    expect(result.current.excerpt).toEqual({ left: 140, text: 'Trocar a ordem', top: 60 })
  })

  it('ignores a selection outside the content and hides on Escape', () => {
    const { container, paragraph } = mountContent('Dentro do material.')
    const outside = mountContent('Fora do material.').paragraph
    const { result } = renderHook(() => useMentorExcerptTooltip())
    result.current.containerRef.current = container as HTMLDivElement

    select(outside)
    expect(result.current.excerpt).toBeNull()

    select(paragraph)
    expect(result.current.excerpt?.text).toBe('Dentro do material.')
    act(() => {
      document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }))
    })
    expect(result.current.excerpt).toBeNull()
  })

  it('adds the excerpt to the Mentor and opens the conversation', () => {
    const { container, paragraph } = mountContent('cada instrução é executada')
    const { result } = renderHook(() => useMentorExcerptTooltip())
    result.current.containerRef.current = container as HTMLDivElement
    select(paragraph)

    act(() => result.current.handleAddExcerpt())

    expect(addDraftExcerptMock).toHaveBeenCalledWith('cada instrução é executada')
    expect(showPanelConversationMock).toHaveBeenCalledOnce()
    expect(openPanelMock).toHaveBeenCalledOnce()
    expect(document.getSelection()?.isCollapsed).toBe(true)
    expect(result.current.excerpt).toBeNull()
  })

  it('cuts a long excerpt before adding it', () => {
    const { container, paragraph } = mountContent(
      'a'.repeat(MENTOR_EXCERPT_MAX_LENGTH + 50),
    )
    const { result } = renderHook(() => useMentorExcerptTooltip())
    result.current.containerRef.current = container as HTMLDivElement
    select(paragraph)

    act(() => result.current.handleAddExcerpt())

    const added = addDraftExcerptMock.mock.calls[0]?.[0] as string
    expect(added).toHaveLength(MENTOR_EXCERPT_MAX_LENGTH + 1)
    expect(added.endsWith('…')).toBe(true)
  })
})
