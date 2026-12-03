from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest

from shifu.communication.core.use_cases import QueueCommunicationUseCase
from tests.fixtures.guardian_consent_fixture import GUARDIAN_EMAIL, GuardianJourney


class TestRequestGuardianConsentController:
    def test_should_persist_the_consent_link_and_message(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        handle = journey.awaiting()

        response = journey.request(handle)

        assert response.status_code == 200
        assert response.json() == {'result': 'sent', 'retry_after_seconds': 60}
        [consent] = journey.consents()
        assert consent.guardian_email == GUARDIAN_EMAIL
        assert consent.status == 'requested'
        [link] = journey.links()
        assert link.status == 'pending'
        assert link.expires_at - link.issued_at == timedelta(days=7)
        assert link.token_hash != journey.gateways.requests[0].authorization_token
        [message] = journey.messages('guardian-authorization-request')
        assert message.recipient_email == GUARDIAN_EMAIL
        assert message.account_id == journey.account().id
        assert message.identity_action_token_id == link.id
        assert message.content is None
        assert message.encrypted_content is not None

    def test_should_refuse_the_teen_email_without_any_effect(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        handle = journey.awaiting()

        response = journey.request(handle, 'ANA@Example.COM')

        assert response.status_code == 422
        assert response.json()['code'] == 'guardian_email_matches_account'
        assert journey.consents() == []
        assert journey.links() == []
        assert journey.messages('guardian-authorization-request') == []

    def test_should_apply_the_interval_and_correct_the_email(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        handle, first_token = journey.requested()

        early = journey.request(handle, 'right@example.com')
        journey.age_links(timedelta(seconds=60))
        corrected = journey.request(handle, 'right@example.com')

        assert early.json()['result'] == 'cooldown'
        assert corrected.json()['result'] == 'sent'
        [consent] = journey.consents()
        assert consent.guardian_email == 'right@example.com'
        assert sorted(link.status for link in journey.links()) == [
            'invalidated',
            'pending',
        ]
        old = journey.post(
            'guardian-consents/authorization-links/resolve', token=first_token
        )
        assert old.json() == {'result': 'invalid'}
        assert 'identity.action-token-cancelled' in journey.event_names()

    def test_should_accept_at_most_five_sends_in_a_day(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        handle = journey.awaiting()
        for _ in range(5):
            assert journey.request(handle).json()['result'] == 'sent'
            journey.age_links(timedelta(seconds=60))

        sixth = journey.request(handle)
        links_after_sixth = len(journey.links())
        journey.age_links(timedelta(hours=24) - timedelta(seconds=300))
        after_window = journey.request(handle)

        assert sixth.json()['result'] == 'limit-reached'
        assert sixth.json()['retry_after_seconds'] > 0
        assert links_after_sixth == 5
        assert after_window.json()['result'] == 'sent'

    def test_should_accept_only_one_of_two_simultaneous_requests(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        handle = journey.awaiting()

        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [executor.submit(journey.request, handle) for _ in range(2)]
            results = sorted(future.result().json()['result'] for future in futures)

        assert results == ['cooldown', 'sent']
        assert [link.status for link in journey.links()] == ['pending']

    def test_should_keep_the_link_when_communication_cannot_queue(
        self,
        guardian_journey: GuardianJourney,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        journey = guardian_journey
        handle = journey.awaiting()

        def fail(_use_case: object, _request: object) -> None:
            raise RuntimeError

        monkeypatch.setattr(QueueCommunicationUseCase, 'execute', fail)

        response = journey.request(handle)

        assert response.status_code == 200
        assert response.json()['result'] == 'delivery-unavailable'
        [link] = journey.links()
        assert link.status == 'pending'
        assert link.delivery_status == 'delivery_unavailable'
