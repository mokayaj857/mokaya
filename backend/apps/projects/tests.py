import io
import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase

from apps.skills.models import Skill, SkillCategory

from .models import (
    Project,
    ProjectImage,
    ProjectInvariant,
    ProjectMetric,
    ProjectPillar,
)

User = get_user_model()
TEMP_MEDIA_ROOT = tempfile.mkdtemp()


def make_test_png(filename="test.png", color=(30, 144, 255)):
    buf = io.BytesIO()
    Image.new("RGB", (32, 32), color=color).save(buf, format="PNG")
    return SimpleUploadedFile(filename, buf.getvalue(), content_type="image/png")


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class ProjectModelTests(APITestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def test_project_clean_requires_live_or_github_url(self):
        project = Project(
            number="01",
            slug="veria",
            title="VERIA",
            subtitle="Trust layer",
            description="Test description",
            ecosystem="Base L2",
            category="AI",
        )
        with self.assertRaises(ValidationError):
            project.full_clean()

    def test_project_image_validator_rejects_corrupt_file(self):
        project = Project.objects.create(
            number="01",
            slug="veria",
            title="VERIA",
            subtitle="Trust layer",
            description="Test description",
            ecosystem="Base L2",
            category="AI",
            live_url="https://veria-basix.vercel.app/",
        )
        bad_img = ProjectImage(
            project=project,
            image=SimpleUploadedFile("evil.png", b"not-a-real-png", content_type="image/png"),
        )
        with self.assertRaises(ValidationError):
            bad_img.full_clean()

        wrong_ext = ProjectImage(
            project=project,
            image=SimpleUploadedFile("doc.txt", b"hello", content_type="text/plain"),
        )
        with self.assertRaises(ValidationError):
            wrong_ext.full_clean()


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class ProjectAPITests(APITestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin", password="StrongPassword!123", is_staff=True
        )
        self.cat = SkillCategory.objects.create(name="Protocols", slug="protocols")
        self.skill = Skill.objects.create(category=self.cat, name="Sui Move", slug="sui-move")

        self.live_project = Project.objects.create(
            number="02",
            slug="trepa",
            title="Trepa",
            subtitle="Self-Funding Intent Engine",
            description="Intent engine on Sui",
            ecosystem="Sui Move",
            category="Intent Engine",
            status=Project.StatusChoices.LIVE,
            live_url="https://trepa-sui.vercel.app/",
            featured=True,
            display_order=1,
        )
        self.live_project.skills.add(self.skill)
        ProjectPillar.objects.create(
            project=self.live_project, step_number="01", title="Intent Parsing", description="Parse goals"
        )
        ProjectMetric.objects.create(project=self.live_project, label="PTB Finality", value="380 ms")
        ProjectInvariant.objects.create(project=self.live_project, statement="Atomic PTB execution")
        ProjectImage.objects.create(
            project=self.live_project, image=make_test_png(), label="Intent Engine", is_primary=True
        )

        self.draft_project = Project.objects.create(
            number="99",
            slug="draft-proto",
            title="DraftProto",
            subtitle="Unpublished work",
            description="Internal draft",
            ecosystem="Base",
            category="Draft",
            status=Project.StatusChoices.IN_DEVELOPMENT,
            github_url="https://github.com/mokayaj857/draft",
            featured=False,
            display_order=2,
        )

    def test_public_only_sees_published_projects(self):
        resp = self.client.get(reverse("project-list"))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["count"], 1)
        self.assertEqual(resp.data["results"][0]["slug"], "trepa")
        self.assertIn("http://testserver/media/", resp.data["results"][0]["images"][0]["image_url"])

        draft_detail = self.client.get(reverse("project-detail", kwargs={"slug": "draft-proto"}))
        self.assertEqual(draft_detail.status_code, status.HTTP_404_NOT_FOUND)

    def test_project_detail_contains_nested_architecture_relations(self):
        resp = self.client.get(reverse("project-detail", kwargs={"slug": "trepa"}))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data["pillars"]), 1)
        self.assertEqual(len(resp.data["metrics"]), 1)
        self.assertEqual(len(resp.data["invariants"]), 1)
        self.assertEqual(resp.data["skills"][0]["slug"], "sui-move")

    def test_project_filtering_search_and_pagination(self):
        resp = self.client.get(reverse("project-list"), {"skill": "sui-move", "search": "Intent"})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["count"], 1)

        miss = self.client.get(reverse("project-list"), {"featured": "false"})
        self.assertEqual(miss.data["count"], 0)

    def test_admin_can_see_drafts_create_and_upload_valid_image(self):
        self.client.force_authenticate(user=self.admin)
        list_resp = self.client.get(reverse("project-list"))
        self.assertEqual(list_resp.data["count"], 2)

        create_resp = self.client.post(
            reverse("project-list"),
            {
                "number": "01",
                "slug": "veria",
                "title": "VERIA",
                "subtitle": "Verifiable Intelligence",
                "description": "Trust layer for AI agents",
                "ecosystem": "Base L2",
                "category": "AI Agents",
                "status": "live",
                "live_url": "https://veria-basix.vercel.app/",
                "skills": [self.skill.id],
            },
            format="json",
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)

        veria_id = create_resp.data["id"]
        img_resp = self.client.post(
            reverse("project-image-list"),
            {"project": veria_id, "image": make_test_png("veria.png"), "label": "Home"},
            format="multipart",
        )
        self.assertEqual(img_resp.status_code, status.HTTP_201_CREATED)

        bad_upload = self.client.post(
            reverse("project-image-list"),
            {
                "project": veria_id,
                "image": SimpleUploadedFile("bad.png", b"invalid-bytes", content_type="image/png"),
                "label": "Broken",
            },
            format="multipart",
        )
        self.assertEqual(bad_upload.status_code, status.HTTP_400_BAD_REQUEST)
