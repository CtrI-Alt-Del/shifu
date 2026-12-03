import { Pool } from 'pg'

import {
  declareTeenAccount,
  expect,
  seedConfirmationToken,
  signInPassword,
  test,
} from '../playwright'
import {
  IdentityActionTokenFaker,
  IdentityEmailFaker,
  IdentityRegistrationDataFaker,
} from '../../src/core/identity/fakers'
import { PRIVACY_POLICY_VERSION } from '../../src/ui/identity/constants/privacy-policy'

const DATABASE_URL =
  process.env.BETTER_AUTH_DATABASE_URL ??
  'postgresql://shifu:shifu-local@localhost:54344/shifu'

test.describe('same-origin registration confirmation auth handlers', () => {
  test('creates a pending handoff and preserves its cooldown through the BFF', async ({
    request,
  }, testInfo) => {
    const registration = IdentityRegistrationDataFaker.fake({
      email: IdentityEmailFaker.fake({
        domain: 'shifu.local',
        suffix: `${testInfo.parallelIndex}-${testInfo.retry}`,
      }),
    })
    const response = await request.post('/api/auth/register/identity', {
      data: {
        password: 'shifu-test-password',
        ageRange: 'teen',
        privacyPolicyAccepted: true,
        privacyPolicyVersion: PRIVACY_POLICY_VERSION,
        ...registration,
      },
    })

    expect(response.status()).toBe(200)
    expect(await response.json()).toEqual({ redirectTo: '/pending-confirmation' })
    expect(response.headers()['set-cookie']).toContain('shifu-pending-flow=')

    const status = await request.get('/api/auth/pending-confirmation')
    expect(status.status()).toBe(200)
    expect(await status.json()).toEqual({
      state: 'cooldown',
      retryAfterSeconds: expect.any(Number),
      hasPendingContext: true,
    })
  })

  test('maps an unknown confirmation token through the registered BFF handler', async ({
    request,
  }) => {
    const response = await request.post('/api/auth/confirm-email', {
      data: { token: IdentityActionTokenFaker.fake() },
    })

    expect(response.status()).toBe(200)
    expect(await response.json()).toEqual({ result: 'invalid', redirectTo: '/login' })
  })

  test('keeps the matching pending context when a teen confirmation awaits a guardian', async ({
    browser,
    pendingAccount,
  }, testInfo) => {
    await declareTeenAccount(pendingAccount)
    const confirmationToken = await seedConfirmationToken(pendingAccount)
    const pendingBrowser = await browser.newContext()
    const pool = new Pool({ connectionString: DATABASE_URL })

    try {
      const signIn = await pendingBrowser.request.post('/api/auth/sign-in/identity', {
        data: { email: pendingAccount.email, password: signInPassword },
        headers: { 'x-forwarded-for': pendingAccount.ipAddress },
      })
      expect(signIn.status()).toBe(200)

      const confirmation = await pendingBrowser.request.post('/api/auth/confirm-email', {
        data: { token: confirmationToken },
        headers: { Origin: new URL(testInfo.project.use.baseURL as string).origin },
      })

      expect(confirmation.status()).toBe(200)
      expect(await confirmation.json()).toEqual({
        result: 'awaiting-guardian',
        redirectTo: '/pending-confirmation',
      })
      const cookieNames = (await pendingBrowser.cookies()).map((cookie) => cookie.name)
      expect(cookieNames).toContain('shifu-pending-flow')
      expect(cookieNames).not.toContain('better-auth.session_token')
      const sessions = await pool.query(
        'select token from better_auth_sessions where user_id = $1',
        [pendingAccount.accountId],
      )
      expect(sessions.rows).toHaveLength(0)
    } finally {
      await Promise.all([pendingBrowser.close(), pool.end()])
    }
  })

  test('sends a teen confirmation without a pending context to sign-in', async ({
    pendingAccount,
    request,
  }) => {
    await declareTeenAccount(pendingAccount)
    const confirmationToken = await seedConfirmationToken(pendingAccount)

    const confirmation = await request.post('/api/auth/confirm-email', {
      data: { token: confirmationToken },
    })

    expect(confirmation.status()).toBe(200)
    expect(await confirmation.json()).toEqual({
      result: 'awaiting-guardian',
      redirectTo: '/login',
    })
    expect(confirmation.headers()['set-cookie'] ?? '').not.toContain(
      'better-auth.session_token=',
    )
  })

  test('clears only the pending verification context without creating a session', async ({
    pendingAccount,
    request,
  }, testInfo) => {
    const pool = new Pool({ connectionString: DATABASE_URL })

    try {
      const signIn = await request.post('/api/auth/sign-in/identity', {
        data: { email: pendingAccount.email, password: signInPassword },
        headers: { 'x-forwarded-for': pendingAccount.ipAddress },
      })
      const cookie =
        signIn.headers()['set-cookie']?.match(/shifu-pending-flow=[^;]+/)?.[0] ?? ''

      const signOut = await request.post('/api/auth/pending-confirmation/sign-out', {
        data: {},
        headers: {
          cookie,
          origin: new URL(testInfo.project.use.baseURL as string).origin,
        },
      })

      expect(signOut.status()).toBe(200)
      expect(await signOut.json()).toEqual({})
      expect(signOut.headers()['set-cookie']).toMatch(
        /shifu-pending-flow=[^;]+; Max-Age=0; Path=\//,
      )
      const sessions = await pool.query(
        'select token from better_auth_sessions where user_id = $1',
        [pendingAccount.accountId],
      )
      expect(sessions.rows).toHaveLength(0)
    } finally {
      await pool.end()
    }
  })

  // The pending screen polls every 10 seconds for as long as it stays open, and
  // the limiter only resets after a quiet window, so any cap would be reached.
  test('does not rate limit the pending status the waiting screen polls', async ({
    request,
  }, testInfo) => {
    // 192.0.2.x is used by no fixture, so their cleanup cannot touch these rows.
    const ipAddress = `192.0.2.${(Date.now() % 200) + testInfo.retry + 1}`
    const pool = new Pool({ connectionString: DATABASE_URL })
    const readLimitRows = () =>
      pool.query('select key from better_auth_rate_limits where key = $1', [
        `${ipAddress}|/pending-confirmation`,
      ])

    try {
      // More reads than the default limit of 10.
      for (let attempt = 1; attempt <= 15; attempt += 1) {
        const status = await request.get('/api/auth/pending-confirmation', {
          headers: { 'x-forwarded-for': ipAddress },
        })
        expect(status.status(), `request ${attempt}`).toBe(200)
      }
      expect((await readLimitRows()).rows).toHaveLength(0)
    } finally {
      await pool.end()
    }
  })
})
