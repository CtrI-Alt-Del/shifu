import re
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field, field_validator, TypeAdapter

from shifu.identity.core.domain.structures import GuardianConsentRequest
from shifu.identity.core.interfaces import (
    ActionTokenProvider,
    GuardianConsentDeliveryGateway,
    IdentityDatabase,
)
from shifu.identity.core.use_cases import (
    RequestGuardianConsentUseCase,
)
from shifu.identity.pipes import IdentityPipe
from shifu.shared.core.interfaces import ClockProvider, IdentifierProvider


_EMAIL_PATTERN = re.compile(r'^[^\s@]+@[^\s@]+\.[^\s@]+$')


class Request(BaseModel):
    model_config = ConfigDict(extra='forbid')

    pending_handle: str = Field(
        min_length=43,
        max_length=43,
        pattern=r'^[A-Za-z0-9_-]{43}$',
    )
    guardian_email: str = Field(min_length=1, max_length=320)

    @field_validator('guardian_email')
    @classmethod
    def normalize_and_validate_email(cls, value: str) -> str:
        normalized = value.strip().casefold()
        if not _EMAIL_PATTERN.fullmatch(normalized):
            raise ValueError('Informe um e-mail válido.')

        return normalized


class Response(BaseModel):
    result: Literal['sent', 'cooldown', 'limit-reached', 'delivery-unavailable']
    retry_after_seconds: int


_RESPONSE_ADAPTER = TypeAdapter(Response)


class RequestGuardianConsentController:
    @staticmethod
    def handle(router: APIRouter) -> None:
        @router.post(
            '/guardian-consents/requests',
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
            pending_handle_provider: Annotated[
                ActionTokenProvider,
                Depends(IdentityPipe.get_pending_confirmation_handle_provider),
            ],
            gateway: Annotated[
                GuardianConsentDeliveryGateway,
                Depends(IdentityPipe.get_guardian_consent_delivery_gateway),
            ],
        ) -> Response:
            result = RequestGuardianConsentUseCase(
                identity_database=database,
                id_provider=id_provider,
                clock_provider=clock_provider,
                action_token_provider=action_token_provider,
                pending_confirmation_handle_provider=pending_handle_provider,
                delivery_gateway=gateway,
            ).execute(
                GuardianConsentRequest(
                    pending_handle=request.pending_handle,
                    guardian_email=request.guardian_email,
                )
            )
            return _RESPONSE_ADAPTER.validate_python(result, from_attributes=True)
