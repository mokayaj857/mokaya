from rest_framework.throttling import AnonRateThrottle


class ContactBurstThrottle(AnonRateThrottle):
    """Short-window rate limit for public contact submissions."""

    scope = "contact_burst"


class ContactSustainedThrottle(AnonRateThrottle):
    """Hourly rate limit protecting against contact form spam floods."""

    scope = "contact_sustained"
