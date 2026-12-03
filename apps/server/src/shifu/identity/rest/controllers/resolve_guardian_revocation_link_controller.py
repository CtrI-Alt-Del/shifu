from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

from shifu.identity.core.interfaces import (
    ActionTokenProvider,
    IdentityDatabase,
)
from shifu.identity.core.use_cases import (
    ResolveGuardianRevocationLinkUseCase,
)
from shifu.identity.pipes import IdentityPipe


class Request(BaseModel):
    model_config = ConfigDict(extra='forbid')

    token: str = Field(
        min_length=43,
        max_length=43,
        pattern=r'^[A-Za-z0-9_-]{43}$',
    )


class Response(BaseModel):
    result: Literal['valid', 'invalid']
    display_name: str | None = None


_RESPONSE_ADAPTER = TypeAdapter(Response)


class ResolveGuardianRevocationLinkController:
    @staticmethod
    def handle(router: APIRouter) -> None:
        @router.post(
            '/guardian-consents/revocation-links/resolve',
            response_model=Response,
            response_model_exclude_none=True,
            status_code=200,
        )
        def _(
            request: Request,
            _: Annotated[None, Depends(IdentityPipe.require_bff)],
            database: Annotated[IdentityDatabase, Depends(IdentityPipe.get_database)],
            action_token_provider: Annotated[
                ActionTokenProvider,
                Depends(IdentityPipe.get_action_token_provider),
            ],
        ) -> Response:
            result = ResolveGuardianRevocationLinkUseCase(
                identity_database=database,
                action_token_provider=action_token_provider,
            ).execute(request.token)
            return _RESPONSE_ADAPTER.validate_python(result, from_attributes=True)
