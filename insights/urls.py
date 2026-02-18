from django.urls import path

from insights.views import DebtProjectionView

urlpatterns = [
    path("debt-projection/", DebtProjectionView.as_view(), name="debt-projection"),
]
