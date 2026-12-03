import type { ReactNode } from 'react'
import { Body, Container, Head, Hr, Html, Preview, Section, Text } from 'react-email'

import {
  BODY_STYLE,
  BRAND_MARK_STYLE,
  BRAND_STYLE,
  CARD_STYLE,
  DIVIDER_STYLE,
  FOOTER_STYLE,
} from './email-styles.js'

export type EmailLayoutProps = {
  children: ReactNode
  footer?: string
  preview: string
}

const CONTAINER_STYLE = {
  margin: '0 auto',
  maxWidth: '600px',
  width: '100%',
}

const DEFAULT_FOOTER =
  'Esta é uma mensagem automática do Shifu. Se você não solicitou esta ação, ignore este e-mail.'

export const EmailLayout = ({
  preview,
  children,
  footer = DEFAULT_FOOTER,
}: EmailLayoutProps) => {
  return (
    <Html lang='pt-BR' dir='ltr'>
      <Head />
      <Preview>{preview}</Preview>
      <Body lang='pt-BR' dir='ltr' style={BODY_STYLE}>
        <Container style={CONTAINER_STYLE}>
          <Section style={CARD_STYLE}>
            <Text style={BRAND_STYLE}>
              <span lang='zh-Hant' style={BRAND_MARK_STYLE}>
                師父
              </span>{' '}
              Shifu
            </Text>
            {children}
            <Hr style={DIVIDER_STYLE} />
            <Text style={FOOTER_STYLE}>{footer}</Text>
          </Section>
        </Container>
      </Body>
    </Html>
  )
}
