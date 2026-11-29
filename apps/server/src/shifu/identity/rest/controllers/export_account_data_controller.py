from typing import Annotated

from fastapi import APIRouter, Depends
from starlette.responses import Response

from shifu.identity.core.interfaces import (
    AccountDataWorkbookProvider,
    IdentityDatabase,
)
from shifu.identity.core.use_cases import ExportAccountDataUseCase
from shifu.identity.pipes import IdentityPipe
from shifu.shared.core.domain.structures import AuthenticatedUser
from shifu.shared.core.interfaces import AccountDataExportProvider, ClockProvider

XLSX_MEDIA_TYPE = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'


class ExportAccountDataController:
    @staticmethod
    def handle(router: APIRouter) -> None:
        @router.get(
            '/accounts/me/data-export',
            status_code=200,
            response_class=Response,
            responses={200: {'content': {XLSX_MEDIA_TYPE: {}}}},
        )
        def _(
            _: Annotated[None, Depends(IdentityPipe.require_bff)],
            user: Annotated[
                AuthenticatedUser, Depends(IdentityPipe.get_authenticated_user)
            ],
            database: Annotated[IdentityDatabase, Depends(IdentityPipe.get_database)],
            providers: Annotated[
                dict[str, AccountDataExportProvider],
                Depends(IdentityPipe.get_account_data_export_providers),
            ],
            workbook: Annotated[
                AccountDataWorkbookProvider,
                Depends(IdentityPipe.get_account_data_workbook_provider),
            ],
            clock: Annotated[ClockProvider, Depends(IdentityPipe.get_clock_provider)],
        ) -> Response:
            content = ExportAccountDataUseCase(
                database, providers, workbook, clock
            ).execute(user)
            filename = f'shifu-meus-dados-{clock.now().date().isoformat()}.xlsx'
            return Response(
                content,
                media_type=XLSX_MEDIA_TYPE,
                headers={
                    'Cache-Control': 'no-store',
                    'Content-Disposition': f'attachment; filename="{filename}"',
                },
            )
