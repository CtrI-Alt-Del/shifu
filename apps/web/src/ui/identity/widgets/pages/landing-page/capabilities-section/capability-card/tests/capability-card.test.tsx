import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { CapabilityCard, type CapabilityCardProps } from '..'
import { useCapabilityCard } from '../use-capability-card'

vi.mock('../use-capability-card', () => ({
  useCapabilityCard: vi.fn(),
}))

const useCapabilityCardMock = vi.mocked(useCapabilityCard)

const capability: CapabilityCardProps['capability'] = {
  id: 'mentor',
  name: 'Mentor',
  role: 'Pistas, não respostas',
  description: 'Ajuda você a pensar sem entregar a resposta pronta.',
  chips: ['Dicas', 'Explicações'],
  hue: 'selo',
}

describe('CapabilityCard', () => {
  const handleToggleMock = vi.fn()

  beforeEach(() => {
    useCapabilityCardMock.mockReturnValue({
      isOpen: false,
      handleToggle: handleToggleMock,
    })
  })

  afterEach(() => {
    cleanup()
    vi.clearAllMocks()
  })

  it('names the capability and keeps its details collapsed', () => {
    render(<CapabilityCard capability={capability} />)

    const toggle = screen.getByRole('button', {
      name: /^Mentor\s*Pistas, não respostas$/,
    })
    expect(toggle).toHaveAttribute('aria-expanded', 'false')
    expect(toggle).toHaveAttribute('aria-controls', 'landing-capability-mentor')
    expect(screen.getByRole('list', { name: 'Destaques de Mentor' })).toHaveTextContent(
      'DicasExplicações',
    )
  })

  it('delegates the toggle and reflects the open state', () => {
    const { rerender } = render(<CapabilityCard capability={capability} />)

    fireEvent.click(screen.getByRole('button', { name: /Mentor/ }))
    expect(handleToggleMock).toHaveBeenCalledOnce()

    useCapabilityCardMock.mockReturnValue({
      isOpen: true,
      handleToggle: handleToggleMock,
    })
    rerender(<CapabilityCard capability={capability} />)

    expect(screen.getByRole('button', { name: /Mentor/ })).toHaveAttribute(
      'aria-expanded',
      'true',
    )
    expect(screen.getByRole('article')).toHaveAttribute('data-open', 'true')
  })
})
