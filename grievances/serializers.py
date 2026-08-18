from rest_framework import serializers
from .models import Grievance, Assignment, Resolution, ResolutionHistory, Feedback, AIAnalysis, Location, GrievanceAttachment, GrievanceRelation, Department, Notification, Evidence




class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ["id", "name", "description", "is_active"]



from .services.ai_service import clean_location_address

class LocationSerializer(serializers.ModelSerializer):
    def to_representation(self, instance):
        ret = super().to_representation(instance)
        if ret.get("address"):
            ret["address"] = clean_location_address(ret["address"])
        return ret

    class Meta:
        model = Location
        fields = ["id", "address", "latitude", "longitude", "location_source", "accuracy_meters"]




class GrievanceAttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = GrievanceAttachment
        fields = ["id", "file", "uploaded_at"]


class EvidenceSerializer(serializers.ModelSerializer):
    uploaded_by_username = serializers.CharField(source="uploaded_by.username", read_only=True, allow_null=True)

    class Meta:
        model = Evidence
        fields = [
            "id",
            "grievance",
            "uploaded_by",
            "uploaded_by_username",
            "evidence_type",
            "file",
            "uploaded_at",
            "description",
            "is_public",
        ]
        read_only_fields = ["id", "grievance", "uploaded_by", "uploaded_at"]


class GrievanceRelationSerializer(serializers.ModelSerializer):
    related_grievance_title = serializers.CharField(source="related_grievance.title", read_only=True)

    class Meta:
        model = GrievanceRelation
        fields = [
            "id",
            "grievance",
            "related_grievance",
            "related_grievance_title",
            "similarity_score",
            "is_duplicate",
            "created_at",
        ]


class AIAnalysisSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True, allow_null=True)

    class Meta:
        model = AIAnalysis
        fields = [
            "id",
            "grievance",
            "issue_title",
            "core_issue",
            "summary",
            "keywords",
            "department",
            "department_name",
            "priority",
            "confidence",
            "detected_language",
            "processed_text",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "grievance", "created_at", "updated_at"]


class AssignmentSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True, allow_null=True)
    officer_name = serializers.CharField(source="officer.username", read_only=True, allow_null=True)

    class Meta:
        model = Assignment
        fields = ["id", "grievance", "department", "department_name", "officer", "officer_name", "assigned_at"]
        read_only_fields = ["id", "assigned_at"]


class ResolutionSerializer(serializers.ModelSerializer):
    evidences = serializers.SerializerMethodField()

    class Meta:
        model = Resolution
        fields = ["id", "grievance", "description", "evidence", "evidences", "resolved_by", "resolved_at"]
        read_only_fields = ["id", "grievance", "resolved_by", "resolved_at"]

    def get_evidences(self, obj):
        evs = obj.grievance.evidences.filter(evidence_type="RESOLUTION")
        return EvidenceSerializer(evs, many=True, context=self.context).data


class ResolutionHistorySerializer(serializers.ModelSerializer):
    resolved_by_name = serializers.SerializerMethodField()

    class Meta:
        model = ResolutionHistory
        fields = ["id", "grievance", "cycle_number", "description", "evidence", "resolved_by", "resolved_by_name", "resolved_at"]
        read_only_fields = ["id", "grievance", "resolved_at"]

    def get_resolved_by_name(self, obj):
        if not obj.resolved_by:
            return "Department Officer"
        return obj.resolved_by.get_full_name() or obj.resolved_by.username



class FeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = ["id", "grievance", "rating", "comment", "created_at"]
        read_only_fields = ["id", "grievance", "created_at"]

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value


