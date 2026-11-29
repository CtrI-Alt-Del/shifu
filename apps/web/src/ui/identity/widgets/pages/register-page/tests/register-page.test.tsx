import { createRef, type ReactNode } from 'react'

import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { ROUTES } from '@/constants/routes'
import type { AnchorProps } from '@/ui/shared/widgets/components/anchor'

import { RegisterPage } from '..'
import { useRegisterPage } from '../use-register-page'

vi.mock('../use-register-page', () => ({ useRegisterPage: vi.fn() }))

vi.mock('@/ui/shared/widgets/components/anchor', () => ({
  Anchor: ({ children, route, ...props }: AnchorProps) => (
    <a href={ROUTES[route]} {...props}>
      {typeof children === 'function' ? children({ isActive: false }) : children}
    </a>
  ),
}))

const useRegisterPageMock = vi.mocked(useRegisterPage)
const fieldChangeMocks = new Map<string, ReturnType<typeof vi.fn>>()

function createPageState(overrides: Record<string, unknown> = {}) {
  return {
    alertRef: createRef<HTMLDivElement>(),
    form: {
      Field: ({
        children,
        name,
      }: {
        children: (field: {
          handleBlur: () => void
          handleChange: (value: string) => void
          name: string
          state: { meta: { errors: unknown[] }; value: string }
        }) => ReactNode
        name: string
      }) => {
        const handleChange = vi.fn()
        fieldChangeMocks.set(name, handleChange)
        return children({
          handleBlur: vi.fn(),
          handleChange,
          name,
          state: { meta: { errors: [] }, value: '' },
        })
      },
    },
    isSubmitting: false,
    isUnderage: false,
    message: null,
    submit: vi.fn((event: React.FormEvent<HTMLFormElement>) => event.preventDefault()),
    ...overrides,
  } as unknown as ReturnType<typeof useRegisterPage>
}

function createFieldState(
  values: Record<string, unknown>,
  errors: Record<string, string> = {},
) {
  return {
    Field: ({
      children,
      name,
    }: {
      children: (field: {
        handleBlur: () => void
        handleChange: (value: unknown) => void
        name: string
        state: { meta: { errors: unknown[] }; value: unknown }
      }) => ReactNode
      name: string
    }) =>
      children({
        handleBlur: vi.fn(),
        handleChange: vi.fn(),
        name,
        state: {
          meta: { errors: errors[name] ? [errors[name]] : [] },
          value: name in values ? values[name] : name === 'acceptedTerms' ? false : '',
        },
      }),
  }
}

