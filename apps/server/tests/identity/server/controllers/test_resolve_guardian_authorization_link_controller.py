from datetime import timedelta

from tests.fixtures.guardian_consent_fixture import TEEN_EMAIL, GuardianJourney

PATH = 'guardian-consents/authorization-links/resolve'


class TestResolveGuardianAuthorizationLinkController:
    def test_should_return_only_the_teen_name_and_email(
        self, guardian_journey: GuardianJourney
    ) -> None:
        _, token = guardian_journey.requested()

        response = guardian_journey.post(PATH, token=token)

        assert response.status_code == 200
        assert response.json() == {
            'result': 'valid',
            'display_name': 'Ana Teen',
            'email': TEEN_EMAIL,
        }

    def test_should_distinguish_expired_used_and_unknown_links(
        self, guardian_journey: GuardianJourney
    ) -> None:
        journey = guardian_journey
        _, used = journey.requested()
        journey.authorize(used)
        _, expired = journey.requested('bia@example.com')
        journey.age_links(timedelta(days=7))

        assert journey.post(PATH, token=used).json() == {'result': 'used'}
        assert journey.post(PATH, token=expired).json() == {'result': 'expired'}
        assert journey.post(PATH, token='x' * 43).json() == {'result': 'invalid'}
