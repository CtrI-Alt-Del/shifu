import { HTTP_STATUS_CODE } from '@/constants/http-status-code'
import { SERVER_ENV } from '@/constants/server-env'
import { RestError } from '@/core/errors/rest-error'
import type { RequestTelemetryContext } from '@/core/shared/interfaces/request-telemetry-context'
import { getBetterAuthProvider } from '@/provision/auth/better-auth/better-auth-provider'
import { createServerRequestClient } from '@/rest/axios/server-request-client'
import { IdentityService } from '@/rest/services/identity-service'

export const ACCOUNT_DATA_EXPORT_MEDIA_TYPE =
  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'

const RESPONSE_HEADERS = {
  'Cache-Control': 'private, no-store',
  'X-Content-Type-Options': 'nosniff',
}
const FILENAME_PATTERN = /^shifu-meus-dados-\d{4}-\d{2}-\d{2}\.xlsx$/

export const AccountDataExportServerProvider = () => {
  async function handleAccountDataExport(
    request: Request,
    context?: RequestTelemetryContext,
  ): Promise<Response> {
    const access = context
      ? await getBetterAuthProvider().getCurrentAccess(request, context.requestId)
      : await getBetterAuthProvider().getCurrentAccess(request)
    if (!access)
      return jsonFailure(
        HTTP_STATUS_CODE.unauthorized,
        'Sua sessão expirou. Entre de novo para baixar seus dados.',
      )

    try {
      const service = IdentityService(
        createServerRequestClient(context, { baseUrl: SERVER_ENV.shifuServerAppUrl }),
      )
      const result = await service.exportAccountData(access.accessToken, request.signal)
      return new Response(result.body, {
        status: HTTP_STATUS_CODE.ok,
        headers: {
          ...RESPONSE_HEADERS,
          'Content-Type': ACCOUNT_DATA_EXPORT_MEDIA_TYPE,
          'Content-Disposition': `attachment; filename="${filenameFrom(
            result.headers['content-disposition'],
          )}"`,
        },
      })
    } catch (error) {
      if (
        error instanceof RestError &&
        error.statusCode === HTTP_STATUS_CODE.unauthorized
      )
        return jsonFailure(
          HTTP_STATUS_CODE.unauthorized,
          'Sua sessão expirou. Entre de novo para baixar seus dados.',
        )
      return jsonFailure(
        HTTP_STATUS_CODE.serviceUnavailable,
        'Não foi possível gerar seus dados agora. Tente novamente.',
      )
    }
  }

  function filenameFrom(disposition: string | undefined): string {
    const filename = disposition?.match(/filename="([^"]+)"/)?.[1]
    return filename && FILENAME_PATTERN.test(filename)
      ? filename
      : 'shifu-meus-dados.xlsx'
  }

  function jsonFailure(statusCode: number, message: string): Response {
    return new Response(JSON.stringify({ message }), {
      status: statusCode,
      headers: { ...RESPONSE_HEADERS, 'Content-Type': 'application/json' },
    })
  }

  return { handleAccountDataExport }
}
