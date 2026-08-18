from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ("CITIZEN", "Citizen"),
        ("OFFICER", "Officer"),
        ("ADMIN", "Admin"),
    ]

    OFFICER_TYPE_CHOICES = [
        ("DEPARTMENT_OFFICER", "Department Officer"),
        ("GENERAL_OFFICER", "General Officer"),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="CITIZEN"
    )
    officer_type = models.CharField(
        max_length=30,
        choices=OFFICER_TYPE_CHOICES,
        null=True,
        blank=True
    )
    department = models.ForeignKey(
        "Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="officers"
    )
    preferred_language = models.CharField(
        max_length=10,
        default="en",
        blank=True
    )

    def __str__(self):
        type_str = f" ({self.officer_type})" if self.officer_type else ""
        return f"{self.user.username} - {self.role}{type_str}"


class Department(models.Model):
    name = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


import secrets


def generate_unique_grievance_number():
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    while True:
        code = "".join(secrets.choice(chars) for _ in range(8))
        num = f"GRV-{code}"
        if not Grievance.objects.filter(grievance_number=num).exists():
            return num


class Grievance(models.Model):
    STATUS_CHOICES = [
        ("SUBMITTED", "Submitted"),
        ("AI_PROCESSING", "AI Processing"),
        ("UNDER_REVIEW", "Under Review"),
        ("ASSIGNED", "Assigned"),
        ("IN_PROGRESS", "In Progress"),
        ("RESOLVED", "Resolved"),
        ("CLOSED", "Closed"),
        ("REOPENED", "Reopened"),
    ]

    PRIORITY_CHOICES = [
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("CRITICAL", "Critical"),
    ]

    PRIVACY_CHOICES = [
        ("PUBLIC", "Public"),
        ("PROTECTED", "Protected"),
    ]

    citizen = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="grievances"
    )

    grievance_number = models.CharField(
        max_length=30,
        unique=True,
        db_index=True,
        blank=True,
        null=True
    )

    title = models.CharField(max_length=255, blank=True)
    description = models.TextField()
    language = models.CharField(max_length=10, default="en", blank=True)
    processed_description = models.TextField(blank=True, null=True)

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default="SUBMITTED"
    )

    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        default="MEDIUM"
    )

    privacy = models.CharField(
        max_length=20,
        choices=PRIVACY_CHOICES,
        default="PUBLIC"
    )

    verified_by_citizen = models.BooleanField(default=False)
    reopen_reason = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.grievance_number:
            self.grievance_number = generate_unique_grievance_number()
        super().save(*args, **kwargs)

    def __str__(self):
        num = self.grievance_number or f"#{self.id}"
        return f"{num} - {self.title}"



class GrievanceAttachment(models.Model):
    grievance = models.ForeignKey(
        Grievance,
        on_delete=models.CASCADE,
        related_name="attachments"
    )
    file = models.FileField(upload_to="grievances/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Attachment - Grievance #{self.grievance.id}"


class Location(models.Model):
    grievance = models.OneToOneField(
        Grievance,
        on_delete=models.CASCADE,
        related_name="location"
    )
    address = models.TextField(blank=True)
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
    location_source = models.CharField(
        max_length=30,
        default="GPS",
        blank=True,
        choices=[
            ("GPS", "GPS / Browser Geolocation"),
            ("MANUAL_MAP", "Manual Map Marker Pin"),
            ("MANUAL_ADDRESS", "Manual Text Address Entry"),
        ]
    )
    accuracy_meters = models.FloatField(null=True, blank=True)
    captured_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)


    def __str__(self):
        return self.address or f"Location for Grievance #{self.grievance.id}"


class AIAnalysis(models.Model):
    grievance = models.OneToOneField(
        Grievance,
        on_delete=models.CASCADE,
        related_name="ai_analysis"
    )

    issue_title = models.CharField(max_length=255, blank=True)
    core_issue = models.TextField(blank=True)
    summary = models.TextField(blank=True)
    keywords = models.JSONField(default=list, blank=True)
    detected_language = models.CharField(max_length=10, default="en", blank=True)
    processed_text = models.TextField(blank=True)

    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_analyses"
    )

    priority = models.CharField(
        max_length=20,
        choices=Grievance.PRIORITY_CHOICES,
        blank=True
    )

    confidence = models.FloatField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def department_name(self):
        return self.department.name if self.department else None

    def __str__(self):
        return f"AI Analysis - Grievance #{self.grievance.id}"


