from rest_framework.routers import DefaultRouter

from .views import SkillCategoryViewSet, SkillViewSet

router = DefaultRouter()
router.register("categories", SkillCategoryViewSet, basename="skill-category")
router.register("", SkillViewSet, basename="skill")

urlpatterns = router.urls
