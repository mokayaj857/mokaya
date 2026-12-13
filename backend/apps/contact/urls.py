from rest_framework.routers import DefaultRouter

from .views import ContactMessageViewSet, SocialChannelViewSet

router = DefaultRouter()
router.register("messages", ContactMessageViewSet, basename="contact-message")
router.register("socials", SocialChannelViewSet, basename="social-channel")

urlpatterns = router.urls
