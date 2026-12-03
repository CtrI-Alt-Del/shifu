import { Button, Heading, Section, Text, render } from 'react-email'

import { EmailLayout } from '../email-layout.js'
import {
  ACTION_SECTION_STYLE,
  HEADING_STYLE,
  NOTE_STYLE,
  PRIMARY_BUTTON_STYLE,
  TEXT_STYLE,
} from '../email-styles.js'

export type GuardianAuthorizationRequestEmailProps = {
  actionUrl: string
  displayName: string
  expiresAt: string
}

export const GUARDIAN_AUTHORIZATION_REQUEST_SUBJECT =
  'Pedido de autorização para usar o Shifu'

const GUARDIAN_AUTHORIZATION_REQUEST_PREVIEW =
  'Um adolescente pediu sua autorização para usar o Shifu.'

const GUARDIAN_AUTHORIZATION_REQUEST_FOOTER = 'Esta é uma mensagem automática do Shifu.'

export const GuardianAuthorizationRequestEmail = ({
  actionUrl,
  displayName,
  expiresAt,
}: GuardianAuthorizationRequestEmailProps) => {
  return (
    <EmailLayout
      footer={GUARDIAN_AUTHORIZATION_REQUEST_FOOTER}
      preview={GUARDIAN_AUTHORIZATION_REQUEST_PREVIEW}
    >
      <Heading style={HEADING_STYLE}>Sua autorização é necessária</Heading>
      <Text style={TEXT_STYLE}>
        <strong>{displayName}</strong> criou uma conta no Shifu, informou ter entre 12 e
        17 anos e indicou o seu e-mail como o do responsável.
      </Text>
      <Text style={TEXT_STYLE}>
        A conta só poderá ser usada se você autorizar. Use o botão abaixo para autorizar
        ou recusar. Este link é válido por 7 dias e pode ser usado uma única vez.
      </Text>
      <Section style={ACTION_SECTION_STYLE}>
        <Button href={actionUrl} style={PRIMARY_BUTTON_STYLE}>
          Responder ao pedido
        </Button>
      </Section>
      <Text style={NOTE_STYLE}>
        Por segurança, este link expira em <strong>{expiresAt}</strong>.
      </Text>
      <Text style={NOTE_STYLE}>
        Se você não é responsável por essa pessoa, ignore este e-mail.
      </Text>
    </EmailLayout>
  )
}

export const renderGuardianAuthorizationRequestEmail = async (
  props: GuardianAuthorizationRequestEmailProps,
): Promise<{ subject: string; html: string }> => {
  return {
    subject: GUARDIAN_AUTHORIZATION_REQUEST_SUBJECT,
    html: await render(<GuardianAuthorizationRequestEmail {...props} />),
  }
}
