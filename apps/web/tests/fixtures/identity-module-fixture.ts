import { createHash } from 'node:crypto'
import { Pool } from 'pg'
import type { APIRequestContext, Page } from '@playwright/test'

import { test as base, expect } from '@playwright/test'

import { PRIVACY_POLICY_VERSION } from '../../src/ui/identity/constants/privacy-policy'

const databaseURL =
  process.env.BETTER_AUTH_DATABASE_URL ??
  'postgresql://shifu:shifu-local@localhost:54344/shifu'

const password = 'shifu-test-password'
const passwordHash =
  '$argon2id$v=19$m=65536,t=3,p=4$NZOAC8u9ikq/le8/VMMOUw$DX2SZn2995YE57/aos2DXTVj4ocvfPZpLjKhULhp3Mg'

export const signInPassword = password
export const signInPasswordHash = passwordHash

export type SignInHandlerAccount = {
  accountId: string
  email: string
  ipAddress: string
}

type IdentityModuleFixtures = {
  accountRequest: APIRequestContext
  authenticatedPage: Page
  activeAccount: SignInHandlerAccount
  pendingAccount: SignInHandlerAccount
}

export const test = base.extend<IdentityModuleFixtures>({
  accountRequest: async ({ playwright, baseURL, activeAccount }, use) => {
    const request = await playwright.request.newContext({
      baseURL,
      extraHTTPHeaders: {
        origin: new URL(baseURL as string).origin,
        'x-forwarded-for': activeAccount.ipAddress,
      },
    })
    try {
      await use(request)
    } finally {
      await request.dispose()
    }
  },
  authenticatedPage: async ({ page }, use) => {
    await page.route('**/_serverFn/**', async (route) => {
      const serverFunction = Buffer.from(
        new URL(route.request().url()).pathname.split('/').at(-1) ?? '',
        'base64url',
      ).toString()

      if (serverFunction.includes('listMentorSessionsServer')) {
        await route.fulfill({
          body: JSON.stringify({ result: { items: [], nextCursor: null } }),
          contentType: 'application/json',
          status: 200,
        })
        return
      }

      if (
        !serverFunction.includes('middlewares/require-auth-middleware.ts') &&
        !serverFunction.includes('routes/account/route.tsx') &&
        !serverFunction.includes('requireAccountAccessOrDeletionStatus') &&
        !serverFunction.includes('middlewares/enter-main-page-middleware.ts')
      ) {
        await route.continue()
        return
      }

      const isMainPageEntry = serverFunction.includes(
        'middlewares/enter-main-page-middleware.ts',
      )
      const account = {
        displayName: 'Playwright Learner',
        email: 'playwright@shifu.local',
        accountDeletionStatus: null,
        appearance: 'dark',
      }
      await route.fulfill({
        body: JSON.stringify({
          result: isMainPageEntry
            ? {
                mode: 'authenticated',
                account,
              }
            : account,
        }),
        contentType: 'application/json',
        status: 200,
      })
    })

    try {
      await page.goto('/login/')
      await page.waitForFunction(() => '__TSR_ROUTER__' in window, null, {
        timeout: 30_000,
      })
      await page.waitForFunction(() => document.body.dataset.hydrated === 'true', null, {
        timeout: 30_000,
      })
      await use(page)
    } finally {
      await page.unroute('**/_serverFn/**')
    }
  },
  activeAccount: async ({ browserName }, use, testInfo) => {
    void browserName
    const pool = new Pool({ connectionString: databaseURL })
    const account = makeAccount(testInfo.testId, 'active')
    await seedAccount(pool, account, 'active')

    try {
      await use(account)
    } finally {
      await cleanupAccount(pool, account)
      await pool.end()
    }
  },
  pendingAccount: async ({ browserName }, use, testInfo) => {
    void browserName
    const pool = new Pool({ connectionString: databaseURL })
    const account = makeAccount(testInfo.testId, 'pending')
    await seedAccount(pool, account, 'pending-confirmation')

    try {
      await use(account)
    } finally {
      await cleanupAccount(pool, account)
      await pool.end()
    }
  },
})

export { expect }

export async function seedConfirmationToken(
  account: SignInHandlerAccount,
  status: 'pending' | 'used' = 'pending',
): Promise<string> {
  const pool = new Pool({ connectionString: databaseURL })
  const confirmationToken = `${account.accountId.slice(0, 5)}${'a'.repeat(38)}`
  const tokenId = `${account.accountId.slice(0, 5)}${'b'.repeat(21)}`
  const communicationId = `${account.accountId.slice(0, 5)}${'c'.repeat(21)}`

  try {
    await pool.query(
      `
        insert into identity_account_action_tokens (
          id, account_id, type, status, token_hash, issued_at, expires_at, updated_at,
          used_at, communication_id, pending_handle_hash, delivery_status
        ) values ($1, $2, 'email-confirmation', $3::text, $4, now(),
          now() + interval '24 hours', now(),
          case when $3::text = 'used' then now() else null end, $5, $6, null)
      `,
      [
        tokenId,
        account.accountId,
        status,
        hash(confirmationToken),
        communicationId,
        hash(`${account.email}-pending-handle`),
      ],
    )
  } finally {
    await pool.end()
  }

  return confirmationToken
}

