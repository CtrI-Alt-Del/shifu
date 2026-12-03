"""A teen's journey over real HTTP and PostgreSQL, capturing the e-mailed links."""

from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import timedelta
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from shifu.app import FastAPIApp
from shifu.communication.database.sqlalchemy.models import CommunicationModel
from shifu.identity.core.domain.enums import DeliveryQueueStatus
from shifu.identity.core.interfaces import (
    AccountClosureNoticeDelivery,
    ConfirmationDeliveryRequest,
    ConfirmationDeliveryResult,
    DeliveryQueueResult,
    GuardianAuthorizationDelivery,
    GuardianConfirmationDelivery,
)
from shifu.identity.database.sqlalchemy import SqlalchemyIdentityDatabase
from shifu.identity.database.sqlalchemy.models import (
    AccountActionTokenModel,
    AccountErasureModel,
    AccountModel,
    GuardianConsentModel,
)
from shifu.identity.pipes import IdentityPipe
from shifu.shared.constants import ENVIRONMENT
from shifu.shared.database.sqlalchemy.models import EventModel
from tests.fixtures.postgres_fixture import PostgresDatabase

TEEN_EMAIL = 'ana@example.com'
GUARDIAN_EMAIL = 'guardian@example.com'
PASSWORD = 'correct horse battery staple'


@dataclass
class RecordingGateways:
    """Record each delivery and let the real Communication workflow queue it."""

    app: FastAPI
    confirmations: list[ConfirmationDeliveryRequest] = field(default_factory=list)
    requests: list[GuardianAuthorizationDelivery] = field(default_factory=list)
    authorizations: list[GuardianConfirmationDelivery] = field(default_factory=list)
    notices: list[AccountClosureNoticeDelivery] = field(default_factory=list)
    confirmation_queue_available: bool = True

    def queue(self, request: ConfirmationDeliveryRequest) -> ConfirmationDeliveryResult:
        self.confirmations.append(request)
        return self.app.state.confirmation_delivery_gateway.queue(request)

    def queue_authorization_request(
        self, request: GuardianAuthorizationDelivery
    ) -> DeliveryQueueResult:
        self.requests.append(request)
        gateway = self.app.state.guardian_consent_delivery_gateway
        return gateway.queue_authorization_request(request)

    def queue_authorization_confirmation(
        self, request: GuardianConfirmationDelivery
    ) -> DeliveryQueueResult:
        self.authorizations.append(request)
        if not self.confirmation_queue_available:
            return DeliveryQueueResult(status=DeliveryQueueStatus.DELIVERY_UNAVAILABLE)
        gateway = self.app.state.guardian_consent_delivery_gateway
        return gateway.queue_authorization_confirmation(request)

    def queue_closure_notice(
        self, request: AccountClosureNoticeDelivery
    ) -> DeliveryQueueResult:
        self.notices.append(request)
        gateway = self.app.state.guardian_consent_delivery_gateway
        return gateway.queue_closure_notice(request)


@dataclass
class GuardianJourney:
    client: TestClient
    engine: Engine
    gateways: RecordingGateways

    def post(self, path: str, **body: object) -> Any:
        return self.client.post(f'/identity/{path}', json=body)

    def register(self, email: str = TEEN_EMAIL, age_range: str = 'teen') -> str:
        response = self.post(
            'registrations',
            display_name='Ana Teen',
            email=email,
            password=PASSWORD,
            age_range=age_range,
            privacy_policy_accepted=True,
            privacy_policy_version='1.1',
        )
        assert response.status_code == 202, response.text
        return response.json()['pending_handle']

    def awaiting(self, email: str = TEEN_EMAIL) -> str:
        """Register and confirm a teen; return the pending handle."""
        handle = self.register(email)
        token = self.gateways.confirmations[-1].confirmation_token
        response = self.post('email-confirmations', token=token)
        assert response.json()['result'] == 'awaiting-guardian', response.text
        return handle

    def request(self, handle: str, guardian_email: str = GUARDIAN_EMAIL) -> Any:
        return self.post(
            'guardian-consents/requests',
            pending_handle=handle,
            guardian_email=guardian_email,
        )

    def requested(self, email: str = TEEN_EMAIL) -> tuple[str, str]:
        handle = self.awaiting(email)
        assert self.request(handle).json()['result'] == 'sent'
        return handle, self.gateways.requests[-1].authorization_token

    def authorize(self, token: str) -> Any:
        return self.post(
            'guardian-consents/authorizations',
            token=token,
            declares_legal_guardian_adult=True,
        )

    def authorized(self, email: str = TEEN_EMAIL) -> tuple[str, str]:
        """Return the authorization and the revocation tokens."""
        _, token = self.requested(email)
        assert self.authorize(token).json() == {'result': 'authorized'}
        return token, self.gateways.authorizations[-1].revocation_token

    def age_links(self, by: timedelta) -> None:
        """Move every guardian link back in time, as if ``by`` had passed."""
        with Session(self.engine) as session:
            links = session.scalars(
                select(AccountActionTokenModel).where(
                    AccountActionTokenModel.type == 'guardian-authorization'
                )
            ).all()
            for link in links:
                link.issued_at -= by
                link.expires_at -= by
            session.commit()

    def account(self, email: str = TEEN_EMAIL) -> AccountModel:
        with Session(self.engine, expire_on_commit=False) as session:
            return session.scalars(
                select(AccountModel).where(AccountModel.email == email)
            ).one()

    def account_by_id(self, account_id: str) -> AccountModel:
        with Session(self.engine, expire_on_commit=False) as session:
            return session.scalars(
                select(AccountModel).where(AccountModel.id == account_id)
            ).one()

    def rows[Model](self, model: type[Model]) -> list[Model]:
        with Session(self.engine, expire_on_commit=False) as session:
            return list(session.scalars(select(model)).all())

    def consents(self) -> list[GuardianConsentModel]:
        return self.rows(GuardianConsentModel)

    def erasures(self) -> list[AccountErasureModel]:
        return self.rows(AccountErasureModel)

    def links(self) -> list[AccountActionTokenModel]:
        return [
            link
            for link in self.rows(AccountActionTokenModel)
            if link.type == 'guardian-authorization'
        ]

    def messages(self, message_type: str) -> list[CommunicationModel]:
        return [
            message
            for message in self.rows(CommunicationModel)
            if message.type == message_type
        ]

    def event_names(self) -> list[str]:
        return [event.name for event in self.rows(EventModel)]

    @property
    def database(self) -> SqlalchemyIdentityDatabase:
        return SqlalchemyIdentityDatabase(engine=self.engine)


@pytest.fixture
def guardian_journey(
    postgres_database: PostgresDatabase,
) -> Iterator[GuardianJourney]:
    app = FastAPIApp.register(postgres_database.engine)
    gateways = RecordingGateways(app)
    app.dependency_overrides[IdentityPipe.get_confirmation_delivery_gateway] = lambda: (
        gateways
    )
    app.dependency_overrides[IdentityPipe.get_guardian_consent_delivery_gateway] = (
        lambda: gateways
    )
    with TestClient(
        app,
        headers={'x-shifu-bff-secret': ENVIRONMENT.bff_shared_secret},
    ) as client:
        yield GuardianJourney(client, postgres_database.engine, gateways)
