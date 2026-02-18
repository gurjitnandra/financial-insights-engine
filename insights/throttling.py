from rest_framework.throttling import ScopedRateThrottle


class InsightsScopedRateThrottle(ScopedRateThrottle):
    scope = "insights"
