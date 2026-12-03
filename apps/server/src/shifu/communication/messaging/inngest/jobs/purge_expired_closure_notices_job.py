"""Last-resort removal of account-closure notices before their deadline."""

import asyncio
from typing import ClassVar

from inngest import Context, Function, Inngest, TriggerCron

from shifu.communication.core.use_cases import PurgeExpiredClosureNoticesUseCase
from shifu.shared.core.interfaces.telemetry_provider import TelemetryProvider
from shifu.shared.messaging.inngest.job_lifecycle_telemetry import (
    job_lifecycle_telemetry,
)


class PurgeExpiredClosureNoticesJob:
    """Delete due notices in numbered batches until one comes back empty."""

    FUNCTION_ID: ClassVar[str] = 'communication-purge-expired-closure-notices'
    _CRON: ClassVar[str] = '*/15 * * * *'

    @staticmethod
    def handle(
        inngest: Inngest,
        use_case: PurgeExpiredClosureNoticesUseCase,
        *,
        telemetry_provider: TelemetryProvider,
    ) -> Function[None]:
        @inngest.create_function(
            fn_id=PurgeExpiredClosureNoticesJob.FUNCTION_ID,
            trigger=TriggerCron(cron=PurgeExpiredClosureNoticesJob._CRON),
            retries=3,
        )
        @job_lifecycle_telemetry(
            telemetry_provider,
            function_id=PurgeExpiredClosureNoticesJob.FUNCTION_ID,
            max_attempts=4,
        )
        async def _(context: Context) -> None:
            batch_number = 1
            while await context.step.run(
                f'purge_closure_notices_batch_{batch_number}',
                PurgeExpiredClosureNoticesJob._purge_batch,
                use_case,
            ):
                batch_number += 1

        return _

    @staticmethod
    async def _purge_batch(use_case: PurgeExpiredClosureNoticesUseCase) -> int:
        return await asyncio.to_thread(use_case.execute)
