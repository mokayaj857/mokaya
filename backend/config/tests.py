from django.test import SimpleTestCase


class HomeRedirectTests(SimpleTestCase):
    def test_home_redirects_to_api_docs(self):
        response = self.client.get("/")

        self.assertRedirects(response, "/api/docs/", fetch_redirect_response=False)
