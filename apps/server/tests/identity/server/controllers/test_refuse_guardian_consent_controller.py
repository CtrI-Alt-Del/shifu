from uuid import RFC_4122

from tests.fixtures.guardian_consent_fixture import (
    PASSWORD,
    TEEN_EMAIL,
    GuardianJourney,
)

PATH = 'guardian-consents/refusals'


class TestRefuseGuardianConsentController:
    def test_should_close_the_account_and_send_the_unlinked_notice(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        handle, token = journey.requested()
        account_id = journey.account().id

        response = journey.post(PATH, token=token, confirmed=True)

        assert response.status_code == 200, response.text
        assert response.json() == {'result': 'refused'}
        account = journey.account_by_id(account_id)
        assert account.status == 'deleted'
        assert account.deletion_reason == 'guardian-refused'
        assert account.email != TEEN_EMAIL
        assert account.age_range is None
        assert account.privacy_policy_accepted_at is None
        assert account.privacy_policy_version is None
        assert journey.consents() == []
        assert journey.links() == []
        [erasure] = journey.erasures()
        assert erasure.account_id == account_id
        # The BFF rejects identifiers without a valid UUID version and variant.
        assert erasure.erasure_id.version == 4
        assert erasure.erasure_id.variant == RFC_4122
        assert erasure.closure_notice_envelope is None
        assert 'identity/account-erasure.requested' in journey.event_names()
        [notice] = journey.messages('account-closure-notice')
        assert notice.account_id is None
        assert notice.recipient_email == TEEN_EMAIL
        assert notice.idempotency_key == (
            f'account-closure-notice:{erasure.erasure_id}'
        )
        assert (
            journey.post('sign-in', email=TEEN_EMAIL, password=PASSWORD).status_code
            == 401
        )
        status = journey.post('guardian-consents/status', pending_handle=handle)
        assert status.json()['sends_remaining'] == 0

        again = journey.post(PATH, token=token, confirmed=True)

        assert again.json() == {'result': 'invalid'}
        assert len(journey.erasures()) == 1
        assert len(journey.messages('account-closure-notice')) == 1

    def test_should_require_an_explicit_confirmation(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        _, token = journey.requested()

        response = journey.post(PATH, token=token, confirmed=False)

        assert response.status_code == 422
        assert journey.account().status == 'awaiting-guardian'
        assert journey.erasures() == []

    def test_should_report_a_link_already_used_to_authorize(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        _, token = journey.requested()
        journey.authorize(token)

        response = journey.post(PATH, token=token, confirmed=True)

        assert response.json() == {'result': 'used'}
        assert journey.account().status == 'active'
        assert journey.erasures() == []
