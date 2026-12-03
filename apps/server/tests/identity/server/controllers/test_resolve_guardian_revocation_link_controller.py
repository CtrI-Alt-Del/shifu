from tests.fixtures.guardian_consent_fixture import GuardianJourney

PATH = 'guardian-consents/revocation-links/resolve'


class TestResolveGuardianRevocationLinkController:
    def test_should_return_only_the_teen_name(
        self, guardian_journey: GuardianJourney
    ) -> None:
        _, revocation = guardian_journey.authorized()

        response = guardian_journey.post(PATH, token=revocation)

        assert response.status_code == 200
        assert response.json() == {'result': 'valid', 'display_name': 'Ana Teen'}

    def test_should_not_accept_the_authorization_link(
        self, guardian_journey: GuardianJourney
    ) -> None:
        authorization, _ = guardian_journey.authorized()

        response = guardian_journey.post(PATH, token=authorization)

        assert response.json() == {'result': 'invalid'}
