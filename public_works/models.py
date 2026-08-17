from django.db import models
from django.contrib.auth.models import User
from grievances.models import Department, Grievance


class PublicWorkProposal(models.Model):
    STATUS_CHOICES = [
        ("PROPOSED", "Proposed"),
        ("UNDER_REVIEW", "Under Review"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
        ("FUNDED", "Funded"),
        ("IN_PROGRESS", "In Progress"),
        ("COMPLETED", "Completed"),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()
    location_address = models.TextField(blank=True)
    latitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        null=True,
        blank=True
    )
    longitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        null=True,
        blank=True
    )

    estimated_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )
    allocated_budget = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="public_work_proposals"
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="proposed_public_works"
    )

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default="PROPOSED"
    )

    referenced_grievances = models.ManyToManyField(
        Grievance,
        blank=True,
        related_name="referenced_in_public_works"
    )

    completion_description = models.TextField(blank=True)
    completion_evidence = models.FileField(
        upload_to="public_works/evidence/",
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Proposal #{self.id}: {self.title} [{self.status}]"

    @property
    def support_count(self):
        return self.supports.count()


class ProposalSupport(models.Model):
    proposal = models.ForeignKey(
        PublicWorkProposal,
        on_delete=models.CASCADE,
        related_name="supports"
    )
    citizen = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="supported_proposals"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("proposal", "citizen")

    def __str__(self):
        return f"{self.citizen.username} supports Proposal #{self.proposal_id}"
