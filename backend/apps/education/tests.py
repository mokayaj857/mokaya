from datetime import date

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Certification, Education

User = get_user_model()


class EducationModelTests(APITestCase):
    def test_education_date_validation(self):
        edu = Education(
            institution="University of Nairobi",
            degree="B.Sc.",
            start_date=date(2024, 9, 1),
            end_date=date(2023, 9, 1),
        )
        with self.assertRaises(ValidationError):
            edu.full_clean()

    def test_certification_expiration_validation(self):
        cert = Certification(
            title="Cloud Cert",
            issuer="Issuer",
            issue_date=date(2025, 5, 1),
            expiration_date=date(2024, 5, 1),
        )
        with self.assertRaises(ValidationError):
            cert.full_clean()


class EducationAPITests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin", password="StrongPassword!123", is_staff=True
        )
        self.edu = Education.objects.create(
            institution="Test University",
            degree="B.Sc. Computer Science",
            start_date=date(2021, 9, 1),
            end_date=date(2025, 6, 1),
        )

    def test_public_can_read_education_but_not_modify(self):
        list_resp = self.client.get(reverse("education-list"))
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(list_resp.data["count"], 1)

        del_resp = self.client.delete(reverse("education-detail", kwargs={"pk": self.edu.id}))
        self.assertIn(del_resp.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

    def test_admin_can_create_certification(self):
        self.client.force_authenticate(user=self.admin)
        resp = self.client.post(
            reverse("certification-list"),
            {
                "title": "Rust Systems",
                "issuer": "Foundation",
                "issue_date": "2025-02-01",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
