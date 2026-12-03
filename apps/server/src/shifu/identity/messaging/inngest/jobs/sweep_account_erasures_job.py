"""Requeue pending erasures and guardian confirmations; expire old records."""

import asyncio
from typing import ClassVar

from inngest import Context, Function, Inngest, TriggerCron

from shifu.identity.core.use_cases import (
    RequeuePendingAccountErasuresUseCase,
    RequeuePendingGuardianConfirmationsUseCase,
)
from shifu.shared.core.interfaces.telemetry_provider import TelemetryProvider
from shifu.shared.messaging.inngest.job_lifecycle_telemetry import (
    job_lifecycle_telemetry,
)


class SweepAccountErasuresJob:
    FUNCTION_ID: ClassVar[str] = 'identity-sweep-account-erasures'
    _CRON: ClassVar[str] = '*/15 * * * *'

    @staticmethod
    def handle(
        inngest: Inngest,
        use_case: RequeuePendingAccountErasuresUseCase,
        confirmations_use_case: RequeuePendingGuardianConfirmationsUseCase | None = (
            None
        ),
        *,
        telemetry_provider: TelemetryProvider,
    ) -> Function[None]:
        @inngest.create_function(
            fn_id=SweepAccountErasuresJob.FUNCTION_ID,
            trigger=TriggerCron(cron=SweepAccountErasuresJob._CRON),
            retries=3,
        )
        @job_lifecycle_telemetry(
            telemetry_provider,
            function_id=SweepAccountErasuresJob.FUNCTION_ID,
            max_attempts=4,
        )
        async def _(context: Context) -> None:
            await context.step.run(
                'requeue_pending_erasures',
                SweepAccountErasuresJob._requeue,
                use_case,
            )
            if confirmations_use_case is None:
                return
            cursor: str | None = None
            page_number = 1
            while True:
                cursor = await context.step.run(
                    f'requeue_guardian_confirmations_page_{page_number}',
                    SweepAccountErasuresJob._requeue_confirmations,
                    confirmations_use_case,
                    cursor,
                )
                if cursor is None:
                    return
                page_number += 1

        return _

    @staticmethod
    async def _requeue(
        use_case: RequeuePendingAccountErasuresUseCase,
    ) -> bool:
        count = await asyncio.to_thread(use_case.execute)
        return count > 0

    @staticmethod
    async def _requeue_confirmations(
        use_case: RequeuePendingGuardianConfirmationsUseCase,
        after_account_id: str | None,
    ) -> str | None:
        return await asyncio.to_thread(use_case.execute, after_account_id)
