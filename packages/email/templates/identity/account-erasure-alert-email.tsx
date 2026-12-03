import { Heading, Text, render } from 'react-email'

import { EmailLayout } from '../email-layout.js'
import { HEADING_STYLE, TEXT_STYLE } from '../email-styles.js'

export type AccountErasureAlertEmailProps = {
  erasureId: string
  module: string
  failureCode: string
  closedAt: string
  dueAt: string
}

export const ACCOUNT_ERASURE_ALERT_SUBJECT =
  'Alerta de limpeza de conta pendente no Shifu'

export const ACCOUNT_ERASURE_ALERT_TEXT = [
  'Uma limpeza de dados de conta ultrapassou o prazo de 24 horas.',
  'Identificador da eliminação: {{erasure_id}}',
  'Módulo: {{module}}',
  'Falha: {{failure_code}}',
  'Encerramento: {{closed_at}}',
  'Prazo: {{due_at}}',
].join('\n')

const ALERT_PREVIEW = 'Uma limpeza de dados de conta ultrapassou o prazo de 24 horas.'

export const AccountErasureAlertEmail = ({
  erasureId,
  module,
  failureCode,
  closedAt,
  dueAt,
}: AccountErasureAlertEmailProps) => {
  return (
    <EmailLayout preview={ALERT_PREVIEW}>
      <Heading style={HEADING_STYLE}>Limpeza de conta pendente</Heading>
      <Text style={TEXT_STYLE}>
        Uma limpeza de dados de conta ultrapassou o prazo de 24 horas.
      </Text>
      <Text style={TEXT_STYLE}>
        Identificador da eliminação: {erasureId}
        <br />
        Módulo: {module}
        <br />
        Falha: {failureCode}
        <br />
        Encerramento: {closedAt}
        <br />
        Prazo: {dueAt}
      </Text>
    </EmailLayout>
  )
}

export const renderAccountErasureAlertEmail = async (
  props: AccountErasureAlertEmailProps,
): Promise<{ subject: string; html: string }> => {
  return {
    subject: ACCOUNT_ERASURE_ALERT_SUBJECT,
    html: await render(<AccountErasureAlertEmail {...props} />),
  }
}
