from django.urls import path
from .views import AnalyticsSummaryView, PublicAnalyticsSummaryView

urlpatterns = [
    path("", AnalyticsSummaryView.as_view(), name="analytics-summary"),
    path("public/", PublicAnalyticsSummaryView.as_view(), name="analytics-public"),
]
