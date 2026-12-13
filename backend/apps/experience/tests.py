from datetime import date

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Experience, Milestone, MilestoneLink

User = get_user_model()


class ExperienceMilestoneModelTests(APITestCase):
    def test_current_experience_cannot_have_end_date(self):
        exp = Experience(
            role="Systems Engineer",
            organization="Test Org",
            start_date=date(2025, 1, 1),
            end_date=date(2025, 6, 1),
            is_current=True,
            summary="Building distributed systems",
        )
        with self.assertRaises(ValidationError):
            exp.full_clean()

    def test_end_date_before_start_date_rejected(self):
        exp = Experience(
            role="Systems Engineer",
            organization="Test Org",
            start_date=date(2025, 6, 1),
            end_date=date(2025, 1, 1),
            summary="Invalid interval",
        )
        with self.assertRaises(ValidationError):
            exp.full_clean()


class ExperienceMilestoneAPITests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin", password="StrongPassword!123", is_staff=True
        )
        self.milestone = Milestone.objects.create(
            slug="ieee-ctu-2025",
            title="1st Place Winner - IEEE Connecting the Unconnected",
            project_name="Project Ntulelenet",
            organization="IEEE CTU Challenge",
            badge="1ST PLACE WINNER",
            rank_tier=Milestone.RankTier.GOLD,
            domain=Milestone.DomainChoices.CONNECTIVITY,
            date_label="2025",
            description="Portable connectivity for nomadic pastoralist communities.",
            featured=True,
        )
        MilestoneLink.objects.create(
            milestone=self.milestone,
            label="IEEE 2025 Winners",
            url="https://ctu.ieee.org/challenge/2025-ctu-challenge-winners/",
        )
        Experience.objects.create(
            role="Full Stack Engineer",
            organization="Independent",
            start_date=date(2024, 1, 1),
            is_current=True,
            summary="Distributed systems and React interfaces",
        )

    def test_public_reads_and_filters_milestones(self):
        resp = self.client.get(reverse("milestone-list"), {"domain": "connectivity"})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["count"], 1)
        self.assertEqual(resp.data["results"][0]["project_name"], "Project Ntulelenet")
        self.assertEqual(len(resp.data["results"][0]["links"]), 1)

        miss = self.client.get(reverse("milestone-list"), {"domain": "ai"})
        self.assertEqual(miss.data["count"], 0)

    def test_public_cannot_create_experience(self):
        resp = self.client.post(
            reverse("experience-list"),
            {
                "role": "Unauthorized",
                "organization": "X",
                "start_date": "2025-01-01",
                "summary": "Should fail",
            },
            format="json",
        )
        self.assertIn(resp.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

    def test_admin_can_create_milestone(self):
        self.client.force_authenticate(user=self.admin)
        resp = self.client.post(
            reverse("milestone-list"),
            {
                "slug": "kenya-tech-ai-2026",
                "title": "1st Place - Kenya Tech AI Challenge 2026",
                "project_name": "Team Bizwave",
                "organization": "Kenya Tech AI Challenge",
                "badge": "1ST PLACE",
                "domain": "ai",
                "date_label": "11-14 Nov 2026",
                "description": "AI-enabled SME solution.",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
