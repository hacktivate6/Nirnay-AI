from django.urls import path
from .views import (
    ProposalListCreateView,
    ProposalDetailView,
    ProposalSupportView,
    ProposalAdminManageView,
    ProposalCompletionView,
)

urlpatterns = [
    path("", ProposalListCreateView.as_view(), name="proposal-list-create"),
    path("<int:pk>/", ProposalDetailView.as_view(), name="proposal-detail"),
    path("<int:pk>/support/", ProposalSupportView.as_view(), name="proposal-support"),
    path("<int:pk>/admin-manage/", ProposalAdminManageView.as_view(), name="proposal-admin-manage"),
    path("<int:pk>/complete/", ProposalCompletionView.as_view(), name="proposal-complete"),
]
