// @vitest-environment node
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Route } from '../auth/$'

// Better Auth skips its origin check when it loads in a test environment, and it
// reads that once. Load it as a development server would, before any import.
const mocks = vi.hoisted(() => {
  process.env.NODE_ENV = 'development'
  process.env.TEST = ''
  return { routeOptions: null as unknown }
})

vi.mock('@tanstack/react-router', () => ({
  createFileRoute: vi.fn(() => (options: unknown) => {
    mocks.routeOptions = options
    return { options }
  }),
}))

type AuthRouteOptions = {
  server: {
    handlers: {
      POST: (input: { request: Request; context?: undefined }) => Promise<Response>
    }
  }
}

// Sign-out is not rate limited and needs no stored session, so the answer shows
// only whether the registered handler accepts the origin.
async function signOutFrom(origin: string, baseURL: string, nodeEnv: string) {
  vi.resetModules()
  vi.stubEnv('NODE_ENV', nodeEnv)
  vi.stubEnv('TEST', '')
  vi.stubEnv('SHIFU_WEB_APP_URL', baseURL)
  vi.stubEnv('BETTER_AUTH_SECRET', 'origin-test-secret-with-more-than-32-characters')
  vi.stubEnv('SHIFU_BFF_SHARED_SECRET', 'origin-test-bff-secret')
  vi.stubEnv('SHIFU_RELEASE_VERSION', 'origin-test')
  await import('../auth/$')
  const response = await (mocks.routeOptions as AuthRouteOptions).server.handlers.POST({
    request: new Request(`${baseURL}/api/auth/sign-out`, {
      method: 'POST',
      headers: {
        'content-type': 'application/json',
        cookie: 'shifu-origin-probe=1',
        origin,
      },
      body: '{}',
    }),
  })
  return response.status
}

describe('Auth route trusted origins', () => {
  afterEach(() => {
    vi.unstubAllEnvs()
  })

  it.each([
    ['http://localhost:7000', 'http://127.0.0.1:7000'],
    ['http://127.0.0.1:7000', 'http://localhost:7000'],
  ])(
    'also trusts the other loopback spelling of %s in development',
    async (base, other) => {
      expect(Route).toBeDefined()

      expect(await signOutFrom(other, base, 'development')).toBe(200)
      expect(await signOutFrom('https://evil.example.com', base, 'development')).toBe(403)
    },
  )

  it('trusts no extra origin in production', async () => {
    const base = 'http://localhost:7000'

    expect(await signOutFrom(base, base, 'production')).toBe(200)
    expect(await signOutFrom('http://127.0.0.1:7000', base, 'production')).toBe(403)
  })

  it('trusts no loopback origin for a public host', async () => {
    const base = 'https://shifu.example.com'

    expect(await signOutFrom(base, base, 'development')).toBe(200)
    // The spellings a widened rule would add: same scheme and port as the host.
    for (const origin of ['https://localhost', 'https://127.0.0.1']) {
      expect(await signOutFrom(origin, base, 'development')).toBe(403)
    }
  })
})