describe('RegisterPage', () => {
  afterEach(cleanup)

  beforeEach(() => {
    fieldChangeMocks.clear()
    useRegisterPageMock.mockReturnValue(createPageState())
  })

  it('renders public fields, password guidance, and the canonical login link', () => {
    render(<RegisterPage />)

    const fieldInputs = [
      { label: 'Nome de exibição', name: 'displayName', value: 'Ana' },
      { label: 'E-mail', name: 'email', value: 'ana@example.com' },
      { label: 'Senha', name: 'password', value: 'senha-segura' },
    ]
    for (const field of fieldInputs) {
      fireEvent.change(screen.getByLabelText(field.label), {
        target: { value: field.value },
      })
      expect(fieldChangeMocks.get(field.name)).toHaveBeenCalledWith(field.value)
    }

    expect(screen.getByRole('heading', { name: 'Criar conta' })).toBeVisible()
    expect(screen.getByRole('textbox', { name: 'Nome de exibição' })).toBeEnabled()
    expect(screen.getByRole('textbox', { name: 'E-mail' })).toHaveAttribute(
      'type',
      'email',
    )
    expect(screen.getByLabelText('Senha')).toHaveAttribute('minLength', '8')
    expect(screen.getByText('Use pelo menos 8 caracteres.')).toBeVisible()
    expect(screen.getByRole('link', { name: 'Entrar' })).toHaveAttribute(
      'href',
      ROUTES.login,
    )
    expect(screen.getByRole('link', { name: 'Política de privacidade' })).toHaveAttribute(
      'href',
      ROUTES.privacy,
    )
  })

  it('renders field and submission errors returned by the page hook', () => {
    useRegisterPageMock.mockReturnValue(
      createPageState({
        form: {
          Field: ({
            children,
            name,
          }: {
            children: (field: {
              handleBlur: () => void
              handleChange: (value: string) => void
              name: string
              state: { meta: { errors: unknown[] }; value: string }
            }) => ReactNode
            name: string
          }) =>
            children({
              handleBlur: vi.fn(),
              handleChange: vi.fn(),
              name,
              state: {
                meta: {
                  errors:
                    name === 'displayName'
                      ? ['Informe seu nome.']
                      : name === 'email'
                        ? ['Informe um e-mail válido.']
                        : name === 'password'
                          ? ['A senha não atende aos requisitos.']
                          : [],
                },
                value: '',
              },
            }),
        },
        message: 'Revise os campos destacados',
      }),
    )

    render(<RegisterPage />)

    expect(screen.getByRole('alert')).toHaveTextContent('Revise os campos destacados')
    expect(screen.getByText('Informe seu nome.')).toBeVisible()
    expect(screen.getByText('Informe um e-mail válido.')).toBeVisible()
    expect(screen.getByText('A senha não atende aos requisitos.')).toBeVisible()
  })

  it('asks for an age range and the terms acceptance', () => {
    render(<RegisterPage />)

    expect(screen.getByRole('group', { name: 'Qual é a sua idade?' })).toBeVisible()
    fireEvent.click(screen.getByRole('radio', { name: 'De 12 a 17 anos' }))
    expect(fieldChangeMocks.get('ageRange')).toHaveBeenCalledWith('teen')

    fireEvent.click(
      screen.getByRole('checkbox', {
        name: 'Li e aceito a Política de privacidade.',
      }),
    )
    expect(fieldChangeMocks.get('acceptedTerms')).toHaveBeenCalledWith(true)
  })

  it('tells a teenager that a guardian should follow their use', () => {
    useRegisterPageMock.mockReturnValue(
      createPageState({ form: createFieldState({ ageRange: 'teen' }) }),
    )

    render(<RegisterPage />)

    expect(screen.getByRole('radio', { name: 'De 12 a 17 anos' })).toBeChecked()
    expect(
      screen.getByText(
        'Depois que você confirmar seu e-mail, um responsável precisará autorizar seu uso do Shifu.',
      ),
    ).toBeVisible()
    expect(screen.getByRole('button', { name: 'Criar conta' })).toBeEnabled()
  })

  it('blocks sign-up for a child under 12', () => {
    useRegisterPageMock.mockReturnValue(
      createPageState({
        form: createFieldState(
          { acceptedTerms: true, ageRange: 'child' },
          { ageRange: 'O Shifu não está disponível para essa idade.' },
        ),
        isUnderage: true,
      }),
    )

    render(<RegisterPage />)

    expect(screen.getByRole('radio', { name: 'Menos de 12 anos' })).toBeChecked()
    expect(screen.getByRole('status')).toHaveTextContent(
      'O Shifu não está disponível para essa idade.',
    )
    expect(screen.getByRole('status')).toHaveTextContent('Nenhuma conta será criada.')
    expect(screen.getByRole('group', { name: 'Qual é a sua idade?' })).toHaveAttribute(
      'aria-describedby',
      'register-age-unavailable',
    )
    expect(screen.getByRole('button', { name: 'Criar conta' })).toBeDisabled()
  })

  it('shows the age and privacy policy errors next to their fields', () => {
    useRegisterPageMock.mockReturnValue(
      createPageState({
        form: createFieldState(
          {},
          {
            acceptedTerms: 'Aceite a Política de privacidade para criar sua conta.',
            ageRange: 'Informe sua faixa de idade.',
          },
        ),
      }),
    )

    render(<RegisterPage />)

    expect(screen.getByText('Informe sua faixa de idade.')).toBeVisible()
    expect(
      screen.getByText('Aceite a Política de privacidade para criar sua conta.'),
    ).toBeVisible()
    expect(
      screen.getByRole('checkbox', { name: 'Li e aceito a Política de privacidade.' }),
    ).toHaveAttribute('aria-invalid', 'true')
  })

  it('disables fields and delegates submission while registration is pending', () => {
    const pageState = createPageState({ isSubmitting: true })
    useRegisterPageMock.mockReturnValue(pageState)

    render(<RegisterPage />)
    fireEvent.submit(screen.getByRole('form', { name: 'Criar conta no Shifu' }))

    expect(screen.getByRole('button', { name: /Criando conta/ })).toBeDisabled()
    expect(screen.getByLabelText('Nome de exibição')).toBeDisabled()
    expect(screen.getByLabelText('E-mail')).toBeDisabled()
    expect(screen.getByLabelText('Senha')).toBeDisabled()
    expect(screen.getByRole('radio', { name: '18 anos ou mais' })).toBeDisabled()
    expect(
      screen.getByRole('checkbox', {
        name: 'Li e aceito a Política de privacidade.',
      }),
    ).toBeDisabled()
    expect(pageState.submit).toHaveBeenCalledOnce()
  })
})
