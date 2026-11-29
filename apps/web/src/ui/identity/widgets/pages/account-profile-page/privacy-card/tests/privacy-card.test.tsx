import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { ROUTES } from '@/constants/routes'
import type { AnchorProps } from '@/ui/shared/widgets/components/anchor'
import { PrivacyCard } from '..'
import { ACCOUNT_DATA_EXPORT_URL } from '../use-export-account-data-action'

vi.mock('@/ui/shared/widgets/components/anchor', () => ({
  Anchor: ({ children, route, ...props }: AnchorProps) => (
    <a href={ROUTES[route]} {...props}>
      {typeof children === 'function' ? children({ isActive: false }) : children}
    </a>
  ),
}))

const fetchMock = vi.fn()

describe('PrivacyCard', () => {
  beforeEach(() => {
    fetchMock.mockReset()
    vi.stubGlobal('fetch', fetchMock)
    URL.createObjectURL = vi.fn(() => 'blob:export')
    URL.revokeObjectURL = vi.fn()
  })
  afterEach(() => {
    cleanup()
    vi.unstubAllGlobals()
    vi.restoreAllMocks()
  })

  it('downloads the spreadsheet with the file name from the server', async () => {
    fetchMock.mockResolvedValue(
      new Response('xlsx', {
        status: 200,
        headers: {
          'Content-Disposition':
            'attachment; filename="shifu-meus-dados-2026-11-24.xlsx"',
        },
      }),
    )
    const clicked: { href: string; download: string }[] = []
    vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(function (
      this: HTMLAnchorElement,
    ) {
      clicked.push({ href: this.href, download: this.download })
    })
    render(<PrivacyCard />)

    fireEvent.click(screen.getByRole('button', { name: 'Baixar meus dados' }))

    await waitFor(() =>
      expect(clicked).toEqual([
        { href: 'blob:export', download: 'shifu-meus-dados-2026-11-24.xlsx' },
      ]),
    )
    expect(fetchMock).toHaveBeenCalledWith(ACCOUNT_DATA_EXPORT_URL, {
      credentials: 'same-origin',
      cache: 'no-store',
    })
    expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:export')
    expect(screen.getByRole('button', { name: 'Baixar meus dados' })).toBeEnabled()
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('shows the server message when the export fails', async () => {
    fetchMock.mockResolvedValue(
      new Response(JSON.stringify({ message: 'Sua sessão expirou.' }), { status: 401 }),
    )
    render(<PrivacyCard />)

    fireEvent.click(screen.getByRole('button', { name: 'Baixar meus dados' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Sua sessão expirou.')
    expect(URL.createObjectURL).not.toHaveBeenCalled()
  })

  it('shows a retry message when the network fails', async () => {
    fetchMock.mockRejectedValue(new TypeError('offline'))
    render(<PrivacyCard />)

    fireEvent.click(screen.getByRole('button', { name: 'Baixar meus dados' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Não foi possível gerar seus dados agora. Tente novamente.',
    )
  })

  it('disables the button while the spreadsheet is generated', async () => {
    let resolve: (response: Response) => void = () => {}
    fetchMock.mockReturnValue(new Promise<Response>((done) => (resolve = done)))
    render(<PrivacyCard />)

    fireEvent.click(screen.getByRole('button', { name: 'Baixar meus dados' }))

    expect(
      await screen.findByRole('button', { name: 'Gerando planilha…' }),
    ).toBeDisabled()
    resolve(new Response('{}', { status: 503 }))
    expect(await screen.findByRole('alert')).toBeVisible()
  })
})
