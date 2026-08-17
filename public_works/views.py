from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.exceptions import PermissionDenied, ValidationError
from django.db.models import Count
from grievances.permissions import IsAdmin
from grievances.models import Department
from .models import PublicWorkProposal, ProposalSupport
from .serializers import PublicWorkProposalSerializer, PublicWorkProposalPublicSerializer


class ProposalListCreateView(generics.ListCreateAPIView):
    """
    Public & Authenticated endpoint for listing and proposing small public works.
    Anyone can view public proposals; authenticated citizens/officers can submit new proposals.
    """
    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated()]
        return [AllowAny()]

    def get_serializer_class(self):
        user = self.request.user
        role = getattr(getattr(user, "profile", None), "role", None)
        if role == "ADMIN" or (user and user.is_superuser):
            return PublicWorkProposalSerializer
        return PublicWorkProposalPublicSerializer

    def get_queryset(self):
        return PublicWorkProposal.objects.all().annotate(
            annotated_support_count=Count("supports")
        ).order_by("-annotated_support_count", "-created_at")

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ProposalDetailView(generics.RetrieveAPIView):
    """
    Public transparency view for retrieving proposal details.
    """
    permission_classes = [AllowAny]
    queryset = PublicWorkProposal.objects.all()

    def get_serializer_class(self):
        user = self.request.user
        role = getattr(getattr(user, "profile", None), "role", None)
        if role == "ADMIN" or (user and user.is_superuser):
            return PublicWorkProposalSerializer
        return PublicWorkProposalPublicSerializer


class ProposalSupportView(APIView):
    """
    Citizens support/upvote eligible proposals.
    Enforces secure 1 vote per citizen per proposal constraint.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            proposal = PublicWorkProposal.objects.get(pk=pk)
        except PublicWorkProposal.DoesNotExist:
            return Response({"error": "Proposal not found."}, status=status.HTTP_404_NOT_FOUND)

        if proposal.status in ["REJECTED", "COMPLETED"]:
            return Response(
                {"error": f"Cannot vote on proposal with status '{proposal.status}'."},
                status=status.HTTP_400_BAD_REQUEST
            )

        support, created = ProposalSupport.objects.get_or_create(
            proposal=proposal,
            citizen=request.user
        )

        if not created:
            support.delete()
            return Response(
                {"supported": False, "support_count": proposal.support_count, "message": "Support vote removed."},
                status=status.HTTP_200_OK
            )

        return Response(
            {"supported": True, "support_count": proposal.support_count, "message": "Support vote recorded."},
            status=status.HTTP_201_CREATED
        )


class ProposalAdminManageView(APIView):
    """
    Admin/Officer management endpoint:
    Authorized staff can review proposal, approve/reject, assign department, allocate budget, update status.
    """
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        user = request.user
        role = getattr(getattr(user, "profile", None), "role", None)

        if not (role in ["OFFICER", "ADMIN"] or user.is_superuser):
            raise PermissionDenied("Only officers and admins are authorized to manage public work proposals.")

        try:
            proposal = PublicWorkProposal.objects.get(pk=pk)
        except PublicWorkProposal.DoesNotExist:
            return Response({"error": "Proposal not found."}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get("status")
        dept_id = request.data.get("department_id") or request.data.get("department")
        allocated_budget = request.data.get("allocated_budget") or request.data.get("budget")
        estimated_cost = request.data.get("estimated_cost")

        if new_status:
            valid_statuses = [s[0] for s in PublicWorkProposal.STATUS_CHOICES]
            if new_status.upper() not in valid_statuses:
                return Response(
                    {"error": f"Invalid status '{new_status}'. Allowed: {valid_statuses}"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            proposal.status = new_status.upper()

        if dept_id:
            try:
                dept = Department.objects.get(pk=dept_id)
                proposal.department = dept
            except Department.DoesNotExist:
                return Response({"error": f"Department ID {dept_id} does not exist."}, status=status.HTTP_400_BAD_REQUEST)

        if allocated_budget is not None:
            try:
                proposal.allocated_budget = float(allocated_budget)
            except (ValueError, TypeError):
                pass

        if estimated_cost is not None:
            try:
                proposal.estimated_cost = float(estimated_cost)
            except (ValueError, TypeError):
                pass

        proposal.save()
        serializer = PublicWorkProposalSerializer(proposal, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class ProposalCompletionView(APIView):
    """
    Endpoint to mark proposal as completed with description and evidence.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            proposal = PublicWorkProposal.objects.get(pk=pk)
        except PublicWorkProposal.DoesNotExist:
            return Response({"error": "Proposal not found."}, status=status.HTTP_404_NOT_FOUND)

        user = request.user
        role = getattr(getattr(user, "profile", None), "role", None)

        if not (role in ["OFFICER", "ADMIN"] or user.is_superuser):
            raise PermissionDenied("Only officers and admins can submit completion evidence for public works.")

        desc = request.data.get("completion_description") or request.data.get("description") or ""
        evidence_file = request.FILES.get("completion_evidence") or request.FILES.get("evidence")

        proposal.completion_description = desc
        if evidence_file:
            proposal.completion_evidence = evidence_file
        proposal.status = "COMPLETED"
        proposal.save()

        serializer = PublicWorkProposalSerializer(proposal, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)
