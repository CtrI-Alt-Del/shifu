// @vitest-environment node
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { RestError } from '@/core/errors/rest-error'
import { RestResponse } from '@/core/shared/responses/rest-response'
import { Route } from '../identity/account-data-export'

const { getCurrentAccess, exportAccountData, mocks } = vi.hoisted(() => ({
  getCurrentAccess: vi.fn(),
  exportAccountData: vi.fn(),
  mocks: { routeOptions: null as unknown },
}))

const ACCOUNT_DATA_EXPORT_MEDIA_TYPE =
  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'

vi.mock('@tanstack/react-router', () => ({
  createFileRoute: vi.fn(() => (options: unknown) => {
    mocks.routeOptions = options
    return { options }
  }),
}))

vi.mock('@/provision/auth/better-auth/better-auth-provider', () => ({
  getBetterAuthProvider: () => ({ getCurrentAccess }),
}))
vi.mock('@/rest/axios/server-request-client', () => ({
  createServerRequestClient: vi.fn(),
}))
vi.mock('@/rest/services/identity-service', () => ({
  IdentityService: () => ({ exportAccountData }),
}))
vi.mock('@/constants/server-env', () => ({
  SERVER_ENV: { shifuServerAppUrl: 'http://server.test' },
}))

const request = () => new Request('http://web.test/api/identity/account-data-export')

type AccountDataExportRouteOptions = {
  server: {
    handlers: {
      GET: (input: { request: Request; context?: undefined }) => Promise<Response>
    }
  }
}

const download = () =>
  (mocks.routeOptions as AccountDataExportRouteOptions).server.handlers.GET({
    request: request(),
  })

describe('Account data export route', () => {
  beforeEach(() => {
    getCurrentAccess.mockReset()
    exportAccountData.mockReset()
  })

  it('streams the spreadsheet with a safe file name and no caching', async () => {
    expect(Route).toBeDefined()
    getCurrentAccess.mockResolvedValue({ accessToken: 'token-a' })
    exportAccountData.mockResolvedValue(
      new RestResponse<Blob>({
        body: new Blob(['xlsx-bytes']),
        statusCode: 200,
        headers: {
          'content-disposition':
            'attachment; filename="shifu-meus-dados-2026-11-24.xlsx"',
        },
      }),
    )

    const response = await download()

    expect(exportAccountData).toHaveBeenCalledWith('token-a', expect.anything())
    expect(response.status).toBe(200)
    expect(response.headers.get('Content-Type')).toBe(ACCOUNT_DATA_EXPORT_MEDIA_TYPE)
    expect(response.headers.get('Cache-Control')).toBe('private, no-store')
    expect(response.headers.get('Content-Disposition')).toBe(
      'attachment; filename="shifu-meus-dados-2026-11-24.xlsx"',
    )
    expect(await response.text()).toBe('xlsx-bytes')
  })

  it('replaces an unexpected file name from the server', async () => {
    getCurrentAccess.mockResolvedValue({ accessToken: 'token-a' })
    exportAccountData.mockResolvedValue(
      new RestResponse<Blob>({
        body: new Blob(['x']),
        statusCode: 200,
        headers: { 'content-disposition': 'attachment; filename="../evil.html"' },
      }),
    )

    const response = await download()

    expect(response.headers.get('Content-Disposition')).toBe(
      'attachment; filename="shifu-meus-dados.xlsx"',
    )
  })

  it('answers 401 without calling the server when there is no session', async () => {
    getCurrentAccess.mockResolvedValue(null)

    const response = await download()

    expect(response.status).toBe(401)
    expect(exportAccountData).not.toHaveBeenCalled()
  })

  it('maps a server failure to a retryable message', async () => {
    getCurrentAccess.mockResolvedValue({ accessToken: 'token-a' })
    exportAccountData.mockRejectedValue(new Error('boom'))

    const response = await download()

    expect(response.status).toBe(503)
    expect(await response.json()).toEqual({
      message: 'Não foi possível gerar seus dados agora. Tente novamente.',
    })
  })

  it('keeps a rejected session as 401', async () => {
    getCurrentAccess.mockResolvedValue({ accessToken: 'token-a' })
    exportAccountData.mockRejectedValue(new RestError('Sessão inválida.', 401))

    const response = await download()

    expect(response.status).toBe(401)
  })
})
