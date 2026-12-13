from rest_framework.routers import DefaultRouter

from .views import CertificationViewSet, EducationViewSet

router = DefaultRouter()
router.register("degrees", EducationViewSet, basename="education")
router.register("certifications", CertificationViewSet, basename="certification")

urlpatterns = router.urls
