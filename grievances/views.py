import os
import logging
from django.contrib.auth.models import User
from django.db import models
from django.http import HttpResponse

logger = logging.getLogger(__name__)
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Grievance, Assignment, Department, StatusHistory, Resolution, ResolutionHistory, Feedback, Location, GrievanceAttachment, Notification

from .permissions import IsAdmin
from .serializers import (
    GrievanceSerializer,
    AssignmentSerializer,
    ResolutionSerializer,
    FeedbackSerializer,
    AIAnalysisSerializer,
    DepartmentSerializer,
    PublicGrievanceSerializer,
    NotificationSerializer,
)
from .services.ai_service import run_ai_analysis_for_grievance
from .services.pdf_service import generate_grievance_pdf
from django.http import Http404


def create_notification(user, title, message, link=""):
    if not user:
        return None
    try:
        return Notification.objects.create(
            user=user,
            title=title,
            message=str(message),
            link=link or ""
        )
    except Exception as e:
        logger.warning(f"Failed to create notification: {e}")
        return None


def get_grievance_or_404(pk):
    if not pk:
        raise Http404("Grievance not found.")
    val_str = str(pk).strip()

    # 1. Exact grievance_number match (e.g. GRV-7K4P92X1)
    g = Grievance.objects.filter(grievance_number__iexact=val_str).first()
    if g:
        return g

    # 2. Integer primary key match (e.g. 18)
    if val_str.isdigit():
        g = Grievance.objects.filter(id=int(val_str)).first()
        if g:
            return g

    # 3. Stripped prefix match (e.g. GRV-18 or GRV#18)
    clean_str = val_str.replace("GRV-", "").replace("GRV#", "").replace("#", "").strip()
    if clean_str.isdigit():
        g = Grievance.objects.filter(id=int(clean_str)).first()
        if g:
            return g

    raise Http404("Grievance not found.")


