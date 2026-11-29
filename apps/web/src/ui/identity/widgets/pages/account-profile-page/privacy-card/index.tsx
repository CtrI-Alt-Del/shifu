import {
  PRIVACY_CONTACT_EMAIL,
  PRIVACY_CONTACT_MAILTO,
} from '@/ui/identity/constants/privacy-contact'
import { Anchor } from '@/ui/shared/widgets/components/anchor'
import { useExportAccountDataAction } from './use-export-account-data-action'

const ACTION_CLASS_NAME =
  'inline-flex min-h-11 items-center justify-center rounded-md border border-control-border px-4 text-sm font-semibold hover:bg-muted disabled:cursor-not-allowed disabled:opacity-60'

export const PrivacyCard = () => {
  const { isExporting, errorMessage, exportAccountData } = useExportAccountDataAction()

  return (
    <section
      className='rounded-lg border border-border bg-card p-6'
      aria-labelledby='privacy-title'
    >
      <h2 id='privacy-title' className='text-base font-semibold'>
        Seus dados e privacidade
      </h2>
      <p className='mt-4 text-sm leading-6 text-muted-foreground'>
        Leia a Política de privacidade para entender como seus dados são usados. Baixe uma
        cópia dos seus dados em planilha. Para pedir correção ou exercer outros direitos,
        entre em contato com a equipe.
      </p>
      <div className='mt-4 flex flex-wrap gap-3'>
        <button
          type='button'
          className={ACTION_CLASS_NAME}
          disabled={isExporting}
          aria-busy={isExporting}
          onClick={exportAccountData}
        >
          {isExporting ? 'Gerando planilha…' : 'Baixar meus dados'}
        </button>
        <Anchor route='privacy' className={ACTION_CLASS_NAME}>
          Consultar política de privacidade
        </Anchor>
        <a href={PRIVACY_CONTACT_MAILTO} className={ACTION_CLASS_NAME}>
          Solicitar atendimento
        </a>
      </div>
      {errorMessage && (
        <p role='alert' className='mt-3 text-sm text-destructive'>
          {errorMessage}
        </p>
      )}
      <p className='mt-4 text-xs leading-6 text-muted-foreground'>
        A planilha traz uma aba para cada tipo de dado. O botão de atendimento abre seu
        aplicativo de e-mail. Você completa a mensagem e envia. Se preferir, copie o
        endereço abaixo:
      </p>
      <p className='mt-3 break-all text-sm font-semibold'>{PRIVACY_CONTACT_EMAIL}</p>
    </section>
  )
}
