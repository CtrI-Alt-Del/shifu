import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { ROUTES } from '@/constants/routes'
import type { AnchorProps } from '@/ui/shared/widgets/components/anchor'

import { LandingPage } from '..'
import { useLandingPage } from '../use-landing-page'

vi.mock('../use-landing-page', () => ({
  useLandingPage: vi.fn(),
}))

vi.mock('@/ui/shared/widgets/components/anchor', () => ({
  Anchor: ({ children, route, ...props }: AnchorProps) => (
    <a href={ROUTES[route]} {...props}>
      {typeof children === 'function' ? children({ isActive: false }) : children}
    </a>
  ),
}))

const useLandingPageMock = vi.mocked(useLandingPage)

describe('LandingPage', () => {
  beforeEach(() => {
    useLandingPageMock.mockReturnValue({ isDocumentVisible: true })
  })

  afterEach(() => {
    cleanup()
    vi.clearAllMocks()
  })

  it('presents the learning promise and guides visitors to existing account routes', () => {
    render(<LandingPage />)

    expect(
      screen.getByRole('heading', {
        level: 1,
        name: 'Veja sua evolução no que você quer aprender.',
      }),
    ).toBeVisible()
    expect(screen.getByText(/diagnóstico ajuda a entender/)).toBeVisible()
    expect(screen.getByRole('link', { name: 'Entrar' })).toHaveAttribute(
      'href',
      ROUTES.login,
    )
    expect(screen.getByRole('link', { name: 'Já tenho conta' })).toHaveAttribute(
      'href',
      ROUTES.login,
    )

    const registerLinks = screen.getAllByRole('link', { name: 'Criar conta' })
    expect(registerLinks).toHaveLength(4)
    for (const link of registerLinks) {
      expect(link).toHaveAttribute('href', ROUTES.register)
    }

    const privacyLinks = screen.getAllByRole('link', { name: /aviso de privacidade/i })
    expect(privacyLinks).toHaveLength(2)
    for (const link of privacyLinks) {
      expect(link).toHaveAttribute('href', ROUTES.privacy)
    }

    for (const link of screen.getAllByRole('link', { name: 'Como funciona' })) {
      expect(link).toHaveAttribute('href', '#jornada')
    }
  })

  it('labels illustrative content and distinguishes current and future topics', () => {
    render(<LandingPage />)

    expect(
      screen.getByRole('figure', {
        name: 'Exemplo ilustrativo de conversa com o Mentor',
      }),
    ).toHaveTextContent('Ajuste o contador e rode de novo')
    expect(screen.getAllByText('Exemplo ilustrativo').length).toBeGreaterThan(0)
    expect(screen.getByRole('progressbar')).toHaveAttribute('aria-valuenow', '50')

    const topics = screen.getByRole('region', {
      name: 'Um primeiro tema. Outros a caminho.',
    })
    const visibleTopics = within(topics).getAllByRole('listitem')
    expect(visibleTopics).toHaveLength(3)
    expect(visibleTopics[0]).toHaveTextContent('Lógica de ProgramaçãoDisponível')
    expect(visibleTopics[1]).toHaveTextContent('CulináriaEm breve')
    expect(visibleTopics[2]).toHaveTextContent('IdiomasEm breve')
    expect(
      screen.queryByText(/pratique todos os dias|no seu ritmo, passo a passo/i),
    ).toBeNull()
  })

  it('explains the Mentor and the product without AI in the questions section', () => {
    render(<LandingPage />)

    const faq = screen.getByRole('region', { name: 'Perguntas frequentes' })
    const firstQuestion = within(faq).getByText('O Mentor me dá as respostas prontas?')
    expect(firstQuestion.closest('details')).toHaveAttribute('open')
    expect(
      within(faq).getByText(/você continua estudando com materiais, atividades/),
    ).toBeInTheDocument()
    expect(within(faq).getAllByRole('group')).toHaveLength(6)
  })

  it('reveals the details of a capability from its toggle', () => {
    render(<LandingPage />)

    const mentorToggle = screen.getByRole('button', { name: /Mentor/ })
    expect(mentorToggle).toHaveAttribute('aria-expanded', 'false')

    fireEvent.click(mentorToggle)

    expect(mentorToggle).toHaveAttribute('aria-expanded', 'true')
    expect(screen.getByText(/sem entregar a resposta pronta/)).toBeInTheDocument()
  })

  it('enables decorative motion only while the document is visible', () => {
    const { container, rerender } = render(<LandingPage />)

    expect(container.firstElementChild).toHaveAttribute('data-motion-enabled', 'true')

    useLandingPageMock.mockReturnValue({ isDocumentVisible: false })
    rerender(<LandingPage />)

    expect(container.firstElementChild).toHaveAttribute('data-motion-enabled', 'false')
  })
})
