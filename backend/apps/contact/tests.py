import json
import urllib.request

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import LiveServerTestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.experience.models import Milestone, MilestoneLink
from apps.projects.models import Project
from apps.skills.models import Skill, SkillCategory

from .models import ContactMessage, SocialChannel

User = get_user_model()


class ContactSecurityAndAPITests(APITestCase):
    def setUp(self):
        cache.clear()
        self.admin = User.objects.create_user(
            username="admin", password="StrongPassword!123", is_staff=True
        )
        self.regular_user = User.objects.create_user(
            username="user", password="StrongPassword!123", is_staff=False
        )
        self.active_social = SocialChannel.objects.create(
            platform="GitHub",
            handle="@mokayaj857",
            url="https://github.com/mokayaj857",
            is_active=True,
        )
        self.hidden_social = SocialChannel.objects.create(
            platform="Internal",
            handle="@hidden",
            url="https://example.com",
            is_active=False,
        )

    def tearDown(self):
        cache.clear()

    def test_public_contact_submission_sanitizes_and_masks_metadata(self):
        resp = self.client.post(
            reverse("contact-message-list"),
            {
                "name": "<b>Jane Doe</b>",
                "email": "JANE@EXAMPLE.COM",
                "subject": "Collaboration",
                "message": "<script>alert(1)</script>Hello John, let us collaborate on a systems contract.",
                "website": "",
            },
            format="json",
            HTTP_USER_AGENT="PortfolioTestClient/1.0",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp.data["name"], "Jane Doe")
        self.assertEqual(resp.data["email"], "jane@example.com")
        self.assertNotIn("ip_address", resp.data)
        self.assertNotIn("status", resp.data)

        saved = ContactMessage.objects.get(id=resp.data["id"])
        self.assertNotIn("<script>", saved.message)
        self.assertEqual(saved.user_agent, "PortfolioTestClient/1.0")

    def test_honeypot_blocks_spam_submissions(self):
        resp = self.client.post(
            reverse("contact-message-list"),
            {
                "name": "Bot",
                "email": "bot@spam.example",
                "message": "Buy cheap SEO links right now!",
                "website": "https://spam-site.invalid",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_public_and_non_staff_cannot_read_contact_messages(self):
        msg = ContactMessage.objects.create(
            name="Client",
            email="client@example.com",
            message="Confidential project inquiry details here.",
        )
        list_url = reverse("contact-message-list")
        detail_url = reverse("contact-message-detail", kwargs={"pk": msg.id})

        self.assertIn(
            self.client.get(list_url).status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )
        self.assertIn(
            self.client.get(detail_url).status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )

        self.client.force_authenticate(user=self.regular_user)
        self.assertEqual(self.client.get(list_url).status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_list_filter_and_update_contact_message(self):
        msg = ContactMessage.objects.create(
            name="Client",
            email="client@example.com",
            message="Inquiry regarding protocol architecture.",
        )
        self.client.force_authenticate(user=self.admin)
        list_resp = self.client.get(reverse("contact-message-list"), {"status": "new"})
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(list_resp.data["count"], 1)

        patch_resp = self.client.patch(
            reverse("contact-message-detail", kwargs={"pk": msg.id}),
            {"status": "replied"},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.data["status"], "replied")

    def test_contact_burst_rate_limit_enforced(self):
        url = reverse("contact-message-list")
        payload = {
            "name": "Rate Tester",
            "email": "tester@example.com",
            "message": "Testing rate limiting enforcement on public submissions.",
        }
        for _ in range(5):
            r = self.client.post(url, payload, format="json")
            self.assertEqual(r.status_code, status.HTTP_201_CREATED)

        blocked = self.client.post(url, payload, format="json")
        self.assertEqual(blocked.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_public_only_sees_active_social_channels(self):
        resp = self.client.get(reverse("social-channel-list"))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 1)
        self.assertEqual(resp.data[0]["platform"], "GitHub")


class SystemHealthAndDocsTests(APITestCase):
    def test_health_and_openapi_endpoints(self):
        health = self.client.get(reverse("api-health"))
        self.assertEqual(health.status_code, status.HTTP_200_OK)
        self.assertEqual(health.data, {"status": "ok", "database": "connected"})

        schema = self.client.get(reverse("schema"))
        self.assertEqual(schema.status_code, status.HTTP_200_OK)

        swagger = self.client.get(reverse("swagger-ui"))
        self.assertEqual(swagger.status_code, status.HTTP_200_OK)

        redoc = self.client.get(reverse("redoc"))
        self.assertEqual(redoc.status_code, status.HTTP_200_OK)


class FrontendBackendLiveIntegrationTests(LiveServerTestCase):
    """End-to-end HTTP + CORS verification over a live WSGI socket."""

    def setUp(self):
        cache.clear()
        cat = SkillCategory.objects.create(
            name="Frontend & Interfaces",
            slug="frontend",
            badge="Client Tier",
            display_order=1,
        )
        skill = Skill.objects.create(
            category=cat,
            name="React",
            slug="react",
            role="Reactive UI",
            display_order=1,
        )
        project = Project.objects.create(
            number="01",
            slug="veria",
            title="VERIA",
            subtitle="Verifiable Intelligence",
            description="Trust layer for AI agents",
            ecosystem="Base L2",
            category="AI Agents",
            status=Project.StatusChoices.LIVE,
            live_url="https://veria-basix.vercel.app/",
            featured=True,
        )
        project.skills.add(skill)
        milestone = Milestone.objects.create(
            slug="ieee-ctu-2025",
            title="1st Place Winner - IEEE Connecting the Unconnected",
            project_name="Project Ntulelenet",
            organization="IEEE CTU Challenge",
            badge="1ST PLACE WINNER",
            domain=Milestone.DomainChoices.CONNECTIVITY,
            date_label="2025",
            description="Connectivity for nomadic pastoralist communities.",
            featured=True,
        )
        MilestoneLink.objects.create(
            milestone=milestone,
            label="IEEE Winners",
            url="https://ctu.ieee.org/challenge/2025-ctu-challenge-winners/",
        )
        SocialChannel.objects.create(
            platform="GitHub",
            handle="@mokayaj857",
            url="https://github.com/mokayaj857",
            is_active=True,
        )

    def tearDown(self):
        cache.clear()

    def _http_request(self, path, method="GET", body=None, origin="http://localhost:5173", extra_headers=None):
        url = f"{self.live_server_url}{path}"
        headers = {
            "Accept": "application/json",
            "Origin": origin,
            **(extra_headers or {}),
        }
        data = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=5) as resp:
            lower_headers = {k.lower(): v for k, v in resp.headers.items()}
            raw = resp.read().decode("utf-8")
            payload = json.loads(raw) if raw.strip() else None
            return resp.status, lower_headers, payload

    def test_frontend_cors_reads_and_contact_post_roundtrip(self):
        # Verify browser CORS preflight for cross-origin JSON POST from Vite dev server
        preflight_code, preflight_headers, _ = self._http_request(
            "/api/v1/contact/messages/",
            method="OPTIONS",
            extra_headers={
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )
        self.assertEqual(preflight_code, 200)
        self.assertEqual(
            preflight_headers.get("access-control-allow-origin"),
            "http://localhost:5173",
        )

        code, headers, health = self._http_request("/api/health/")
        self.assertEqual(code, 200)
        self.assertEqual(health["status"], "ok")
        self.assertEqual(headers.get("access-control-allow-origin"), "http://localhost:5173")

        p_code, _, projects = self._http_request("/api/v1/projects/?page_size=50")
        self.assertEqual(p_code, 200)
        self.assertEqual(projects["count"], 1)
        self.assertEqual(projects["results"][0]["slug"], "veria")

        s_code, _, skill_cats = self._http_request("/api/v1/skills/categories/")
        self.assertEqual(s_code, 200)
        self.assertEqual(skill_cats[0]["skills"][0]["name"], "React")

        m_code, _, milestones = self._http_request("/api/v1/experience/milestones/?page_size=50")
        self.assertEqual(m_code, 200)
        self.assertEqual(milestones["results"][0]["project_name"], "Project Ntulelenet")

        soc_code, _, socials = self._http_request("/api/v1/contact/socials/")
        self.assertEqual(soc_code, 200)
        self.assertEqual(socials[0]["platform"], "GitHub")

        c_code, c_headers, created = self._http_request(
            "/api/v1/contact/messages/",
            method="POST",
            body={
                "name": "Frontend User",
                "email": "user@example.com",
                "message": "Testing live HTTP integration between React and Django.",
                "website": "",
            },
        )
        self.assertEqual(c_code, 201)
        self.assertEqual(c_headers.get("access-control-allow-origin"), "http://localhost:5173")
        self.assertEqual(ContactMessage.objects.filter(id=created["id"]).count(), 1)

