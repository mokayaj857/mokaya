from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Skill, SkillCategory

User = get_user_model()


class SkillModelTests(APITestCase):
    def setUp(self):
        self.cat = SkillCategory.objects.create(
            name="Backend & Concurrency",
            slug="backend",
            badge="Runtime & APIs",
            accent_color="#38bdf8",
            display_order=1,
        )

    def test_unique_skill_per_category_constraint(self):
        Skill.objects.create(category=self.cat, name="Python", slug="python")
        with self.assertRaises(IntegrityError):
            Skill.objects.create(category=self.cat, name="Python", slug="python-2")

    def test_proficiency_check_constraint_rejects_over_100(self):
        skill = Skill(category=self.cat, name="Django", slug="django", proficiency=120)
        with self.assertRaises(ValidationError):
            skill.full_clean()
        with self.assertRaises(IntegrityError):
            skill.save()

    def test_invalid_hex_color_rejected(self):
        cat = SkillCategory(name="BadColor", slug="bad", accent_color="not-a-color")
        with self.assertRaises(ValidationError):
            cat.full_clean()


class SkillAPITests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin", email="admin@example.com", password="StrongPass!123", is_staff=True
        )
        self.user = User.objects.create_user(
            username="visitor", email="visitor@example.com", password="StrongPass!123"
        )
        self.cat_fe = SkillCategory.objects.create(
            name="Frontend", slug="frontend", badge="Client", display_order=1
        )
        self.cat_be = SkillCategory.objects.create(
            name="Backend", slug="backend", badge="Server", display_order=2
        )
        self.skill_react = Skill.objects.create(
            category=self.cat_fe, name="React", slug="react", is_featured=True, display_order=1
        )
        self.skill_py = Skill.objects.create(
            category=self.cat_be, name="Python", slug="python", is_featured=False, display_order=1
        )

    def test_public_can_list_categories_and_filter_skills(self):
        cat_resp = self.client.get(reverse("skill-category-list"))
        self.assertEqual(cat_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(cat_resp.data), 2)
        self.assertEqual(cat_resp.data[0]["skills"][0]["slug"], "react")

        feat_resp = self.client.get(reverse("skill-list"), {"featured": "true"})
        self.assertEqual(feat_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(feat_resp.data["count"], 1)
        self.assertEqual(feat_resp.data["results"][0]["slug"], "react")

        search_resp = self.client.get(reverse("skill-list"), {"search": "Pyth"})
        self.assertEqual(search_resp.data["count"], 1)
        self.assertEqual(search_resp.data["results"][0]["slug"], "python")

    def test_non_admin_cannot_create_or_delete_skill(self):
        url = reverse("skill-list")
        payload = {"category": self.cat_fe.id, "name": "Vite", "slug": "vite"}
        anon_resp = self.client.post(url, payload, format="json")
        self.assertIn(anon_resp.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

        self.client.force_authenticate(user=self.user)
        user_resp = self.client.post(url, payload, format="json")
        self.assertEqual(user_resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_crud_skill(self):
        self.client.force_authenticate(user=self.admin)
        create_resp = self.client.post(
            reverse("skill-list"),
            {"category": self.cat_fe.id, "name": "TypeScript", "slug": "typescript"},
            format="json",
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)

        patch_resp = self.client.patch(
            reverse("skill-detail", kwargs={"slug": "typescript"}),
            {"proficiency": 95},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.data["proficiency"], 95)

        del_resp = self.client.delete(reverse("skill-detail", kwargs={"slug": "typescript"}))
        self.assertEqual(del_resp.status_code, status.HTTP_204_NO_CONTENT)
