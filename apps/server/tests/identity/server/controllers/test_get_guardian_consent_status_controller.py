from tests.fixtures.guardian_consent_fixture import GUARDIAN_EMAIL, GuardianJourney


class TestGetGuardianConsentStatusController:
    def test_should_report_the_consent_before_and_after_a_request(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        handle = journey.awaiting()

        before = journey.post('guardian-consents/status', pending_handle=handle)
        journey.request(handle)
        after = journey.post('guardian-consents/status', pending_handle=handle)

        assert before.status_code == 200
        assert before.json() == {
            'state': 'not-requested',
            'guardian_email': None,
            'retry_after_seconds': 0,
            'sends_remaining': 5,
        }
        body = after.json()
        assert body['state'] == 'cooldown'
        assert body['guardian_email'] == GUARDIAN_EMAIL
        assert 0 < body['retry_after_seconds'] <= 60
        assert body['sends_remaining'] == 4

    def test_should_refuse_a_handle_of_an_account_not_awaiting_a_guardian(
        self, guardian_journey: GuardianJourney
    ) -> None:
        handle = guardian_journey.register()

        response = guardian_journey.post(
            'guardian-consents/status', pending_handle=handle
        )

        assert response.status_code == 409
        assert response.json()['code'] == 'guardian_consent_not_allowed'

    def test_should_require_the_bff_secret_and_a_well_formed_handle(
        self, guardian_journey: GuardianJourney
    ) -> None:
        client = guardian_journey.client
        path = '/identity/guardian-consents/status'

        unauthorized = client.post(
            path,
            json={'pending_handle': 'A' * 43},
            headers={'x-shifu-bff-secret': 'wrong'},
        )
        malformed = client.post(path, json={'pending_handle': 'short'})

        assert unauthorized.status_code == 401
        assert malformed.status_code == 422
        assert malformed.json()['code'] == 'invalid_input'
