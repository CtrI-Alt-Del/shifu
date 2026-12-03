import { expect, test } from '../playwright'

import {
  IdentityDisplayNameFaker,
  IdentityRegistrationDataFaker,
} from '../../src/core/identity/fakers'
import { PRIVACY_POLICY_VERSION } from '../../src/ui/identity/constants/privacy-policy'

test.describe('RegisterPage route with mocked transport', () => {
  test('renders the public form without horizontal overflow at a narrow viewport', async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 812 })

    await page.goto('/register/')

    await expect(
      page.getByRole('heading', { level: 1, name: 'Criar conta' }),
    ).toBeVisible()
    await expect(page.getByRole('textbox', { name: 'Nome de exibição' })).toBeVisible()
    await expect(page.getByRole('textbox', { name: 'E-mail' })).toBeVisible()
    await expect(page.getByRole('textbox', { name: 'Senha' })).toBeVisible()
    await expect(page.getByText('Use pelo menos 8 caracteres.')).toBeVisible()
    await expect(page.getByRole('link', { name: 'Entrar' })).toHaveAttribute(
      'href',
      '/login',
    )
    const privacyLink = page.getByRole('link', { name: 'Política de privacidade' })
    await expect(privacyLink).toHaveAttribute('href', '/privacy')
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(375)
    await privacyLink.click()
    await expect(page).toHaveURL(/\/privacy\/?$/)
    await expect(
      page.getByRole('heading', {
        level: 1,
        name: 'Política de privacidade',
      }),
    ).toBeVisible()
  })

  test('preserves valid input and announces client validation failures', async ({
    page,
  }) => {
    const displayName = IdentityDisplayNameFaker.fake()

    await page.goto('/register/')
    await expect(page.locator('body')).toHaveAttribute('data-hydrated', 'true', {
      timeout: 30_000,
    })
    await page.getByRole('textbox', { name: 'Nome de exibição' }).fill(displayName)
    await page.getByRole('textbox', { name: 'E-mail' }).fill('invalid-email')
    await page.getByRole('button', { name: 'Criar conta' }).click()

    await expect(page.getByRole('alert')).toHaveText('Revise os campos destacados')
    await expect(page.getByRole('textbox', { name: 'Nome de exibição' })).toHaveValue(
      displayName,
    )
    await expect(page.getByRole('textbox', { name: 'E-mail' })).toHaveValue(
      'invalid-email',
    )
    await expect(page.getByText('Informe um e-mail válido.')).toBeVisible()
    await expect(page.getByText('Informe sua faixa de idade.')).toBeVisible()
    await expect(
      page.getByText('Aceite a Política de privacidade para criar sua conta.'),
    ).toBeVisible()
  })

  test('blocks sign-up without a request when the user is under 12', async ({ page }) => {
    let registrationRequests = 0
    await page.route('**/api/auth/register/identity', async (route) => {
      registrationRequests += 1
      await route.abort()
    })

    await page.goto('/register/')
    await expect(page.locator('body')).toHaveAttribute('data-hydrated', 'true', {
      timeout: 30_000,
    })
    const childRange = page.getByRole('radio', { name: 'Menos de 12 anos' })
    await childRange.locator('..').click()
    await expect(childRange).toBeChecked()

    await expect(page.getByRole('status')).toContainText(
      'O Shifu não está disponível para essa idade.',
    )
    await expect(page.getByRole('button', { name: 'Criar conta' })).toBeDisabled()

    const teenRange = page.getByRole('radio', { name: 'De 12 a 17 anos' })
    await teenRange.locator('..').click()
    await expect(
      page.getByText(
        'Depois que você confirmar seu e-mail, um responsável precisará autorizar seu uso do Shifu.',
      ),
    ).toBeVisible()
    await expect(page.getByRole('button', { name: 'Criar conta' })).toBeEnabled()
    expect(registrationRequests).toBe(0)
  })

  test('posts registration credentials only to the same-origin BFF and continues pending', async ({
    page,
  }) => {
    const registration = IdentityRegistrationDataFaker.fake()
    const password = 'password-123'
    let requestBody: unknown

    await page.route('**/api/auth/register/identity', async (route) => {
      requestBody = route.request().postDataJSON()
      await route.fulfill({
        body: JSON.stringify({ redirectTo: '/pending-confirmation' }),
        contentType: 'application/json',
        status: 200,
      })
    })

    await page.goto('/register/')
    await expect(page.locator('body')).toHaveAttribute('data-hydrated', 'true', {
      timeout: 30_000,
    })
    await page
      .getByRole('textbox', { name: 'Nome de exibição' })
      .fill(registration.displayName)
    await page.getByRole('textbox', { name: 'E-mail' }).fill(registration.email)
    await page.getByRole('textbox', { name: 'Senha' }).fill(password)
    const teenRange = page.getByRole('radio', { name: 'De 12 a 17 anos' })
    const terms = page.getByRole('checkbox', {
      name: 'Li e aceito a Política de privacidade.',
    })
    await teenRange.locator('..').click()
    await terms.locator('..').click()
    await expect(teenRange).toBeChecked()
    await expect(terms).toBeChecked()
    await page.getByRole('button', { name: 'Criar conta' }).click()

    await expect(page).toHaveURL(/\/pending-confirmation\/?$/)
    expect(requestBody).toEqual({
      displayName: registration.displayName,
      email: registration.email,
      password,
      ageRange: 'teen',
      privacyPolicyAccepted: true,
      privacyPolicyVersion: PRIVACY_POLICY_VERSION,
    })
  })
})
