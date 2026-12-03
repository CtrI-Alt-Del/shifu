import { Button, Heading, Section, Text, render } from 'react-email'

import { EmailLayout } from '../email-layout.js'
import {
  ACTION_SECTION_STYLE,
  DESTRUCTIVE_BUTTON_STYLE,
  HEADING_STYLE,
  NOTE_STYLE,
  TEXT_STYLE,
} from '../email-styles.js'

export type GuardianAuthorizationConfirmationEmailProps = {
  actionUrl: string
  displayName: string
}

export const GUARDIAN_AUTHORIZATION_CONFIRMATION_SUBJECT =
  'Autorização registrada no Shifu'

const GUARDIAN_AUTHORIZATION_CONFIRMATION_PREVIEW =
  'Guarde este e-mail para poder revogar a autorização.'

const GUARDIAN_AUTHORIZATION_CONFIRMATION_FOOTER =
  'Esta é uma mensagem automática do Shifu.'

export const GuardianAuthorizationConfirmationEmail = ({
  actionUrl,
  displayName,
}: GuardianAuthorizationConfirmationEmailProps) => {
  return (
    <EmailLayout
      footer={GUARDIAN_AUTHORIZATION_CONFIRMATION_FOOTER}
      preview={GUARDIAN_AUTHORIZATION_CONFIRMATION_PREVIEW}
    >
      <Heading style={HEADING_STYLE}>Autorização registrada</Heading>
      <Text style={TEXT_STYLE}>
        Você autorizou <strong>{displayName}</strong> a usar o Shifu.
      </Text>
      <Text style={TEXT_STYLE}>
        Guarde este e-mail. Se quiser retirar a autorização, use o botão abaixo. O link
        vale enquanto a conta existir.
      </Text>
      <Section style={ACTION_SECTION_STYLE}>
        <Button href={actionUrl} style={DESTRUCTIVE_BUTTON_STYLE}>
          <span aria-hidden='true'>✕{'\u2003'}</span>
          Revogar autorização
        </Button>
      </Section>
      <Text style={NOTE_STYLE}>
        Revogar a autorização encerra a conta e os dados serão eliminados.
      </Text>
    </EmailLayout>
  )
}

export const renderGuardianAuthorizationConfirmationEmail = async (
  props: GuardianAuthorizationConfirmationEmailProps,
): Promise<{ subject: string; html: string }> => {
  return {
    subject: GUARDIAN_AUTHORIZATION_CONFIRMATION_SUBJECT,
    html: await render(<GuardianAuthorizationConfirmationEmail {...props} />),
  }
}
