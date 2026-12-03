// Light theme tokens from documentation/design.md. Email clients need literal values.
const COLOR = {
  page: '#f4f1ea',
  surface: '#fcfbf8',
  divider: '#e3e2df',
  textPrimary: '#1b1915',
  textMuted: '#6a655c',
  seloFill: '#dc2f2f',
  seloText: '#b4231c',
  onSelo: '#ffffff',
}

const SANS = "'DM Sans', 'Segoe UI', system-ui, sans-serif"
const SERIF = "'Instrument Serif', Georgia, 'Times New Roman', serif"

export const BODY_STYLE = {
  backgroundColor: COLOR.page,
  color: COLOR.textPrimary,
  fontFamily: SANS,
  margin: '0',
  padding: '32px 16px',
}

export const CARD_STYLE = {
  backgroundColor: COLOR.surface,
  border: `1px solid ${COLOR.divider}`,
  borderRadius: '12px',
  padding: '32px',
}

export const BRAND_STYLE = {
  color: COLOR.textPrimary,
  fontFamily: SERIF,
  fontSize: '26px',
  fontWeight: '400',
  lineHeight: '32px',
  margin: '0 0 24px',
}

export const BRAND_MARK_STYLE = {
  color: COLOR.seloText,
}

export const DIVIDER_STYLE = {
  borderColor: COLOR.divider,
  borderTop: `1px solid ${COLOR.divider}`,
  margin: '24px 0 16px',
}

export const FOOTER_STYLE = {
  color: COLOR.textMuted,
  fontSize: '12px',
  fontWeight: '500',
  lineHeight: '16px',
  margin: '0',
}

export const HEADING_STYLE = {
  color: COLOR.textPrimary,
  fontFamily: SERIF,
  fontSize: '30px',
  fontWeight: '400',
  lineHeight: '36px',
  margin: '0 0 16px',
}

export const TEXT_STYLE = {
  color: COLOR.textPrimary,
  fontSize: '15px',
  lineHeight: '22px',
  margin: '0 0 16px',
}

export const NOTE_STYLE = {
  color: COLOR.textMuted,
  fontSize: '13px',
  lineHeight: '20px',
  margin: '0 0 12px',
}

export const LINK_STYLE = {
  color: COLOR.seloText,
  textDecorationLine: 'underline',
}

export const ACTION_SECTION_STYLE = {
  margin: '24px 0',
  textAlign: 'center' as const,
}

const BUTTON_BASE_STYLE = {
  borderRadius: '6px',
  display: 'inline-block',
  fontSize: '15px',
  fontWeight: '600',
  lineHeight: '24px',
  textDecoration: 'none',
}

export const PRIMARY_BUTTON_STYLE = {
  ...BUTTON_BASE_STYLE,
  backgroundColor: COLOR.seloFill,
  color: COLOR.onSelo,
  padding: '12px 24px',
}

// A destructive trigger is never filled and always carries an icon (design.md 3.3).
export const DESTRUCTIVE_BUTTON_STYLE = {
  ...BUTTON_BASE_STYLE,
  backgroundColor: COLOR.surface,
  border: `1px solid ${COLOR.seloText}`,
  color: COLOR.seloText,
  padding: '11px 24px',
}