/** Turns a seeded pending account into a teen account that accepted the policy. */
export async function declareTeenAccount(
  account: SignInHandlerAccount,
  status: 'pending-confirmation' | 'awaiting-guardian' = 'pending-confirmation',
): Promise<void> {
  const pool = new Pool({ connectionString: databaseURL })
  try {
    await pool.query(
      `
        update identity_accounts set
          status = $2::text,
          age_range = 'teen',
          privacy_policy_accepted_at = now(),
          privacy_policy_version = $3,
          confirmed_at = case when $2::text = 'awaiting-guardian' then now() else null end
        where id = $1
      `,
      [account.accountId, status, PRIVACY_POLICY_VERSION],
    )
  } finally {
    await pool.end()
  }
}

function hash(value: string) {
  return createHash('sha256').update(value).digest('hex')
}

export async function prepareAccountForManualValidation(
  runId: string,
): Promise<SignInHandlerAccount> {
  const pool = new Pool({ connectionString: databaseURL })
  const account = makeAccount(runId, 'active')
  try {
    await seedAccount(pool, account, 'active')
    return account
  } finally {
    await pool.end()
  }
}

export async function cleanupAccountForManualValidation(
  account: SignInHandlerAccount,
): Promise<void> {
  const pool = new Pool({ connectionString: databaseURL })
  try {
    await cleanupAccount(pool, account)
  } finally {
    await pool.end()
  }
}

export async function navigateAuthenticatedPage(page: Page, route: string) {
  await page.evaluate((to) => {
    const router = (
      window as typeof window & {
        __TSR_ROUTER__: { navigate: (options: { to: string }) => Promise<void> }
      }
    ).__TSR_ROUTER__

    return router.navigate({ to })
  }, route)
}

function makeAccount(testId: string, kind: 'active' | 'pending') {
  const prefix = kind === 'active' ? '01SHI' : '01SHG'
  const hash = BigInt(
    `0x${createHash('sha256').update(`${kind}:${testId}`).digest('hex')}`,
  )
  const identifier = String(hash % 10n ** 21n).padStart(21, '0')
  const ipAddress = Number((hash % 254n) + 1n)

  return {
    accountId: `${prefix}${identifier}`,
    email: `handler-${kind}-${identifier}@shifu.local`,
    ipAddress: `198.51.${kind === 'active' ? '100' : '101'}.${ipAddress}`,
  }
}

async function seedAccount(
  pool: Pool,
  account: SignInHandlerAccount,
  status: 'active' | 'pending-confirmation',
) {
  await pool.query(
    `
      insert into identity_accounts (
        id, display_name, email, password_hash, status, access_version,
        time_zone, created_at, updated_at, confirmed_at, deleted_at, deletion_reason
      ) values ($1, $2, $3, $4, $5::text, 1, 'America/Sao_Paulo', now(), now(),
        case when $5::text = 'active' then now() else null end, null, null)
      on conflict (id) do update set
        display_name = excluded.display_name,
        email = excluded.email,
        password_hash = excluded.password_hash,
        status = excluded.status,
        access_version = excluded.access_version,
        confirmed_at = excluded.confirmed_at,
        deleted_at = null,
        deletion_reason = null
    `,
    [
      account.accountId,
      'Handler Test Learner',
      account.email,
      signInPasswordHash,
      status,
    ],
  )
}

async function cleanupAccount(pool: Pool, account: SignInHandlerAccount) {
  await pool.query(
    `delete from events where payload->>'account_id' = $1
    or payload->>'identity_action_token_id' in (select id from identity_account_action_tokens where account_id = $1)
    or payload->>'communication_id' in (select communication_id from identity_account_action_tokens where account_id = $1)
    or payload->>'communication_id' in (select id from communication_messages where account_id = $1)`,
    [account.accountId],
  )
  await pool.query('delete from communication_messages where account_id = $1', [
    account.accountId,
  ])
  await pool.query('delete from identity_account_action_tokens where account_id = $1', [
    account.accountId,
  ])
  await pool.query('delete from better_auth_verifications where value like $1', [
    `%${account.accountId}%`,
  ])
  await pool.query('delete from better_auth_sessions where user_id = $1', [
    account.accountId,
  ])
  await pool.query('delete from better_auth_accounts where user_id = $1', [
    account.accountId,
  ])
  await pool.query('delete from better_auth_users where id = $1', [account.accountId])
  await pool.query('delete from better_auth_rate_limits where key like $1', [
    `${account.ipAddress}%`,
  ])
  await pool.query('delete from identity_accounts where id = $1', [account.accountId])
}
