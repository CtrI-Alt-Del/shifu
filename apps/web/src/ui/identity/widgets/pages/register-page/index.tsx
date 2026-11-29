import { Anchor } from '@/ui/shared/widgets/components/anchor'
import { Icon } from '@/ui/shared/widgets/components/icon'
import { Button } from '@/ui/shadcn/button'
import { Checkbox } from '@/ui/shadcn/checkbox'
import { Input } from '@/ui/shadcn/input'
import { Label } from '@/ui/shadcn/label'
import { RadioGroup, RadioGroupItem } from '@/ui/shadcn/radio-group'

import { type RegisterAgeRange, useRegisterPage } from './use-register-page'

const AGE_RANGE_OPTIONS: { label: string; value: RegisterAgeRange }[] = [
  { label: '18 anos ou mais', value: 'adult' },
  { label: 'De 12 a 17 anos', value: 'teen' },
  { label: 'Menos de 12 anos', value: 'child' },
]

export const RegisterPage = () => {
  const { alertRef, form, isSubmitting, isUnderage, message, submit } = useRegisterPage()

  return (
    <div className='relative isolate flex min-h-dvh w-full items-center justify-center overflow-x-hidden px-5 py-8 sm:py-12'>
      <main className='relative z-10 flex w-full max-w-[440px] flex-col rounded-2xl border border-border bg-card p-6 sm:p-8'>
        <div className='mb-8 text-center'>
          <p className='font-serif text-3xl leading-none text-foreground'>
            Shifu <span className='text-primary'>師</span>
          </p>
          <h1 className='mt-8 font-serif text-3xl font-normal text-foreground'>
            Criar conta
          </h1>
        </div>
        <form
          aria-label='Criar conta no Shifu'
          className='flex flex-col gap-5'
          noValidate
          onSubmit={submit}
        >
          <form.Field name='displayName'>
            {(field) => (
              <div className='flex flex-col gap-2'>
                <Label htmlFor='register-name'>Nome de exibição</Label>
                <Input
                  autoComplete='name'
                  disabled={isSubmitting}
                  id='register-name'
                  name={field.name}
                  onBlur={field.handleBlur}
                  onChange={(event) => field.handleChange(event.target.value)}
                  required
                  value={field.state.value}
                />
                {field.state.meta.errors[0] && (
                  <p className='text-sm text-selo-text'>
                    {String(field.state.meta.errors[0])}
                  </p>
                )}
              </div>
            )}
          </form.Field>
          <form.Field name='email'>
            {(field) => (
              <div className='flex flex-col gap-2'>
                <Label htmlFor='register-email'>E-mail</Label>
                <Input
                  autoComplete='email'
                  disabled={isSubmitting}
                  id='register-email'
                  name={field.name}
                  onBlur={field.handleBlur}
                  onChange={(event) => field.handleChange(event.target.value)}
                  placeholder='voce@exemplo.com'
                  required
                  type='email'
                  value={field.state.value}
                />
                {field.state.meta.errors[0] && (
                  <p className='text-sm text-selo-text'>
                    {String(field.state.meta.errors[0])}
                  </p>
                )}
              </div>
            )}
          </form.Field>
          <form.Field name='password'>
            {(field) => (
              <div className='flex flex-col gap-2'>
                <Label htmlFor='register-password'>Senha</Label>
                <Input
                  autoComplete='new-password'
                  disabled={isSubmitting}
                  id='register-password'
                  minLength={8}
                  name={field.name}
                  onBlur={field.handleBlur}
                  onChange={(event) => field.handleChange(event.target.value)}
                  required
                  type='password'
                  value={field.state.value}
                />
                <p className='text-sm text-muted-foreground'>
                  Use pelo menos 8 caracteres.
                </p>
                {field.state.meta.errors[0] && (
                  <p className='text-sm text-selo-text'>
                    {String(field.state.meta.errors[0])}
                  </p>
                )}
              </div>
            )}
          </form.Field>
          <form.Field name='ageRange'>
            {(field) => (
              <fieldset
                aria-describedby={
                  field.state.value === 'child'
                    ? 'register-age-unavailable'
                    : field.state.meta.errors[0]
                      ? 'register-age-error'
                      : undefined
                }
                className='flex flex-col gap-2'
                disabled={isSubmitting}
              >
                <legend className='mb-2 text-sm font-medium text-foreground'>
                  Qual é a sua idade?
                </legend>
                <RadioGroup
                  className='flex flex-col gap-2'
                  name={field.name}
                  onValueChange={(value) => field.handleChange(value as RegisterAgeRange)}
                  value={field.state.value}
                >
                  {AGE_RANGE_OPTIONS.map((option) => (
                    <RadioGroupItem
                      key={option.value}
                      label={option.label}
                      value={option.value}
                    />
                  ))}
                </RadioGroup>
                {field.state.value === 'teen' && (
                  <p className='text-sm text-secondary-foreground'>
                    Depois que você confirmar seu e-mail, um responsável precisará
                    autorizar seu uso do Shifu.
                  </p>
                )}
                {field.state.value === 'child' && (
                  <output
                    className='flex flex-col gap-1 rounded-md border border-primary bg-accent px-4 py-3'
                    id='register-age-unavailable'
                  >
                    <span className='block font-semibold text-selo-text'>
                      O Shifu não está disponível para essa idade.
                    </span>
                    <span className='block text-sm text-secondary-foreground'>
                      Converse com um responsável sobre o seu estudo. Nenhuma conta será
                      criada.
                    </span>
                  </output>
                )}
                {field.state.value !== 'child' && field.state.meta.errors[0] && (
                  <p className='text-sm text-selo-text' id='register-age-error'>
                    {String(field.state.meta.errors[0])}
                  </p>
                )}
              </fieldset>
            )}
          </form.Field>
          <form.Field name='acceptedTerms'>
            {(field) => (
              <div className='flex flex-col gap-2'>
                <Checkbox
                  aria-describedby={
                    field.state.meta.errors[0] ? 'register-terms-error' : undefined
                  }
                  aria-invalid={field.state.meta.errors[0] ? true : undefined}
                  checked={field.state.value}
                  className={field.state.meta.errors[0] ? 'border-selo-text!' : ''}
                  disabled={isSubmitting}
                  label='Li e aceito a Política de privacidade.'
                  name={field.name}
                  onCheckedChange={(checked) => field.handleChange(checked)}
                />
                {field.state.meta.errors[0] && (
                  <p className='text-sm text-selo-text' id='register-terms-error'>
                    {String(field.state.meta.errors[0])}
                  </p>
                )}
              </div>
            )}
          </form.Field>
          {message && (
            <div
              aria-live='assertive'
              className='flex items-start gap-2 rounded-md border border-selo-text bg-accent px-3 py-2 text-sm text-selo-text'
              ref={alertRef}
              role='alert'
              tabIndex={-1}
            >
              <Icon className='mt-0.5 shrink-0' name='circle-alert' size={16} />
              <span>{message}</span>
            </div>
          )}
          <Button
            aria-busy={isSubmitting}
            disabled={isSubmitting || isUnderage}
            type='submit'
          >
            {isSubmitting && (
              <Icon className='animate-spin' name='loader-circle' size={16} />
            )}
            {isSubmitting ? 'Criando conta...' : 'Criar conta'}
          </Button>
        </form>
        <p className='mt-6 text-center text-sm text-muted-foreground'>
          Já tem uma conta?{' '}
          <Anchor
            className='min-h-11 rounded-md px-1 py-3 underline-offset-4 hover:text-foreground hover:underline'
            route='login'
          >
            Entrar
          </Anchor>
        </p>
        <p className='mt-4 text-center text-sm text-muted-foreground'>
          Saiba como tratamos seus dados na{' '}
          <Anchor
            className='min-h-11 rounded-md px-1 py-3 text-jade-text underline decoration-jade-text/60 underline-offset-4 hover:decoration-jade-text focus-visible:outline focus-visible:outline-2 focus-visible:outline-selo-text'
            route='privacy'
          >
            Política de privacidade
          </Anchor>
          .
        </p>
      </main>
    </div>
  )
}
