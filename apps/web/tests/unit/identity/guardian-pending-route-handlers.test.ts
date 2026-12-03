// @vitest-environment node

import { createServer } from 'node:http'
import type { AddressInfo } from 'node:net'
import { Pool } from 'pg'
import { afterAll, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest'

const trackedPools = vi.hoisted(() => [] as Array<{ end: () => Promise<void> }>)

vi.mock('@tanstack/react-router', () => ({
  createFileRoute: () => (options: unknown) => ({ options }),
}))

vi.mock('pg', async (importOriginal) => {
  const actual = await importOriginal<typeof import('pg')>()

  class TrackedPool extends actual.Pool {
    constructor(...args: ConstructorParameters<typeof actual.Pool>) {
      super(...args)
      trackedPools.push(this)
    }
  }

  return { ...actual, Pool: TrackedPool }
})

import { CookieSessionAuthProvider } from '@/provision/auth/cookie-session-auth-provider'
import { Route as authRoute } from '@/routes/api/auth/$'

const BASE_URL = 'http://127.0.0.1:7000'
const ACCOUNT_ID = '01J00000000000000000000137'
const PENDING_HANDLE = `guardian-pending-${'a'.repeat(26)}`
const PENDING_COOKIE = 'shifu-pending-flow'
const SESSION_COOKIE = 'better-auth.session_token'
const TEST_CLIENT_IP = '203.0.113.137'

const envKeys = [
  'SHIFU_WEB_APP_URL',
  'BETTER_AUTH_DATABASE_URL',
  'BETTER_AUTH_SECRET',
  'SHIFU_BFF_SHARED_SECRET',
  'SHIFU_IDENTITY_API_URL',
  'SHIFU_TRUSTED_PROXY_IPS',
] as const
const envBeforeTest = new Map<string, string | undefined>()
const cookies = new Map<string, string>()
let confirmationResult = 'awaiting-guardian'
let contextBelongsToAccount = true
let cleanupPool: Pool | undefined

const identityServer = createServer((request, response) => {
  const body: Record<string, unknown> = {
    '/identity/sign-in': {
      access: 'guardian-pending',
      access_version: 1,
      pending_handle: PENDING_HANDLE,
      profile: { account_id: ACCOUNT_ID },
    },
    '/identity/email-confirmations': {
      result: confirmationResult,
      access_version: 1,
      profile: { account_id: ACCOUNT_ID },
    },
    '/identity/pending-confirmations/validate': { valid: contextBelongsToAccount },
  }
  const found = body[request.url ?? '']
  request.resume()
  request.on('end', () => {
    response.statusCode = found ? 200 : 404
    response.setHeader('Content-Type', 'application/json')
    response.end(JSON.stringify(found ?? { code: 'not_found' }))
  })
})

// The browser provider calls the registered handler, carrying cookies as a browser does.
async function browserFetch(input: RequestInfo | URL, init?: RequestInit) {
  const headers = new Headers(init?.headers)
  headers.set('Origin', BASE_URL)
  headers.set('X-Forwarded-For', `${TEST_CLIENT_IP}, 127.0.0.1`)
  const cookie = [...cookies].map(([name, value]) => `${name}=${value}`).join('; ')
  if (cookie) headers.set('Cookie', cookie)

  const handler = (
    authRoute as unknown as {
      options: {
        server: {
          handlers: { POST: (context: { request: Request }) => Promise<Response> }
        }
      }
    }
  ).options.server.handlers.POST
  const response = await handler({
    request: new Request(new URL(String(input), BASE_URL), { ...init, headers }),
  })

  for (const header of response.headers.getSetCookie()) {
    const pair = header.split(';', 1)[0]
    const separator = pair.indexOf('=')
    const name = pair.slice(0, separator)
    const value = pair.slice(separator + 1)
    if (!value || /;\s*Max-Age=0(;|$)/i.test(header)) cookies.delete(name)
    else cookies.set(name, value)
  }
  return response
}

async function removeTestRows() {
  await cleanupPool?.query('delete from better_auth_rate_limits where key like $1', [
    `${TEST_CLIENT_IP}%`,
  ])
  await cleanupPool?.query('delete from better_auth_verifications where value like $1', [
    `%${PENDING_HANDLE}%`,
  ])
}

describe('registered handlers for an account awaiting its guardian', () => {
  beforeAll(async () => {
    for (const key of envKeys) envBeforeTest.set(key, process.env[key])
    process.env.SHIFU_WEB_APP_URL = BASE_URL
    process.env.BETTER_AUTH_DATABASE_URL ??=
      'postgresql://shifu:shifu-local@127.0.0.1:54344/shifu'
    process.env.BETTER_AUTH_SECRET = 'ci-secret-with-at-least-32-characters-for-tests'
    process.env.SHIFU_BFF_SHARED_SECRET = 'ci-bff-shared-secret'
    process.env.SHIFU_TRUSTED_PROXY_IPS = '127.0.0.1'
    cleanupPool = new Pool({ connectionString: process.env.BETTER_AUTH_DATABASE_URL })
    await new Promise<void>((resolve) => identityServer.listen(0, '127.0.0.1', resolve))
    const { port } = identityServer.address() as AddressInfo
    process.env.SHIFU_IDENTITY_API_URL = `http://127.0.0.1:${port}`
  })

  beforeEach(async () => {
    cookies.clear()
    confirmationResult = 'awaiting-guardian'
    contextBelongsToAccount = true
    await removeTestRows()
    vi.stubGlobal('fetch', browserFetch)
  })

  afterAll(async () => {
    vi.unstubAllGlobals()
    try {
      await removeTestRows()
    } finally {
      await Promise.all(trackedPools.map((pool) => pool.end()))
      await new Promise((resolve) => identityServer.close(resolve))
      for (const [key, value] of envBeforeTest) {
        if (value === undefined) delete process.env[key]
        else process.env[key] = value
      }
    }
  })

  function signIn() {
    return CookieSessionAuthProvider().signIn({
      email: 'teen@example.test',
      password: 'secure-password',
    })
  }

  it('keeps a signed-in teen in the pending flow without a session', async () => {
    await expect(signIn()).resolves.toEqual({
      access: 'guardian-pending',
      redirectTo: 'pendingConfirmation',
    })

    expect([...cookies.keys()]).toEqual([PENDING_COOKIE])
  })

  it('returns the browser that waits to the pending screen after the e-mail is confirmed', async () => {
    await signIn()

    await expect(CookieSessionAuthProvider().confirmEmail('token')).resolves.toEqual({
      result: 'awaiting-guardian',
      redirectTo: 'pendingConfirmation',
    })

    expect(cookies.has(PENDING_COOKIE)).toBe(true)
    expect(cookies.has(SESSION_COOKIE)).toBe(false)
  })

  it('sends a browser without a pending context to sign in', async () => {
    await expect(CookieSessionAuthProvider().confirmEmail('token')).resolves.toEqual({
      result: 'awaiting-guardian',
      redirectTo: 'login',
    })

    expect(cookies.size).toBe(0)
  })

  it('drops a pending context that belongs to another account', async () => {
    await signIn()
    contextBelongsToAccount = false

    await expect(CookieSessionAuthProvider().confirmEmail('token')).resolves.toEqual({
      result: 'awaiting-guardian',
      redirectTo: 'login',
    })

    expect(cookies.size).toBe(0)
  })

  it('sends an expired link to sign in and keeps the pending context', async () => {
    await signIn()
    confirmationResult = 'expired'

    await expect(CookieSessionAuthProvider().confirmEmail('token')).resolves.toEqual({
      result: 'expired',
      redirectTo: 'login',
    })

    expect(cookies.has(PENDING_COOKIE)).toBe(true)
  })
})