def build_grievance_timeline(grievance, is_public=False):
    timeline = []
    created_dt = grievance.created_at

    # 1. Grievance Submitted
    citizen_name = "Anonymous Citizen" if (is_public and grievance.privacy == "PROTECTED") else (grievance.citizen.get_full_name() or grievance.citizen.username)
    timeline.append({
        "event_type": "SUBMITTED",
        "label": "Grievance Submitted",
        "date": created_dt.strftime("%d %b %Y") if created_dt else "",
        "time": created_dt.strftime("%I:%M %p") if created_dt else "",
        "timestamp": created_dt.isoformat() if created_dt else None,
        "actor": citizen_name,
        "role": "Citizen",
        "remark": "Grievance submitted by citizen."
    })

    # 2. Status History / Events
    history_records = grievance.status_history.select_related("changed_by").order_by("changed_at")
    for h in history_records:
        changed_dt = h.changed_at
        actor_name = "System"
        role_str = h.actor_role or "System"
        if h.changed_by:
            if is_public and getattr(getattr(h.changed_by, "profile", None), "role", None) == "CITIZEN" and grievance.privacy == "PROTECTED":
                actor_name = "Citizen"
            else:
                actor_name = h.changed_by.get_full_name() or h.changed_by.username
                if not h.actor_role:
                    role_str = getattr(getattr(h.changed_by, "profile", None), "role", "System").title()

        ev_type = h.event_type or f"STATUS_{h.new_status}"
        label_str = f"Status updated to {h.new_status.replace('_', ' ').title()}"
        if h.event_type == "AI_ANALYSIS_COMPLETED":
            label_str = "AI Analysis Completed"
            role_str = "AI System"
            actor_name = "Nirnay AI Engine"
        elif h.event_type == "DUPLICATE_CHECK_COMPLETED":
            label_str = "Duplicate Check Completed"
            role_str = "AI System"
            actor_name = "Nirnay AI Engine"
        elif h.event_type == "ASSIGNED":
            label_str = "Assigned to Department"
        elif h.event_type == "OFFICER_ACCEPTED":
            label_str = "Officer Accepted Assignment"
        elif h.event_type == "WORK_STARTED":
            label_str = "Work Started"
        elif h.event_type == "RESOLUTION_EVIDENCE_UPLOADED":
            label_str = "Resolution Evidence Uploaded"
        elif h.event_type == "RESOLVED":
            label_str = "Marked Resolved"
        elif h.event_type == "CITIZEN_CONFIRMED":
            label_str = "Citizen Verification Confirmed"
        elif h.event_type == "REOPENED":
            label_str = "Reopened by Citizen"

        timeline.append({
            "event_type": ev_type,
            "label": label_str,
            "date": changed_dt.strftime("%d %b %Y") if changed_dt else "",
            "time": changed_dt.strftime("%I:%M %p") if changed_dt else "",
            "timestamp": changed_dt.isoformat() if changed_dt else None,
            "actor": actor_name,
            "role": role_str,
            "remark": h.remark or (f"Status: {h.old_status} → {h.new_status}" if h.old_status and h.old_status != h.new_status else "")
        })

    # 3. Resolution Event (if resolution exists and not explicitly added via StatusHistory)
    if hasattr(grievance, "resolution") and grievance.resolution:
        res = grievance.resolution
        res_dt = res.resolved_at
        if not any(t["event_type"] == "RESOLVED" for t in timeline):
            resolver_name = "Department Officer" if is_public else (res.resolved_by.get_full_name() or res.resolved_by.username if res.resolved_by else "Officer")
            timeline.append({
                "event_type": "RESOLVED",
                "label": "Marked Resolved",
                "date": res_dt.strftime("%d %b %Y") if res_dt else "",
                "time": res_dt.strftime("%I:%M %p") if res_dt else "",
                "timestamp": res_dt.isoformat() if res_dt else None,
                "actor": resolver_name,
                "role": "Department Officer",
                "remark": res.description
            })

    # Sort timeline chronologically by timestamp
    timeline.sort(key=lambda x: x["timestamp"] or "")
    return timeline


LANG_META_MAP = {
    "en": {"name": "English", "label": "English"},
    "hi": {"name": "Hindi", "label": "हिन्दी"},
    "or": {"name": "Odia", "label": "ଓଡ଼ିଆ"},
    "bn": {"name": "Bengali", "label": "বাংলা"},
    "mr": {"name": "Marathi", "label": "मराठी"},
    "ta": {"name": "Tamil", "label": "தமிழ்"},
    "te": {"name": "Telugu", "label": "తెలుగు"},
    "kn": {"name": "Kannada", "label": "ಕನ್ನಡ"},
    "ml": {"name": "Malayalam", "label": "മലയാളം"},
    "gu": {"name": "Gujarati", "label": "ગુજરાતી"},
    "pa": {"name": "Punjabi", "label": "ਪੰਜਾਬੀ"},
}

