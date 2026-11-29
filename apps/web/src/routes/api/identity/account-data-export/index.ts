import { createFileRoute } from '@tanstack/react-router'

import { AccountDataExportServerProvider } from '@/provision/auth/account-data-export-server-provider'

const { handleAccountDataExport } = AccountDataExportServerProvider()

export const Route = createFileRoute('/api/identity/account-data-export/')({
  server: {
    handlers: {
      GET: ({ request, context }) => handleAccountDataExport(request, context),
    },
  },
})
