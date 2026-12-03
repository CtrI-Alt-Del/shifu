import { useEffect, useRef, useState, type FormEvent } from 'react'
import { useForm, useStore } from '@tanstack/react-form'

import { PRIVACY_POLICY_VERSION } from '@/ui/identity/constants/privacy-policy'
import { useRegisterAccountAction } from '@/ui/identity/hooks/use-register-account-action'
import { useNavigation } from '@/ui/shared/hooks/use-navigation'

export type RegisterAgeRange = '' | 'adult' | 'teen' | 'child'

type RegisterFormValues = {
  displayName: string
  email: string
  password: string
  ageRange: RegisterAgeRange
  acceptedTerms: boolean
}

const DEFAULT_VALUES: RegisterFormValues = {
  displayName: '',
  email: '',
  password: '',
  ageRange: '',
  acceptedTerms: false,
}

export function useRegisterPage() {
  const { registerAccount } = useRegisterAccountAction()
  const { navigateTo } = useNavigation()
  const [message, setMessage] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const alertRef = useRef<HTMLDivElement>(null)
  const form = useForm({
    defaultValues: DEFAULT_VALUES,
    onSubmit: async ({ value }: { value: RegisterFormValues }) => {
      if (isSubmitting) return

      const fields = validate(value)
      const { ageRange } = value
      if (Object.keys(fields).length > 0 || ageRange === '' || ageRange === 'child') {
        for (const [name, error] of Object.entries(fields)) {
          form.setFieldMeta(name as keyof RegisterFormValues, (meta) => ({
            ...meta,
            errorMap: { onSubmit: error },
          }))
        }
        setMessage('Revise os campos destacados')
        return
      }
      setIsSubmitting(true)
      setMessage(null)
      try {
        await registerAccount({
          displayName: value.displayName,
          email: value.email,
          password: value.password,
          ageRange,
          privacyPolicyAccepted: true,
          privacyPolicyVersion: PRIVACY_POLICY_VERSION,
        })
        await navigateTo('pendingConfirmation')
      } catch {
        setMessage('Não foi possível criar sua conta agora. Tente novamente.')
      } finally {
        setIsSubmitting(false)
      }
    },
  })
  const isUnderage = useStore(form.store, (state) => state.values.ageRange === 'child')
  useEffect(() => {
    if (message) alertRef.current?.focus()
  }, [message])

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    event.stopPropagation()
    await form.handleSubmit()
  }

  function validate(values: RegisterFormValues): Record<string, string> {
    const fields: Record<string, string> = {}
    if (!values.displayName.trim()) fields.displayName = 'Informe seu nome.'
    if (!/^\S+@\S+\.\S+$/.test(values.email.trim())) {
      fields.email = 'Informe um e-mail válido.'
    }
    if (values.password.length < 8) {
      fields.password = 'A senha deve ter pelo menos 8 caracteres.'
    }
    if (!values.ageRange) fields.ageRange = 'Informe sua faixa de idade.'
    if (values.ageRange === 'child') {
      fields.ageRange = 'O Shifu não está disponível para essa idade.'
    }
    if (!values.acceptedTerms) {
      fields.acceptedTerms = 'Aceite a Política de privacidade para criar sua conta.'
    }
    return fields
  }

  return { alertRef, form, isSubmitting, isUnderage, message, submit }
}
