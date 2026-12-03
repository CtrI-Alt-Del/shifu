import { Heading, Text, render } from 'react-email'

import { EmailLayout } from '../email-layout.js'
import { HEADING_STYLE, TEXT_STYLE } from '../email-styles.js'

export type AccountClosureNoticeEmailProps = {
  displayName: string
}

export const ACCOUNT_CLOSURE_NOTICE_SUBJECT = 'Sua conta no Shifu foi encerrada'

const ACCOUNT_CLOSURE_NOTICE_PREVIEW =
  'Sua conta foi encerrada e os dados serão eliminados.'

const ACCOUNT_CLOSURE_NOTICE_FOOTER = 'Esta é uma mensagem automática do Shifu.'

export const AccountClosureNoticeEmail = ({
  displayName,
}: AccountClosureNoticeEmailProps) => {
  return (
    <EmailLayout
      footer={ACCOUNT_CLOSURE_NOTICE_FOOTER}
      preview={ACCOUNT_CLOSURE_NOTICE_PREVIEW}
    >
      <Heading style={HEADING_STYLE}>Sua conta foi encerrada</Heading>
      <Text style={TEXT_STYLE}>
        Olá, <strong>{displayName}</strong>.
      </Text>
      <Text style={TEXT_STYLE}>
        Sua conta no Shifu foi encerrada porque o responsável não permitiu ou retirou o
        uso.
      </Text>
      <Text style={TEXT_STYLE}>Os dados da conta serão eliminados.</Text>
    </EmailLayout>
  )
}

export const renderAccountClosureNoticeEmail = async (
  props: AccountClosureNoticeEmailProps,
): Promise<{ subject: string; html: string }> => {
  return {
    subject: ACCOUNT_CLOSURE_NOTICE_SUBJECT,
    html: await render(<AccountClosureNoticeEmail {...props} />),
  }
}