class PublicGrievanceTrackView(APIView):
    """
    Public Grievance Tracking endpoint.
    Allows citizens and public users to track a grievance using public grievance_number or ID.
    Returns strictly sanitized public information via PublicGrievanceSerializer:
    - Public grievance number
    - Issue / title
    - Complaint status
    - Department
    - Location where appropriate
    - Timeline
    - Public resolution evidence
    EXCLUDES: citizen email, phone number, password, internal database IDs, private officer information, internal admin notes.
    """
    authentication_classes = []
    permission_classes = []

    def get(self, request, pk):
        try:
            grievance = get_grievance_or_404(pk)
        except Http404:
            return Response({"error": "Grievance not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = PublicGrievanceSerializer(grievance, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class GrievanceListCreateView(generics.ListCreateAPIView):
    serializer_class = GrievanceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        profile = getattr(user, "profile", None)
        role = profile.role if profile else ("ADMIN" if user.is_superuser else "CITIZEN")

        if role == "ADMIN" or user.is_superuser:
            return Grievance.objects.all().order_by("-created_at")

        if role == "OFFICER":
            user_dept = profile.department if profile else None
            if user_dept:
                return Grievance.objects.filter(
                    models.Q(assignments__department=user_dept) | models.Q(assignments__officer=user)
                ).distinct().order_by("-created_at")
            return Grievance.objects.filter(assignments__officer=user).distinct().order_by("-created_at")

        return Grievance.objects.filter(citizen=user).order_by("-created_at")

    def perform_create(self, serializer):
        req = self.request
        privacy_val = str(req.data.get("privacy", "PUBLIC")).upper()
        if privacy_val not in ["PUBLIC", "PROTECTED"]:
            privacy_val = "PUBLIC"

        lang_input = req.data.get("language") or req.data.get("original_language") or ""
        from .services.translation_service import detect_language, normalize_lang_code
        title_str = str(req.data.get("title") or "")
        desc_str = str(req.data.get("description") or "")
        full_text = f"{title_str} {desc_str}".strip()

        if lang_input and str(lang_input).strip().lower() != "auto":
            lang_code = normalize_lang_code(lang_input)
        else:
            lang_code = detect_language(full_text)

        grievance = serializer.save(citizen=req.user, privacy=privacy_val, language=lang_code)


        address = req.data.get("address") or req.data.get("location") or ""
        latitude = req.data.get("latitude")
        longitude = req.data.get("longitude")
        location_source = str(req.data.get("location_source") or "GPS").upper()
        if location_source not in ["GPS", "MANUAL_MAP", "MANUAL_ADDRESS"]:
            location_source = "GPS"

        accuracy_raw = req.data.get("accuracy_meters")
        if accuracy_raw is None or accuracy_raw == "":
            accuracy_raw = req.data.get("location_accuracy")
        try:
            accuracy_val = float(accuracy_raw) if accuracy_raw not in [None, ""] else None
        except (ValueError, TypeError):
            accuracy_val = None


        if latitude is not None or longitude is not None or address:
            try:
                lat_val = float(latitude) if latitude not in [None, ""] else None
                lng_val = float(longitude) if longitude not in [None, ""] else None
            except (ValueError, TypeError):
                lat_val = None
                lng_val = None

            from .services.ai_service import clean_location_address, reverse_geocode_coordinates
            clean_addr = clean_location_address(address, lat_val, lng_val)
            if clean_addr == "Address not available" and lat_val is not None and lng_val is not None:
                rev_res = reverse_geocode_coordinates(lat_val, lng_val)
                if rev_res.get("status") == "success" and rev_res.get("address"):
                    clean_addr = rev_res["address"]

            Location.objects.create(
                grievance=grievance,
                address=clean_addr if clean_addr != "Address not available" else "",
                latitude=lat_val,
                longitude=lng_val,
                location_source=location_source,
                accuracy_meters=accuracy_val
            )



        if req.FILES:
            for file_key in req.FILES:
                uploaded_file = req.FILES[file_key]
                if file_key != "audio" and file_key != "voice":
                    GrievanceAttachment.objects.create(
                        grievance=grievance,
                        file=uploaded_file
                    )

        StatusHistory.objects.create(
            grievance=grievance,
            old_status="",
            new_status="SUBMITTED",
            event_type="SUBMITTED",
            actor_role="Citizen",
            changed_by=req.user,
            remark="Grievance submitted by citizen."
        )

        create_notification(
            user=req.user,
            title="Grievance Submitted",
            message=f"Your grievance {grievance.grievance_number} has been submitted successfully.",
            link=f"track.html?id={grievance.grievance_number}"
        )

        # Trigger AI Analysis immediately upon submission
        try:
            from .services.ai_service import run_ai_analysis_for_grievance
            run_ai_analysis_for_grievance(grievance)
        except Exception as ai_err:
            logger.warning(f"Auto AI triage warning: {ai_err}")

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        grievance = Grievance.objects.select_related("location", "ai_analysis").get(pk=serializer.instance.pk)
        res_serializer = self.get_serializer(grievance)
        headers = self.get_success_headers(res_serializer.data)
        return Response(res_serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class GrievanceDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = GrievanceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        profile = getattr(user, "profile", None)
        role = profile.role if profile else ("ADMIN" if user.is_superuser else "CITIZEN")

        if role == "ADMIN" or user.is_superuser:
            return Grievance.objects.all()

        if role == "OFFICER":
            user_dept = profile.department if profile else None
            officer_type = getattr(profile, "officer_type", None)
            if officer_type == "GENERAL_OFFICER":
                return Grievance.objects.all()
            if user_dept:
                return Grievance.objects.filter(
                    models.Q(assignments__department=user_dept) | models.Q(assignments__officer=user)
                ).distinct()
            return Grievance.objects.filter(assignments__officer=user).distinct()

        return Grievance.objects.filter(citizen=user)


    def get_object(self):
        queryset = self.get_queryset()
        pk = self.kwargs.get("pk")
        obj = get_grievance_or_404(pk)

        # Ensure object is in user's authorized queryset
        if not queryset.filter(pk=obj.pk).exists():
            raise Http404("No Grievance matches the given query.")

        self.check_object_permissions(self.request, obj)
        return obj




    def perform_update(self, serializer):
        user = self.request.user
        role = getattr(getattr(user, "profile", None), "role", None)
        old_status = serializer.instance.status
        new_status = serializer.validated_data.get("status", old_status)

        if new_status != old_status and not (role in ["OFFICER", "ADMIN"] or user.is_superuser):
            raise PermissionDenied("Only officers and admins are authorized to change grievance status.")

        instance = serializer.save()

        dept_id = self.request.data.get("department_id") or self.request.data.get("department")
        if dept_id and (role in ["OFFICER", "ADMIN"] or user.is_superuser):
            try:
                dept = Department.objects.get(pk=dept_id)
                Assignment.objects.update_or_create(
                    grievance=instance,
                    defaults={"department": dept}
                )
            except (Department.DoesNotExist, ValueError, TypeError):
                pass

        if old_status != instance.status:
            ev_type = "WORK_STARTED" if instance.status == "IN_PROGRESS" else f"STATUS_{instance.status}"
            role_str = "Officer" if role in ["OFFICER", "ADMIN"] else "User"
            StatusHistory.objects.create(
                grievance=instance,
                old_status=old_status,
                new_status=instance.status,
                event_type=ev_type,
                actor_role=role_str,
                changed_by=user,
                remark=f"Status updated from {old_status} to {instance.status} by {user.username}."
            )


class GrievanceAssignView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request, pk):
        try:
            grievance = get_grievance_or_404(pk)
        except Http404:
            return Response({"error": "Grievance not found."}, status=status.HTTP_404_NOT_FOUND)

        officer_id = request.data.get("officer") or request.data.get("officer_id")
        department_id = request.data.get("department") or request.data.get("department_id")

        if not officer_id and not department_id:
            return Response(
                {"error": "At least one of officer or department must be provided."},
                status=status.HTTP_400_BAD_REQUEST
            )

        officer = None
        if officer_id:
            try:
                officer = User.objects.get(pk=officer_id)
            except User.DoesNotExist:
                return Response({"error": "Officer not found."}, status=status.HTTP_400_BAD_REQUEST)

        department = None
        if department_id:
            try:
                department = Department.objects.get(pk=department_id)
            except Department.DoesNotExist:
                return Response({"error": "Department not found."}, status=status.HTTP_400_BAD_REQUEST)

        assignment, created = Assignment.objects.update_or_create(
            grievance=grievance,
            defaults={
                "officer": officer,
                "department": department
            }
        )

        old_status = grievance.status
        if old_status in ["SUBMITTED", "UNDER_REVIEW", "AI_PROCESSING"]:
            grievance.status = "ASSIGNED"
            grievance.save()
            dept_name = department.name if department else "Department"
            StatusHistory.objects.create(
                grievance=grievance,
                old_status=old_status,
                new_status="ASSIGNED",
                event_type="ASSIGNED",
                actor_role="Admin",
                changed_by=request.user,
                remark=f"Assigned to {dept_name}."
            )

        serializer = AssignmentSerializer(assignment)
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
from django.db import transaction
from PIL import Image
from .models import Grievance, Assignment, Department, StatusHistory, Resolution, Feedback, Location, GrievanceAttachment, Notification, Evidence

class GrievanceResolveView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            grievance = get_grievance_or_404(pk)
        except Http404:
            return Response({"error": "Grievance not found."}, status=status.HTTP_404_NOT_FOUND)

        user = request.user
        profile = getattr(user, "profile", None)
        role = getattr(profile, "role", None)

        if role == "CITIZEN":
            return Response(
                {"error": "Citizen accounts cannot submit official resolution evidence."},
                status=status.HTTP_403_FORBIDDEN
            )

        is_admin = role == "ADMIN" or user.is_superuser
        user_dept = getattr(profile, "department", None)
        officer_type = getattr(profile, "officer_type", None)

        is_assigned_officer = False
        if role == "OFFICER":
            is_direct_officer = Assignment.objects.filter(grievance=grievance, officer=user).exists()
            is_dept_officer = Assignment.objects.filter(grievance=grievance, department=user_dept).exists() if user_dept else False
            is_general_officer = officer_type == "GENERAL_OFFICER" or not Assignment.objects.filter(grievance=grievance).exists()
            is_assigned_officer = is_direct_officer or is_dept_officer or is_general_officer

        if not (is_admin or is_assigned_officer):
            return Response(
                {"error": "You are not authorized to resolve this grievance."},
                status=status.HTTP_403_FORBIDDEN
            )

        description = request.data.get("description")
        if not description or not str(description).strip():
            return Response(
                {"description": ["This field is required."]},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Collect uploaded evidence files
        uploaded_files = []
        if request.FILES:
            for key in request.FILES:
                uploaded_files.extend(request.FILES.getlist(key))

        if not uploaded_files:
            # Check single evidence field in data if passed as file
            single_ev = request.data.get("evidence")
            if hasattr(single_ev, "read"):
                uploaded_files.append(single_ev)

        # REQUIRED EVIDENCE RULE: Must provide at least one valid after-repair photograph
        if not uploaded_files:
            return Response(
                {"error": "Please upload at least one resolution photograph before marking this grievance as resolved."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate each uploaded evidence file server-side
        allowed_exts = [".jpg", ".jpeg", ".png", ".webp"]
        allowed_mimes = ["image/jpeg", "image/png", "image/webp"]
        max_file_size = 10 * 1024 * 1024  # 10MB limit

        for f in uploaded_files:
            if f.size > max_file_size:
                return Response(
                    {"error": f"File '{f.name}' exceeds the maximum allowed size limit of 10MB."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            ext = os.path.splitext(f.name)[1].lower() if f.name else ""
            content_type = getattr(f, "content_type", "").lower()

            if ext not in allowed_exts or (content_type and content_type not in allowed_mimes):
                return Response(
                    {"error": "Invalid resolution evidence file. Please upload a JPG, PNG or WEBP image."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Image integrity check
            try:
                f.seek(0)
                img = Image.open(f)
                img.verify()
                f.seek(0)
            except Exception:
                return Response(
                    {"error": "Invalid resolution evidence file. Please upload a JPG, PNG or WEBP image."},
                    status=status.HTTP_400_BAD_REQUEST
                )

        resolution_date = request.data.get("resolved_at") or request.data.get("resolution_date")

        with transaction.atomic():
            # Save resolution evidence database records
            created_evidences = []
            for f in uploaded_files:
                ev = Evidence.objects.create(
                    grievance=grievance,
                    uploaded_by=user,
                    evidence_type="RESOLUTION",
                    file=f,
                    description="Official after-repair photograph",
                    is_public=True
                )
                created_evidences.append(ev)

            first_evidence_file = created_evidences[0].file if created_evidences else None

            resolution, created = Resolution.objects.update_or_create(
                grievance=grievance,
                defaults={
                    "description": str(description).strip(),
                    "resolved_by": user,
                    "evidence": first_evidence_file
                }
            )

            cycle_num = ResolutionHistory.objects.filter(grievance=grievance).count() + 1
            ResolutionHistory.objects.create(
                grievance=grievance,
                cycle_number=cycle_num,
                description=str(description).strip(),
                evidence=first_evidence_file,
                resolved_by=user
            )

            if resolution_date:
                try:
                    from django.utils.dateparse import parse_datetime
                    dt = parse_datetime(str(resolution_date))
                    if dt:
                        resolution.resolved_at = dt
                        resolution.save()
                except Exception:
                    pass

            if created_evidences:
                StatusHistory.objects.create(
                    grievance=grievance,
                    old_status=grievance.status,
                    new_status=grievance.status,
                    event_type="RESOLUTION_EVIDENCE_UPLOADED",
                    actor_role="Officer",
                    changed_by=user,
                    remark=f"Uploaded {len(created_evidences)} after-repair photograph(s)."
                )

            old_status = grievance.status
            grievance.status = "RESOLVED"
            grievance.verified_by_citizen = False
            grievance.save()

            event_type = "RESOLVED_AGAIN" if old_status == "REOPENED" else "RESOLVED"
            StatusHistory.objects.create(
                grievance=grievance,
                old_status=old_status,
                new_status="RESOLVED",
                event_type=event_type,
                actor_role="Officer",
                changed_by=user,
                remark=str(description).strip()
            )

            notif_msg = f"Your reopened grievance {grievance.grievance_number or grievance.id} has been resolved again by department officer. Please review the updated resolution." if old_status == "REOPENED" else f"Grievance {grievance.grievance_number or grievance.id} has been marked as resolved by department officer. Please verify the after-repair evidence."
            create_notification(
                user=grievance.citizen,
                title="Grievance Resolved with Evidence" if old_status != "REOPENED" else "Reopened Grievance Resolved Again",
                message=notif_msg,
                link=f"track.html?id={grievance.grievance_number or grievance.id}"
            )


        serializer = ResolutionSerializer(resolution, context={"request": request})
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)



class GrievanceFeedbackView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            grievance = get_grievance_or_404(pk)
        except Http404:
            return Response({"error": "Grievance not found."}, status=status.HTTP_404_NOT_FOUND)

        user = request.user
        if grievance.citizen != user:
            return Response(
                {"error": "Only the citizen who submitted this grievance can provide feedback."},
                status=status.HTTP_403_FORBIDDEN
            )

        if grievance.status not in ["RESOLVED", "CLOSED"]:
            return Response(
                {"error": "Feedback can only be submitted for resolved or closed grievances."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if hasattr(grievance, "feedback"):
            return Response(
                {"error": "Feedback has already been submitted for this grievance."},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = FeedbackSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        feedback = serializer.save(grievance=grievance)
        return Response(FeedbackSerializer(feedback).data, status=status.HTTP_201_CREATED)


class GrievanceVerifyView(APIView):
    """
    Citizen Grievance Verification & Reopen API.
    - action == "confirm": Marks grievance CLOSED and verified_by_citizen = True.
    - action == "reopen": Validates status, changes status to REOPENED, logs reopen_reason, alerts officer & department.
    """
    permission_classes = [AllowAny]

    def post(self, request, pk):
        try:
            grievance = get_grievance_or_404(pk)
        except Http404:
            return Response({"error": "Grievance not found."}, status=status.HTTP_404_NOT_FOUND)

        if request.user and request.user.is_authenticated and not (request.user.is_superuser or getattr(getattr(request.user, "profile", None), "role", None) == "ADMIN"):
            if grievance.citizen != request.user:
                return Response(
                    {"error": "Only the citizen who submitted this grievance can verify or reopen it."},
                    status=status.HTTP_403_FORBIDDEN
                )

        action = str(request.data.get("action", "")).lower()
        if action not in ["confirm", "verify", "reopen"]:
            return Response(
                {"error": "Invalid action. Must be 'confirm' or 'reopen'."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if action in ["confirm", "verify"]:
            if grievance.status not in ["RESOLVED"]:
                return Response(
                    {"error": f"Grievance cannot be confirmed in '{grievance.status}' status."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            old_status = grievance.status
            grievance.status = "CLOSED"
            grievance.verified_by_citizen = True
            grievance.save()

            StatusHistory.objects.create(
                grievance=grievance,
                old_status=old_status,
                new_status="CLOSED",
                event_type="CITIZEN_CONFIRMED",
                actor_role="Citizen",
                changed_by=request.user if request.user.is_authenticated else None,
                remark="Citizen verified resolution."
            )

            if grievance.citizen:
                create_notification(
                    user=grievance.citizen,
                    title="Grievance Closed",
                    message=f"Thank you for verifying resolution of grievance {grievance.grievance_number or grievance.id}.",
                    link=f"track.html?id={grievance.grievance_number or grievance.id}"
                )

            return Response({
                "message": "Grievance resolution confirmed and closed.",
                "status": grievance.status,
                "verified_by_citizen": grievance.verified_by_citizen
            }, status=status.HTTP_200_OK)

        elif action == "reopen":
            if grievance.status == "REOPENED":
                return Response(
                    {"error": "This grievance has already been reopened and is currently under officer review."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            if grievance.status not in ["RESOLVED", "CLOSED"]:
                return Response(
                    {"error": f"Only resolved grievances can be reopened. Current status is '{grievance.status}'."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            reason = request.data.get("reason") or request.data.get("reopen_reason")
            if not reason or not str(reason).strip():
                return Response(
                    {"error": "A valid reason must be provided when reopening a grievance."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            old_status = grievance.status
            grievance.status = "REOPENED"
            grievance.verified_by_citizen = False
            grievance.reopen_reason = str(reason).strip()
            grievance.save()

            StatusHistory.objects.create(
                grievance=grievance,
                old_status=old_status,
                new_status="REOPENED",
                event_type="REOPENED",
                actor_role="Citizen",
                changed_by=request.user if request.user.is_authenticated else None,
                remark=str(reason).strip()
            )

            # Department and Officer Notifications
            dept = None
            ass = grievance.assignments.first()
            if ass and ass.department:
                dept = ass.department
            elif hasattr(grievance, "ai_analysis") and grievance.ai_analysis and grievance.ai_analysis.department:
                dept = grievance.ai_analysis.department

            officers_to_notify = set()
            if ass and ass.officer:
                officers_to_notify.add(ass.officer)
            if dept:
                for off_prof in dept.officers.select_related("user").all():
                    officers_to_notify.add(off_prof.user)

            reopen_msg = f"Grievance {grievance.grievance_number or grievance.id} was reopened by citizen: {reason}"
            for off in officers_to_notify:
                create_notification(
                    user=off,
                    title="Grievance Reopened by Citizen",
                    message=reopen_msg,
                    link=f"officers/complaint-view.html?id={grievance.grievance_number or grievance.id}"
                )

            if grievance.citizen:
                create_notification(
                    user=grievance.citizen,
                    title="Grievance Reopened",
                    message=f"Grievance {grievance.grievance_number or grievance.id} has been reopened and sent for officer review.",
                    link=f"track.html?id={grievance.grievance_number or grievance.id}"
                )

            return Response({
                "message": "Grievance successfully reopened and assigned officer notified.",
                "status": grievance.status,
                "reopen_reason": grievance.reopen_reason
            }, status=status.HTTP_200_OK)



class NotificationListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        notifications = Notification.objects.filter(user=request.user)
        unread_count = notifications.filter(is_read=False).count()
        serializer = NotificationSerializer(notifications[:30], many=True)
        return Response({
            "unread_count": unread_count,
            "results": serializer.data
        }, status=status.HTTP_200_OK)


class NotificationReadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk=None):
        if pk == "read-all" or request.path.endswith("read-all/"):
            Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
            return Response({"message": "All notifications marked as read."}, status=status.HTTP_200_OK)

        try:
            notif = Notification.objects.get(pk=pk, user=request.user)
            notif.is_read = True
            notif.save()
            return Response({"message": "Notification marked as read."}, status=status.HTTP_200_OK)
        except Notification.DoesNotExist:
            return Response({"error": "Notification not found."}, status=status.HTTP_404_NOT_FOUND)


class GrievanceAnalyzeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            grievance = get_grievance_or_404(pk)
        except Http404:
            return Response({"error": "Grievance not found."}, status=status.HTTP_404_NOT_FOUND)

        user = request.user
        role = getattr(getattr(user, "profile", None), "role", None)
        is_admin = role == "ADMIN" or user.is_superuser
        is_officer = role == "OFFICER"
        is_owner = grievance.citizen == user

        if not (is_admin or is_officer or is_owner):
            return Response(
                {"error": "You are not authorized to analyze this grievance."},
                status=status.HTTP_403_FORBIDDEN
            )

        ai_analysis = run_ai_analysis_for_grievance(grievance)
        serializer = AIAnalysisSerializer(ai_analysis)
        return Response(serializer.data, status=status.HTTP_200_OK)



class DepartmentListCreateView(generics.ListCreateAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated(), IsAdmin()]
        return [IsAuthenticated()]


class DepartmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer

    def get_permissions(self):
        if self.request.method in ["PUT", "PATCH", "DELETE"]:
            return [IsAuthenticated(), IsAdmin()]
        return [IsAuthenticated()]


class GrievanceReportView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        try:
            grievance = get_grievance_or_404(pk)
        except Http404:
            return Response({"error": "Grievance not found."}, status=status.HTTP_404_NOT_FOUND)

        val_str = str(pk).strip()
        is_integer_pk = val_str.isdigit()

        if is_integer_pk:
            if not (request.user and request.user.is_authenticated):
                return Response({"detail": "Authentication credentials were not provided."}, status=status.HTTP_401_UNAUTHORIZED)

            user = request.user
            role = getattr(getattr(user, "profile", None), "role", None)

            is_admin = role == "ADMIN" or user.is_superuser
            is_owner = grievance.citizen == user

            is_authorized_officer = False
            if role == "OFFICER":
                user_dept = getattr(getattr(user, "profile", None), "department", None)
                is_assigned_officer = Assignment.objects.filter(grievance=grievance, officer=user).exists()
                is_dept_officer = Assignment.objects.filter(grievance=grievance, department=user_dept).exists() if user_dept else False
                is_authorized_officer = is_assigned_officer or is_dept_officer

            if not (is_admin or is_owner or is_authorized_officer):
                return Response(
                    {"error": "You are not authorized to view or download this grievance report."},
                    status=status.HTTP_403_FORBIDDEN
                )

        pdf_bytes = generate_grievance_pdf(grievance)
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        ref_no = grievance.grievance_number or f"GRV-{grievance.id:06d}"
        response["Content-Disposition"] = f'attachment; filename="NirnayAI_{ref_no}.pdf"'
        return response


import tempfile
from .services.speech_service import SpeechService, transcribe_audio_file


class GrievanceVoiceTranscribeView(APIView):
    """
    Endpoint for transcribing voice complaint audio files (.wav, .mp3, .ogg, .webm, .m4a).
    Accepts uploaded audio file and optional language code, returning speech-to-text transcript for citizen review & editing.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        audio_file = request.FILES.get("audio") or request.FILES.get("file") or request.FILES.get("voice")
        if not audio_file:
            return Response(
                {"success": False, "error": "No audio file provided."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate file size (up to 20MB limit)
        if audio_file.size > 20 * 1024 * 1024:
            return Response(
                {"success": False, "error": "Audio file size exceeds the maximum allowed limit of 20MB."},
                status=status.HTTP_400_BAD_REQUEST
            )

        language = request.POST.get("language") or request.data.get("language") or "auto"
        mode = request.POST.get("mode") or request.data.get("mode") or "transcribe"
        ext = os.path.splitext(audio_file.name)[1].lower() or ".wav"
        
        logger.info(f"[Transcribe API] Incoming audio file: name='{audio_file.name}', size={audio_file.size} bytes, content_type='{audio_file.content_type}', language='{language}', mode='{mode}'")

        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            for chunk in audio_file.chunks():
                tmp.write(chunk)
            tmp_path = tmp.name

        try:
            result = SpeechService.transcribe(tmp_path, language=language, mode=mode)
            if result.get("success"):
                logger.info(f"[Transcribe API] Success: transcript len={len(result.get('transcript', ''))}")
                return Response(result, status=status.HTTP_200_OK)
            else:
                logger.warning(f"[Transcribe API] Transcription failed: {result.get('error')}")
                return Response(result, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"[Transcribe API] Exception during transcription: {e}", exc_info=True)
            return Response(
                {"success": False, "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."},
                status=status.HTTP_400_BAD_REQUEST
            )
        finally:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except Exception:
                    pass


from .services.translation_service import TranslationService, detect_language


class TranslationAPIView(APIView):
    """
    Modular Translation API endpoint.
    Translates provided text to target language while preserving privacy.
    API Key remains strictly server-side.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        text = request.data.get("text", "")
        target_language = request.data.get("target_language") or request.data.get("target_lang") or "en"
        source_language = request.data.get("source_language") or request.data.get("source_lang") or "auto"

        if not text or not str(text).strip():
            return Response(
                {
                    "original_text": text,
                    "source_language": source_language,
                    "translated_text": text,
                    "target_language": target_language,
                    "is_translated": False,
                },
                status=status.HTTP_200_OK
            )

        res = TranslationService.translate(text, target_language=target_language, source_language=source_language)
        return Response(res, status=status.HTTP_200_OK)


class GrievanceTranslateView(APIView):
    """
    Officer Translation Endpoint for Grievances.
    Returns original grievance submission along with translated text for officer's preferred language.
    Does NOT overwrite the original citizen complaint in the database.
    """
    permission_classes = [AllowAny]

    def post(self, request, pk):
        try:
            grievance = get_grievance_or_404(pk)
        except Http404:
            return Response({"error": "Grievance not found."}, status=status.HTTP_404_NOT_FOUND)

        target_lang = request.data.get("target_language") or request.data.get("target_lang")
        if not target_lang and request.user and request.user.is_authenticated and hasattr(request.user, "profile"):
            target_lang = getattr(request.user.profile, "preferred_language", "en")
        if not target_lang:
            target_lang = "en"

        original_text = grievance.description or ""
        original_title = grievance.title or ""
        from .services.translation_service import detect_language
        full_text = f"{original_title} {original_text}".strip()
        auto_det = detect_language(full_text) if full_text else "en"
        original_lang = auto_det if (auto_det != "en" or not grievance.language) else grievance.language

        if grievance.language != original_lang:
            grievance.language = original_lang
            grievance.save(update_fields=["language"])


        trans_desc_res = TranslationService.translate(original_text, target_language=target_lang, source_language=original_lang)
        trans_title_res = TranslationService.translate(original_title, target_language=target_lang, source_language=original_lang) if original_title else {"translated_text": ""}

        ai_summary = ""
        trans_ai_summary = ""
        if hasattr(grievance, "ai_analysis") and grievance.ai_analysis:
            ai_summary = grievance.ai_analysis.summary or grievance.ai_analysis.core_issue or ""
            if ai_summary:
                trans_ai_res = TranslationService.translate(ai_summary, target_language=target_lang, source_language="en")
                trans_ai_summary = trans_ai_res.get("translated_text", ai_summary)

        res_desc = ""
        trans_res_desc = ""
        if hasattr(grievance, "resolution") and grievance.resolution:
            res_desc = grievance.resolution.description or ""
            if res_desc:
                trans_res = TranslationService.translate(res_desc, target_language=target_lang, source_language="auto")
                trans_res_desc = trans_res.get("translated_text", res_desc)

        return Response(
            {
                "grievance_id": grievance.id,
                "grievance_number": grievance.grievance_number,
                "original_language": original_lang,
                "original_title": original_title,
                "original_text": original_text,
                "target_language": target_lang,
                "translated_title": trans_title_res.get("translated_text", original_title),
                "translated_text": trans_desc_res.get("translated_text", original_text),
                "ai_summary_original": ai_summary,
                "ai_summary_translated": trans_ai_summary,
                "resolution_original": res_desc,
                "resolution_translated": trans_res_desc,
                "is_translated": trans_desc_res.get("is_translated", False),
            },
            status=status.HTTP_200_OK
        )


class ReverseGeocodeAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        lat = request.data.get("latitude")
        lng = request.data.get("longitude")
        if lat is None or lng is None:
            return Response(
                {"error": "Latitude and longitude coordinates are required.", "address": ""},
                status=status.HTTP_400_BAD_REQUEST
            )

        from .services.ai_service import reverse_geocode_coordinates
        res = reverse_geocode_coordinates(lat, lng)
        return Response(res, status=status.HTTP_200_OK)


