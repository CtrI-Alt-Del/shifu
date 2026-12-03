import { type MouseEvent, useEffect, useRef, useState } from 'react'

import { useMentorContext } from '@/ui/intelligence/hooks/use-mentor-context'

// Long selections are cut so one excerpt cannot crowd out the learner's question.
export const MENTOR_EXCERPT_MAX_LENGTH = 2000

export type MentorExcerpt = {
  left: number
  text: string
  top: number
}

export function useMentorExcerptTooltip() {
  const { addDraftExcerpt, openPanel, showPanelConversation } = useMentorContext()
  const containerRef = useRef<HTMLDivElement | null>(null)
  const [excerpt, setExcerpt] = useState<MentorExcerpt | null>(null)

  useEffect(() => {
    function handleSelectionChange() {
      setExcerpt(readExcerpt(containerRef.current))
    }

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') setExcerpt(null)
    }

    document.addEventListener('selectionchange', handleSelectionChange)
    document.addEventListener('keydown', handleKeyDown)
    window.addEventListener('scroll', handleSelectionChange, true)
    window.addEventListener('resize', handleSelectionChange)
    return () => {
      document.removeEventListener('selectionchange', handleSelectionChange)
      document.removeEventListener('keydown', handleKeyDown)
      window.removeEventListener('scroll', handleSelectionChange, true)
      window.removeEventListener('resize', handleSelectionChange)
    }
  }, [])

  function handleTooltipMouseDown(event: MouseEvent<HTMLButtonElement>) {
    // Keep the selection alive until the click is handled.
    event.preventDefault()
  }

  function handleAddExcerpt() {
    if (!excerpt) return
    addDraftExcerpt(bounded(excerpt.text))
    showPanelConversation()
    openPanel()
    document.getSelection()?.removeAllRanges()
    setExcerpt(null)
  }

  return { containerRef, excerpt, handleAddExcerpt, handleTooltipMouseDown }
}

function readExcerpt(container: HTMLElement | null): MentorExcerpt | null {
  const selection = document.getSelection()
  if (!container || !selection || selection.isCollapsed || selection.rangeCount === 0) {
    return null
  }
  const range = selection.getRangeAt(0)
  if (!container.contains(range.commonAncestorContainer)) return null
  const text = selection.toString().trim()
  if (!text) return null
  const rect = range.getBoundingClientRect()
  return { left: rect.left + rect.width / 2, text, top: rect.top }
}

function bounded(text: string): string {
  return text.length > MENTOR_EXCERPT_MAX_LENGTH
    ? `${text.slice(0, MENTOR_EXCERPT_MAX_LENGTH).trimEnd()}…`
    : text
}
