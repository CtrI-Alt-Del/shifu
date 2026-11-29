import { useState } from 'react'

export const ACCOUNT_DATA_EXPORT_URL = '/api/identity/account-data-export'
const FALLBACK_FILENAME = 'shifu-meus-dados.xlsx'
const UNAVAILABLE_MESSAGE = 'Não foi possível gerar seus dados agora. Tente novamente.'

function filenameFrom(response: Response): string {
  const disposition = response.headers.get('Content-Disposition') ?? ''
  return disposition.match(/filename="([^"]+)"/)?.[1] ?? FALLBACK_FILENAME
}

async function failureMessageFrom(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { message?: unknown }
    return typeof body.message === 'string' ? body.message : UNAVAILABLE_MESSAGE
  } catch {
    return UNAVAILABLE_MESSAGE
  }
}

export function useExportAccountDataAction() {
  const [isExporting, setIsExporting] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)

  async function exportAccountData() {
    setIsExporting(true)
    setErrorMessage(null)
    try {
      const response = await fetch(ACCOUNT_DATA_EXPORT_URL, {
        credentials: 'same-origin',
        cache: 'no-store',
      })
      if (!response.ok) {
        setErrorMessage(await failureMessageFrom(response))
        return
      }
      const url = URL.createObjectURL(await response.blob())
      try {
        const link = document.createElement('a')
        link.href = url
        link.download = filenameFrom(response)
        document.body.append(link)
        link.click()
        link.remove()
      } finally {
        URL.revokeObjectURL(url)
      }
    } catch {
      setErrorMessage(UNAVAILABLE_MESSAGE)
    } finally {
      setIsExporting(false)
    }
  }

  return { isExporting, errorMessage, exportAccountData }
}
