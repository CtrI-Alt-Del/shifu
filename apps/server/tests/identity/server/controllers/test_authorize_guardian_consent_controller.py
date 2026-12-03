from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING, cast

from shifu.communication.core.domain.structures import MessageTemplateValues
from shifu.shared.constants import ENVIRONMENT
from tests.fixtures.guardian_consent_fixture import (
    GUARDIAN_EMAIL,
    PASSWORD,
    TEEN_EMAIL,
    GuardianJourney,
)

if TYPE_CHECKING:
    from fastapi import FastAPI

    from shifu.communication.core.interfaces import (
        CommunicationDatabase,
        SecretEnvelopeProvider,
    )

PATH = 'guardian-consents/authorizations'


class TestAuthorizeGuardianConsentController:
    def test_should_activate_the_account_only_after_the_declaration(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        _, token = journey.requested()
        version = journey.account().access_version

        missing = journey.post(PATH, token=token)
        denied = journey.post(PATH, token=token, declares_legal_guardian_adult=False)

        assert missing.status_code == denied.status_code == 422
        assert journey.account().status == 'awaiting-guardian'
        assert 'identity/account.activated' not in journey.event_names()

        response = journey.authorize(token)

        assert response.json() == {'result': 'authorized'}
        account = journey.account()
        assert account.status == 'active'
        assert account.access_version == version + 1
        assert journey.event_names().count('identity/account.activated') == 1
        [consent] = journey.consents()
        assert consent.status == 'authorized'
        assert consent.guardian_email == GUARDIAN_EMAIL
        assert consent.authorized_at is not None
        assert consent.policy_version == '1.1'
        assert consent.revocation_token_hash is not None
        assert [link.status for link in journey.links()] == ['used']
        [message] = journey.messages('guardian-authorization-confirmation')
        assert message.recipient_email == GUARDIAN_EMAIL
        assert message.identity_action_token_id is None
        assert journey.consents()[0].revocation_link_envelope is None
        signed_in = journey.post('sign-in', email=TEEN_EMAIL, password=PASSWORD)
        assert signed_in.json()['access'] == 'protected'

    def test_should_give_the_guardian_no_session_or_account_data(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        _, token = journey.requested()

        response = journey.authorize(token)

        assert response.json() == {'result': 'authorized'}
        assert 'set-cookie' not in response.headers

    def test_should_apply_one_of_two_simultaneous_decisions(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        _, token = journey.requested()

        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [executor.submit(journey.authorize, token) for _ in range(2)]
            results = sorted(future.result().json()['result'] for future in futures)

        assert results == ['authorized', 'used']
        assert journey.event_names().count('identity/account.activated') == 1
        assert len(journey.messages('guardian-authorization-confirmation')) == 1

    def test_should_reject_a_number_in_place_of_the_declaration(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        _, token = journey.requested()

        response = journey.post(PATH, token=token, declares_legal_guardian_adult=1)

        assert response.status_code == 422
        assert journey.account().status == 'awaiting-guardian'

    def test_should_email_links_that_point_to_the_guardian_pages(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        _, revocation_token = journey.authorized()
        app = cast('FastAPI', journey.client.app)
        envelopes = cast(
            'SecretEnvelopeProvider', app.state.communication_secret_envelope_provider
        )
        database = cast('CommunicationDatabase', app.state.communication_database)

        def action_url(message_type: str) -> str:
            [message] = journey.messages(message_type)
            with database.transaction() as repositories:
                stored = repositories.communications.find_by_id(message.id)
            assert stored is not None
            assert stored.encrypted_content is not None
            values = envelopes.decrypt(stored.encrypted_content)
            assert isinstance(values, MessageTemplateValues)
            assert values.action_url is not None
            return values.action_url

        origin = ENVIRONMENT.confirmation_action_origin.rstrip('/')
        request_token = journey.gateways.requests[0].authorization_token
        assert action_url('guardian-authorization-request') == (
            f'{origin}/guardian-consent?token={request_token}'
        )
        assert action_url('guardian-authorization-confirmation') == (
            f'{origin}/guardian-consent/revoke?token={revocation_token}'
        )

    def test_should_apply_one_of_a_simultaneous_authorization_and_refusal(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        _, token = journey.requested()
        account_id = journey.account().id

        with ThreadPoolExecutor(max_workers=2) as executor:
            authorize = executor.submit(journey.authorize, token)
            refuse = executor.submit(
                journey.post,
                'guardian-consents/refusals',
                token=token,
                confirmed=True,
            )
            outcomes = (authorize.result(), refuse.result())

        results = tuple(response.json()['result'] for response in outcomes)
        account = journey.account_by_id(account_id)
        if results[0] == 'authorized':
            assert results[1] == 'used'
            assert account.status == 'active'
            assert journey.erasures() == []
        else:
            assert results == ('invalid', 'refused')
            assert account.status == 'deleted'
            assert len(journey.erasures()) == 1

    def test_should_keep_a_sealed_copy_until_closure_when_the_queue_fails(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        _, token = journey.requested()
        gateways = journey.gateways
        gateways.confirmation_queue_available = False

        response = journey.authorize(token)

        assert response.json() == {'result': 'authorized'}
        assert journey.account().status == 'active'
        assert journey.messages('guardian-authorization-confirmation') == []
        revocation_token = gateways.authorizations[-1].revocation_token
        [consent] = journey.consents()
        assert consent.revocation_link_envelope is not None
        assert revocation_token not in consent.revocation_link_envelope

        revoked = journey.post(
            'guardian-consents/revocations', token=revocation_token, confirmed=True
        )

        assert revoked.json() == {'result': 'revoked'}
        assert journey.consents() == []