def format_language_data(instance):
    from .services.translation_service import detect_language, normalize_lang_code
    lang_code = normalize_lang_code(instance.language)
    if not lang_code or lang_code == "auto" or (lang_code == "en" and instance.description and detect_language(f"{instance.title or ''} {instance.description or ''}") != "en"):
        text = f"{instance.title or ''} {instance.description or ''}".strip()
        if text:
            auto_det = detect_language(text)
            if auto_det:
                lang_code = auto_det

    if not lang_code:
        lang_code = "en"

    info = LANG_META_MAP.get(lang_code, {"name": lang_code.upper(), "label": lang_code.upper()})
    return {
        "original_language": lang_code,
        "original_language_name": info["name"],
        "original_language_label": info["label"],
        "original_language_display": f"{info['name']} ({info['label']})"
    }



class GrievanceSerializer(serializers.ModelSerializer):
    title = serializers.CharField(required=False, allow_blank=True, default="")
    location = LocationSerializer(read_only=True)
    ai_analysis = AIAnalysisSerializer(read_only=True)
    attachments = GrievanceAttachmentSerializer(many=True, read_only=True)
    evidences = EvidenceSerializer(many=True, read_only=True)
    related_complaints = GrievanceRelationSerializer(many=True, read_only=True)
    assignments = AssignmentSerializer(many=True, read_only=True)
    resolution = ResolutionSerializer(read_only=True)
    resolution_history = ResolutionHistorySerializer(many=True, read_only=True)


    submission_date = serializers.SerializerMethodField()
    submission_time = serializers.SerializerMethodField()
    submission_formatted = serializers.SerializerMethodField()

    duplicate_count = serializers.SerializerMethodField()
    related_count = serializers.SerializerMethodField()
    highest_similarity = serializers.SerializerMethodField()
    duplicate_status = serializers.SerializerMethodField()
    location_proximity = serializers.SerializerMethodField()
    category_match = serializers.SerializerMethodField()
    location_status = serializers.SerializerMethodField()
    timeline = serializers.SerializerMethodField()

    class Meta:
        model = Grievance
        fields = "__all__"
        read_only_fields = ["id", "citizen", "created_at", "updated_at"]

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        lang_data = format_language_data(instance)
        ret.update(lang_data)
        return ret


    def get_submission_date(self, obj):
        return obj.created_at.strftime("%d %B %Y") if obj.created_at else ""

    def get_submission_time(self, obj):
        return obj.created_at.strftime("%I:%M %p") if obj.created_at else ""

    def get_submission_formatted(self, obj):
        return obj.created_at.strftime("%d %b %Y at %I:%M %p") if obj.created_at else ""

    def get_duplicate_count(self, obj):
        return obj.related_complaints.filter(is_duplicate=True).count()

    def get_related_count(self, obj):
        return obj.related_complaints.count()

    def get_highest_similarity(self, obj):
        rel = obj.related_complaints.order_by("-similarity_score").first()
        return round(rel.similarity_score * 100, 1) if (rel and rel.similarity_score is not None) else 0.0

    def get_duplicate_status(self, obj):
        dup_cnt = self.get_duplicate_count(obj)
        high_sim = self.get_highest_similarity(obj)
        rel_cnt = self.get_related_count(obj)

        if dup_cnt > 0:
            return "Confirmed Duplicate"
        elif high_sim >= 70.0:
            return "Possible Duplicate"
        elif rel_cnt > 0:
            return "Related Issue"
        return "No Duplicate Detected"

    def get_location_proximity(self, obj):
        if not hasattr(obj, "location") or not obj.location or obj.location.latitude is None:
            return "Not Specified"
        rel_qs = obj.related_complaints.select_related("related_grievance__location")
        for rel in rel_qs:
            other_loc = getattr(rel.related_grievance, "location", None)
            if other_loc and other_loc.latitude is not None:
                # Lat/lng distance check
                lat_diff = abs(float(obj.location.latitude) - float(other_loc.latitude))
                lng_diff = abs(float(obj.location.longitude) - float(other_loc.longitude))
                if lat_diff < 0.01 and lng_diff < 0.01:
                    return "Nearby"
                elif lat_diff < 0.05 and lng_diff < 0.05:
                    return "Same Area"
        return "City Wide"

    def get_category_match(self, obj):
        assignment = obj.assignments.select_related("department").first()
        if assignment and assignment.department:
            return assignment.department.name
        if hasattr(obj, "ai_analysis") and obj.ai_analysis and obj.ai_analysis.department:
            return obj.ai_analysis.department.name
        return "General Civic"

    def get_location_status(self, obj):
        if hasattr(obj, "location") and obj.location and (obj.location.address or obj.location.latitude is not None):
            return "Location provided"
        return "Location not specified"

    def get_timeline(self, obj):
        return build_grievance_timeline(obj, is_public=False)


