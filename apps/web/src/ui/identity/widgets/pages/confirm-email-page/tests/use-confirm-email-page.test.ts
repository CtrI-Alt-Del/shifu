import { renderHook, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { useConfirmEmailAction } from '@/ui/identity/hooks/use-confirm-email-action'
import { useNavigation } from '@/ui/shared/hooks/use-navigation'

import { useConfirmEmailPage } from '../use-confirm-email-page'

vi.mock('@/ui/identity/hooks/use-confirm-email-action', () => ({
  useConfirmEmailAction: vi.fn(),
}))
vi.mock('@/ui/shared/hooks/use-navigation', () => ({ useNavigation: vi.fn() }))

const TOKEN = 'a'.repeat(43)
const confirmEmailMock = vi.fn()
const navigateToMock = vi.fn()
const useConfirmEmailActionMock = vi.mocked(useConfirmEmailAction)
const useNavigationMock = vi.mocked(useNavigation)

describe('useConfirmEmailPage', () => {
  beforeEach(() => {
    confirmEmailMock.mockReset()
    navigateToMock.mockReset()
    useConfirmEmailActionMock.mockReturnValue({
      confirmEmail: confirmEmailMock,
      error: null,
      isPending: false,
    })
    useNavigationMock.mockReturnValue({
      refreshCurrentRoute: vi.fn(),
      navigateTo: navigateToMock,
      navigateToGoalDetail: vi.fn(),
      navigateToActivity: vi.fn(),
      navigateToPlanner: vi.fn(),
    })
  })

  it.each(['pendingConfirmation', 'login'] as const)(
    'leaves an account awaiting a guardian for %s without showing an outcome',
    async (redirectTo) => {
      confirmEmailMock.mockResolvedValue({ result: 'awaiting-guardian', redirectTo })

      const { result } = renderHook(() => useConfirmEmailPage(TOKEN))

      await waitFor(() => expect(navigateToMock).toHaveBeenCalledWith(redirectTo))
      expect(result.current.result).toBe('loading')
    },
  )

  it('shows an activated account and waits for the user to continue', async () => {
    confirmEmailMock.mockResolvedValue({ result: 'activated', redirectTo: 'root' })

    const { result } = renderHook(() => useConfirmEmailPage(TOKEN))

    await waitFor(() => expect(result.current.result).toBe('activated'))
    expect(result.current.redirectTo).toBe('root')
    expect(navigateToMock).not.toHaveBeenCalled()
  })

  // Development Strict Mode runs effects twice and the link works only once.
  it('sends a one-time link once under Strict Mode and keeps its answer', async () => {
    confirmEmailMock
      .mockResolvedValueOnce({ result: 'activated', redirectTo: 'root' })
      .mockResolvedValue({ result: 'used', redirectTo: 'login' })

    const { result } = renderHook(() => useConfirmEmailPage(TOKEN), {
      reactStrictMode: true,
    })

    await waitFor(() => expect(result.current.result).toBe('activated'))
    expect(result.current.redirectTo).toBe('root')
    expect(confirmEmailMock).toHaveBeenCalledTimes(1)
  })

  it('shows the unavailable outcome under Strict Mode when the request fails', async () => {
    confirmEmailMock.mockRejectedValue(new Error('offline'))

    const { result } = renderHook(() => useConfirmEmailPage(TOKEN), {
      reactStrictMode: true,
    })

    await waitFor(() => expect(result.current.result).toBe('unavailable'))
    expect(confirmEmailMock).toHaveBeenCalledTimes(1)
  })
})
