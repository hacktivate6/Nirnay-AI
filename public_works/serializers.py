from rest_framework import serializers
from .models import PublicWorkProposal, ProposalSupport


class PublicWorkProposalSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True, allow_null=True)
    support_count = serializers.IntegerField(read_only=True)
    is_supported_by_me = serializers.SerializerMethodField()
    referenced_grievance_count = serializers.SerializerMethodField()

    class Meta:
        model = PublicWorkProposal
        fields = [
            "id",
            "title",
            "description",
            "location_address",
            "latitude",
            "longitude",
            "estimated_cost",
            "allocated_budget",
            "department",
            "department_name",
            "status",
            "support_count",
            "is_supported_by_me",
            "referenced_grievance_count",
            "referenced_grievances",
            "completion_description",
            "completion_evidence",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_is_supported_by_me(self, obj):
        request = self.context.get("request")
        if request and request.user and request.user.is_authenticated:
            return ProposalSupport.objects.filter(proposal=obj, citizen=request.user).exists()
        return False

    def get_referenced_grievance_count(self, obj):
        return obj.referenced_grievances.count()


class PublicWorkProposalPublicSerializer(serializers.ModelSerializer):
    """Sanitized public transparency serializer omitting private proposer credentials."""
    department_name = serializers.CharField(source="department.name", read_only=True, allow_null=True)
    support_count = serializers.IntegerField(read_only=True)
    is_supported_by_me = serializers.SerializerMethodField()
    referenced_grievance_count = serializers.SerializerMethodField()

    class Meta:
        model = PublicWorkProposal
        fields = [
            "id",
            "title",
            "description",
            "location_address",
            "latitude",
            "longitude",
            "estimated_cost",
            "allocated_budget",
            "department_name",
            "status",
            "support_count",
            "is_supported_by_me",
            "referenced_grievance_count",
            "completion_description",
            "completion_evidence",
            "created_at",
            "updated_at",
        ]

    def get_is_supported_by_me(self, obj):
        request = self.context.get("request")
        if request and request.user and request.user.is_authenticated:
            return ProposalSupport.objects.filter(proposal=obj, citizen=request.user).exists()
        return False

    def get_referenced_grievance_count(self, obj):
        return obj.referenced_grievances.count()
