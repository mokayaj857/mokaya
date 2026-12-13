from rest_framework.routers import DefaultRouter

from .views import ProjectImageViewSet, ProjectViewSet

router = DefaultRouter()
router.register("images", ProjectImageViewSet, basename="project-image")
router.register("", ProjectViewSet, basename="project")

urlpatterns = router.urls
