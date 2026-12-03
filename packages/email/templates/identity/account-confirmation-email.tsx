import { Button, Heading, Link, Section, Text, render } from 'react-email'

import { EmailLayout } from '../email-layout.js'
import {
  ACTION_SECTION_STYLE,
  HEADING_STYLE,
  LINK_STYLE,
  NOTE_STYLE,
  PRIMARY_BUTTON_STYLE,
  TEXT_STYLE,
} from '../email-styles.js'

export type AccountConfirmationEmailProps = {
  actionUrl: string
  displayName: string
  expiresAt: string
}

export const ACCOUNT_CONFIRMATION_SUBJECT = 'Confirme seu e-mail no Shifu'

const ACCOUNT_CONFIRMATION_PREVIEW =
  'Confirme seu e-mail para concluir seu cadastro no Shifu.'

export const AccountConfirmationEmail = ({
  actionUrl,
  displayName,
  expiresAt,
}: AccountConfirmationEmailProps) => {
  return (
    <EmailLayout preview={ACCOUNT_CONFIRMATION_PREVIEW}>
      <Heading style={HEADING_STYLE}>Confirme seu e-mail</Heading>
      <Text style={TEXT_STYLE}>Olá, {displayName}!</Text>
      <Text style={TEXT_STYLE}>
        Recebemos um cadastro no Shifu. Confirme seu e-mail para concluir o cadastro e
        começar sua jornada de aprendizagem.
      </Text>
      <Section style={ACTION_SECTION_STYLE}>
        <Button href={actionUrl} style={PRIMARY_BUTTON_STYLE}>
          Confirmar meu e-mail
        </Button>
      </Section>
      <Text style={NOTE_STYLE}>
        Por segurança, este link expira em <strong>{expiresAt}</strong>.
      </Text>
      <Text style={NOTE_STYLE}>
        Se o botão não funcionar, use o{' '}
        <Link href={actionUrl} style={LINK_STYLE}>
          link de confirmação
        </Link>
        .
      </Text>
    </EmailLayout>
  )
}

export const renderAccountConfirmationEmail = async (
  props: AccountConfirmationEmailProps,
): Promise<{ subject: string; html: string }> => {
  return {
    subject: ACCOUNT_CONFIRMATION_SUBJECT,
    html: await render(<AccountConfirmationEmail {...props} />),
  }
}
