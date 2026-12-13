from rest_framework.routers import DefaultRouter

from .views import ExperienceViewSet, MilestoneViewSet

router = DefaultRouter()
router.register("roles", ExperienceViewSet, basename="experience")
router.register("milestones", MilestoneViewSet, basename="milestone")

urlpatterns = router.urls
