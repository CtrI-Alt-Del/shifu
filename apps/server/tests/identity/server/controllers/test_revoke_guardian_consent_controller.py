from uuid import RFC_4122

from tests.fixtures.guardian_consent_fixture import TEEN_EMAIL, GuardianJourney

PATH = 'guardian-consents/revocations'


class TestRevokeGuardianConsentController:
    def test_should_close_the_active_account_once(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        _, revocation = journey.authorized()
        account_id = journey.account().id

        response = journey.post(PATH, token=revocation, confirmed=True)
        again = journey.post(PATH, token=revocation, confirmed=True)

        assert response.status_code == 200, response.text
        assert response.json() == {'result': 'revoked'}
        assert again.json() == {'result': 'invalid'}
        account = journey.account_by_id(account_id)
        assert account.status == 'deleted'
        assert account.deletion_reason == 'guardian-revoked'
        assert account.age_range is None
        assert journey.consents() == []
        assert journey.links() == []
        [erasure] = journey.erasures()
        assert erasure.erasure_id.version == 4
        assert erasure.erasure_id.variant == RFC_4122
        [notice] = journey.messages('account-closure-notice')
        assert notice.recipient_email == TEEN_EMAIL
        assert notice.account_id is None

    def test_should_require_an_explicit_confirmation(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        _, revocation = journey.authorized()

        response = journey.post(PATH, token=revocation, confirmed=False)

        assert response.status_code == 422
        assert journey.account().status == 'active'
