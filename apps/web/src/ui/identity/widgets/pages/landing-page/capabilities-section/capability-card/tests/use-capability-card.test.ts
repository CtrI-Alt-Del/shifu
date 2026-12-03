import { act, renderHook } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { useCapabilityCard } from '../use-capability-card'

describe('useCapabilityCard', () => {
  it('starts collapsed and toggles open and closed', () => {
    const { result } = renderHook(useCapabilityCard)
    expect(result.current.isOpen).toBe(false)

    act(() => result.current.handleToggle())
    expect(result.current.isOpen).toBe(true)

    act(() => result.current.handleToggle())
    expect(result.current.isOpen).toBe(false)
  })
})