class PublicResolutionSerializer(serializers.ModelSerializer):
    evidences = serializers.SerializerMethodField()

    class Meta:
        model = Resolution
        fields = ["description", "evidence", "evidences", "resolved_at"]

    def get_evidences(self, obj):
        evs = obj.grievance.evidences.filter(evidence_type="RESOLUTION", is_public=True)
        return EvidenceSerializer(evs, many=True, context=self.context).data


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "title", "message", "link", "is_read", "created_at"]
        read_only_fields = ["id", "created_at"]


class PublicGrievanceSerializer(serializers.ModelSerializer):
    department_name = serializers.SerializerMethodField()
    location = serializers.SerializerMethodField()
    location_status = serializers.SerializerMethodField()
    submission_date = serializers.SerializerMethodField()
    submission_time = serializers.SerializerMethodField()
    submission_formatted = serializers.SerializerMethodField()
    resolution = PublicResolutionSerializer(read_only=True)
    resolution_history = ResolutionHistorySerializer(many=True, read_only=True)
    timeline = serializers.SerializerMethodField()

    class Meta:
        model = Grievance
        fields = [
            "grievance_number",
            "title",
            "description",
            "language",
            "processed_description",
            "status",
            "priority",
            "privacy",
            "reopen_reason",
            "department_name",
            "location",
            "location_status",
            "created_at",
            "updated_at",
            "submission_date",
            "submission_time",
            "submission_formatted",
            "timeline",
            "resolution",
            "resolution_history",
        ]


    def to_representation(self, instance):
        ret = super().to_representation(instance)
        lang_data = format_language_data(instance)
        ret.update(lang_data)
        return ret

    def get_department_name(self, obj):

        assignment = obj.assignments.select_related("department").first()
        if assignment and assignment.department:
            return assignment.department.name
        if hasattr(obj, "ai_analysis") and obj.ai_analysis and obj.ai_analysis.department:
            return obj.ai_analysis.department.name
        return "Unassigned"

    def get_location(self, obj):
        if not hasattr(obj, "location") or not obj.location:
            return None
        loc = obj.location
        if obj.privacy == "PROTECTED":
            return {
                "id": loc.id,
                "address": "General Area (Identity & Private Address Protected)",
                "latitude": float(loc.latitude) if loc.latitude is not None else None,
                "longitude": float(loc.longitude) if loc.longitude is not None else None,
            }
        return LocationSerializer(loc).data

    def get_location_status(self, obj):
        if hasattr(obj, "location") and obj.location and (obj.location.address or obj.location.latitude is not None):
            return "Location provided"
        return "Location not specified"

    def get_submission_date(self, obj):
        return obj.created_at.strftime("%d %B %Y") if obj.created_at else ""

    def get_submission_time(self, obj):
        return obj.created_at.strftime("%I:%M %p") if obj.created_at else ""

    def get_submission_formatted(self, obj):
        return obj.created_at.strftime("%d %b %Y at %I:%M %p") if obj.created_at else ""

    def get_timeline(self, obj):
        return build_grievance_timeline(obj, is_public=True)