class GrievanceRelation(models.Model):
    grievance = models.ForeignKey(
        Grievance,
        on_delete=models.CASCADE,
        related_name="related_complaints"
    )

    related_grievance = models.ForeignKey(
        Grievance,
        on_delete=models.CASCADE,
        related_name="related_to"
    )

    similarity_score = models.FloatField(
        null=True,
        blank=True
    )

    is_duplicate = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("grievance", "related_grievance")

    def __str__(self):
        return f"{self.grievance_id} ↔ {self.related_grievance_id}"


class Assignment(models.Model):
    grievance = models.ForeignKey(
        Grievance,
        on_delete=models.CASCADE,
        related_name="assignments"
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        related_name="assignments"
    )

    officer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_grievances"
    )

    assigned_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Assignment - Grievance #{self.grievance.id}"


class StatusHistory(models.Model):
    grievance = models.ForeignKey(
        Grievance,
        on_delete=models.CASCADE,
        related_name="status_history"
    )

    old_status = models.CharField(max_length=30, blank=True)
    new_status = models.CharField(max_length=30)
    event_type = models.CharField(max_length=50, blank=True, null=True)
    actor_role = models.CharField(max_length=30, blank=True, null=True)
    remark = models.TextField(blank=True, null=True)

    changed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    changed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.grievance_id}: {self.old_status} → {self.new_status}"


class Resolution(models.Model):
    grievance = models.OneToOneField(
        Grievance,
        on_delete=models.CASCADE,
        related_name="resolution"
    )

    description = models.TextField()
    evidence = models.FileField(
        upload_to="resolutions/",
        blank=True,
        null=True
    )

    resolved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True
    )

    resolved_at = models.DateTimeField(auto_now_add=True)

    @property
    def resolution_evidences(self):
        return self.grievance.evidences.filter(evidence_type="RESOLUTION")

    def __str__(self):
        return f"Resolution - Grievance #{self.grievance.id}"


class ResolutionHistory(models.Model):
    grievance = models.ForeignKey(
        Grievance,
        on_delete=models.CASCADE,
        related_name="resolution_history"
    )
    cycle_number = models.PositiveIntegerField(default=1)
    description = models.TextField()
    evidence = models.FileField(
        upload_to="resolutions/",
        blank=True,
        null=True
    )
    resolved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    resolved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["cycle_number", "resolved_at"]

    def __str__(self):
        return f"Resolution Cycle #{self.cycle_number} for Grievance #{self.grievance.id}"



class Evidence(models.Model):
    EVIDENCE_TYPE_CHOICES = [
        ("CITIZEN_REPORT", "Citizen Report"),
        ("RESOLUTION", "Resolution"),
    ]

    grievance = models.ForeignKey(
        Grievance,
        on_delete=models.CASCADE,
        related_name="evidences"
    )
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploaded_evidences"
    )
    evidence_type = models.CharField(
        max_length=30,
        choices=EVIDENCE_TYPE_CHOICES,
        default="CITIZEN_REPORT"
    )
    file = models.FileField(upload_to="resolutions/")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True, null=True)
    is_public = models.BooleanField(default=True)

    class Meta:
        ordering = ["uploaded_at"]

    def __str__(self):
        return f"{self.evidence_type} Evidence #{self.id} for Grievance #{self.grievance.id}"



class Feedback(models.Model):
    grievance = models.OneToOneField(
        Grievance,
        on_delete=models.CASCADE,
        related_name="feedback"
    )

    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback - Grievance #{self.grievance.id}"


class Notification(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="notifications"
    )
    title = models.CharField(max_length=255)
    message = models.TextField()
    link = models.CharField(max_length=255, blank=True, null=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Notification for {self.user.username}: {self.title}"