from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, field_validator

from shifu.identity.core.domain.structures import GuardianDecision
from shifu.identity.core.interfaces import (
    ActionTokenProvider,
    ClosureNoticeSealProvider,
    GuardianConsentDeliveryGateway,
    IdentityDatabase,
)
from shifu.identity.core.use_cases import (
    ClosureNoticeDispatch,
    RefuseGuardianConsentUseCase,
)
from shifu.identity.pipes import IdentityPipe
from shifu.shared.core.interfaces import ClockProvider, IdentifierProvider


class Request(BaseModel):
    model_config = ConfigDict(extra='forbid')

    token: str = Field(
        min_length=43,
        max_length=43,
        pattern=r'^[A-Za-z0-9_-]{43}$',
    )
    confirmed: Literal[True]

    @field_validator('confirmed', mode='before')
    @classmethod
    def require_json_true(cls, value: object) -> object:
        # Literal[True] alone also accepts the numbers 1 and 1.0.
        if value is not True:
            raise ValueError('Confirme para continuar.')
        return value


class Response(BaseModel):
    result: Literal['refused', 'expired', 'used', 'invalid']


_RESPONSE_ADAPTER = TypeAdapter(Response)


class RefuseGuardianConsentController:
    @staticmethod
    def handle(router: APIRouter) -> None:
        @router.post(
            '/guardian-consents/refusals',
            response_model=Response,
            status_code=200,
        )
        def _(
            request: Request,
            _: Annotated[None, Depends(IdentityPipe.require_bff)],
            database: Annotated[IdentityDatabase, Depends(IdentityPipe.get_database)],
            id_provider: Annotated[
                IdentifierProvider,
                Depends(IdentityPipe.get_identifier_provider),
            ],
            clock_provider: Annotated[
                ClockProvider,
                Depends(IdentityPipe.get_clock_provider),
            ],
            action_token_provider: Annotated[
                ActionTokenProvider,
                Depends(IdentityPipe.get_action_token_provider),
            ],
            seal_provider: Annotated[
                ClosureNoticeSealProvider,
                Depends(IdentityPipe.get_closure_notice_seal_provider),
            ],
            gateway: Annotated[
                GuardianConsentDeliveryGateway,
                Depends(IdentityPipe.get_guardian_consent_delivery_gateway),
            ],
        ) -> Response:
            result = RefuseGuardianConsentUseCase(
                identity_database=database,
                id_provider=id_provider,
                clock_provider=clock_provider,
                action_token_provider=action_token_provider,
                closure_notice_seal_provider=seal_provider,
                closure_notice_dispatch=ClosureNoticeDispatch(
                    database,
                    id_provider,
                    seal_provider,
                    gateway,
                ),
            ).execute(
                GuardianDecision(token=request.token, confirmed=request.confirmed)
            )
            return _RESPONSE_ADAPTER.validate_python(result, from_attributes=True)
