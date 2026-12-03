import { Button, Heading, Section, Text, render } from 'react-email'

import { EmailLayout } from '../email-layout.js'
import {
  ACTION_SECTION_STYLE,
  HEADING_STYLE,
  NOTE_STYLE,
  PRIMARY_BUTTON_STYLE,
  TEXT_STYLE,
} from '../email-styles.js'

export type PasswordRecoveryEmailProps = {
  actionUrl: string
  expiresAt: string
}

export const PASSWORD_RECOVERY_SUBJECT = 'Redefina sua senha no Shifu'

const PASSWORD_RECOVERY_PREVIEW = 'Use o link para criar uma nova senha no Shifu.'

export const PasswordRecoveryEmail = ({
  actionUrl,
  expiresAt,
}: PasswordRecoveryEmailProps) => {
  return (
    <EmailLayout preview={PASSWORD_RECOVERY_PREVIEW}>
      <Heading style={HEADING_STYLE}>Redefina sua senha</Heading>
      <Text style={TEXT_STYLE}>
        Recebemos uma solicitação para redefinir a senha da sua conta no Shifu.
      </Text>
      <Text style={TEXT_STYLE}>
        Use o botão abaixo para criar uma nova senha. Este link é válido por uma hora e
        pode ser usado uma única vez.
      </Text>
      <Section style={ACTION_SECTION_STYLE}>
        <Button href={actionUrl} style={PRIMARY_BUTTON_STYLE}>
          Redefinir minha senha
        </Button>
      </Section>
      <Text style={NOTE_STYLE}>
        Por segurança, este link expira em <strong>{expiresAt}</strong>.
      </Text>
      <Text style={NOTE_STYLE}>
        Se você não solicitou a redefinição, ignore este e-mail.
      </Text>
    </EmailLayout>
  )
}

export const renderPasswordRecoveryEmail = async (
  props: PasswordRecoveryEmailProps,
): Promise<{ subject: string; html: string }> => {
  return {
    subject: PASSWORD_RECOVERY_SUBJECT,
    html: await render(<PasswordRecoveryEmail {...props} />),
  }
}
