from datetime import timedelta
from django.utils import timezone
from django.db import models
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from grievances.models import Grievance, Department, UserProfile, Assignment, AIAnalysis, Resolution, Feedback, Location


class AnalyticsSummaryView(APIView):
    """
    Role-based Analytics endpoint.
    Strictly scopes data based on request.user's role and assigned department on the backend.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        profile = getattr(user, "profile", None)
        role = profile.role if profile else ("ADMIN" if user.is_superuser else "CITIZEN")

        if role == "CITIZEN":
            return Response(
                {"error": "Citizens are not authorized to view operational or department analytics."},
                status=status.HTTP_403_FORBIDDEN
            )

        user_dept = profile.department if profile else None
        officer_type = getattr(profile, "officer_type", None)

        if role == "ADMIN" or user.is_superuser:
            grievances_qs = Grievance.objects.all()
            scope_name = "All System Grievances"
            scope_type = "SYSTEM"
        elif officer_type == "GENERAL_OFFICER":
            if user_dept:
                grievances_qs = Grievance.objects.filter(
                    models.Q(assignments__department=user_dept) | models.Q(assignments__officer=user)
                ).distinct()
                scope_name = f"{user_dept.name} (General Scope)"
            else:
                grievances_qs = Grievance.objects.filter(assignments__officer=user).distinct()
                scope_name = "Assigned General Scope"
            scope_type = "OPERATIONAL"
        else:
            # DEPARTMENT_OFFICER or default officer
            if user_dept:
                grievances_qs = Grievance.objects.filter(
                    models.Q(assignments__department=user_dept) | models.Q(assignments__officer=user)
                ).distinct()
                scope_name = user_dept.name
            else:
                grievances_qs = Grievance.objects.filter(assignments__officer=user).distinct()
                scope_name = "Assigned Department Scope"
            scope_type = "DEPARTMENT"

        total = grievances_qs.count()
        pending = grievances_qs.filter(status__in=["SUBMITTED", "AI_PROCESSING", "UNDER_REVIEW", "ASSIGNED"]).count()
        in_progress = grievances_qs.filter(status="IN_PROGRESS").count()
        resolved = grievances_qs.filter(status__in=["RESOLVED", "CLOSED"]).count()
        reopened = grievances_qs.filter(status="REOPENED").count()
        high_priority = grievances_qs.filter(priority__in=["HIGH", "CRITICAL"]).count()

        # Status breakdown
        statuses = ["SUBMITTED", "AI_PROCESSING", "UNDER_REVIEW", "ASSIGNED", "IN_PROGRESS", "RESOLVED", "CLOSED", "REOPENED"]
        status_breakdown = {s: grievances_qs.filter(status=s).count() for s in statuses}

        # Priority breakdown
        priorities = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        priority_breakdown = {p: grievances_qs.filter(priority=p).count() for p in priorities}

        # Department Workload breakdown
        dept_workload = {}
        if role == "ADMIN" or user.is_superuser:
            for dept in Department.objects.all():
                dept_count = Grievance.objects.filter(
                    models.Q(assignments__department=dept) | models.Q(ai_analysis__department=dept)
                ).distinct().count()
                dept_workload[dept.name] = dept_count
        elif user_dept:
            dept_workload[user_dept.name] = total

        # Resolution Time calculation
        resolutions = Resolution.objects.filter(grievance__in=grievances_qs)
        total_hours = 0
        resolved_count = 0
        for res in resolutions:
            if res.resolved_at and res.grievance.created_at:
                delta = res.resolved_at - res.grievance.created_at
                total_hours += delta.total_seconds() / 3600.0
                resolved_count += 1
        avg_resolution_hours = round(total_hours / resolved_count, 1) if resolved_count > 0 else 0.0

        # Aging Grievances count (> 7 days unresolved)
        seven_days_ago = timezone.now() - timedelta(days=7)
        aging_count = grievances_qs.exclude(status__in=["RESOLVED", "CLOSED"]).filter(created_at__lt=seven_days_ago).count()

        # Geographic Hotspots (Model 7 Interface Integration)
        from grievances.services.ai_service import run_geographic_hotspot_analysis

        locations = Location.objects.filter(
            grievance__in=grievances_qs,
            latitude__isnull=False,
            longitude__isnull=False
        ).select_related("grievance")

        hotspots = []
        location_data_list = []
        for loc in locations:
            g = loc.grievance
            ai = getattr(g, "ai_analysis", None)
            latest_assignment = g.assignments.select_related("department").first()
            dept_name = latest_assignment.department.name if latest_assignment and latest_assignment.department else (ai.department.name if ai and ai.department else "Unassigned")
            loc_dict = {
                "id": g.id,
                "grievance_number": g.grievance_number or f"GRV-{g.id:06d}",
                "title": g.title,
                "status": g.status,
                "priority": g.priority,
                "department": dept_name,
                "address": loc.address or f"Lat {loc.latitude}, Lng {loc.longitude}",
                "latitude": float(loc.latitude),
                "longitude": float(loc.longitude),
                "created_at": g.created_at.isoformat() if g.created_at else None
            }
            hotspots.append(loc_dict)
            location_data_list.append({
                "latitude": loc_dict["latitude"],
                "longitude": loc_dict["longitude"],
                "created_at": loc_dict["created_at"],
                "department": dept_name
            })

        hotspot_analysis = run_geographic_hotspot_analysis(location_data_list)

        # AI Performance & Acceptance
        ai_analyzed_count = AIAnalysis.objects.filter(grievance__in=grievances_qs).count()
        accepted_ai_count = 0
        for ai in AIAnalysis.objects.filter(grievance__in=grievances_qs).select_related("grievance", "department"):
            latest_assignment = ai.grievance.assignments.order_by("-assigned_at").first()
            if latest_assignment and latest_assignment.department == ai.department:
                accepted_ai_count += 1
        ai_acceptance_rate = round((accepted_ai_count / ai_analyzed_count) * 100, 1) if ai_analyzed_count > 0 else 100.0

        # Citizen Feedback Satisfaction
        feedbacks = Feedback.objects.filter(grievance__in=grievances_qs)
        total_rating = sum(f.rating for f in feedbacks)
        feedback_count = feedbacks.count()
        avg_rating = round(total_rating / feedback_count, 1) if feedback_count > 0 else 5.0

        # Duplicate / Related Cluster Statistics (Requirement 17)
        from grievances.models import GrievanceRelation
        relations = GrievanceRelation.objects.filter(grievance__in=grievances_qs)
        total_related_reports = relations.count()
        distinct_cluster_grievances = relations.values_list("grievance_id", flat=True).distinct().count()
        avg_related_per_issue = round(total_related_reports / total, 2) if total > 0 else 0.0

        duplicate_clusters_by_category = []
        for dept in Department.objects.all():
            dept_grievances = grievances_qs.filter(
                models.Q(assignments__department=dept) | models.Q(ai_analysis__department=dept)
            ).distinct()
            g_count = dept_grievances.count()
            dept_relations = GrievanceRelation.objects.filter(grievance__in=dept_grievances)
            rel_count = dept_relations.count()
            cluster_count = dept_relations.values_list("grievance_id", flat=True).distinct().count()
            if g_count > 0:
                duplicate_clusters_by_category.append({
                    "category": dept.name,
                    "grievances": g_count,
                    "related_reports": rel_count,
                    "clusters": cluster_count
                })

        return Response({
            "scope": {
                "role": role,
                "type": scope_type,
                "name": scope_name,
                "department_id": user_dept.id if user_dept else None,
                "officer_type": officer_type
            },
            "summary": {
                "total": total,
                "pending": pending,
                "in_progress": in_progress,
                "resolved": resolved,
                "reopened": reopened,
                "high_priority": high_priority,
                "aging_count": aging_count,
                "avg_resolution_hours": avg_resolution_hours,
                "ai_acceptance_rate": ai_acceptance_rate,
                "avg_rating": avg_rating,
                "total_related_reports": total_related_reports,
                "potential_duplicate_clusters": distinct_cluster_grievances
            },
            "status_breakdown": status_breakdown,
            "priority_breakdown": priority_breakdown,
            "department_workload": dept_workload,
            "geographic_hotspots": hotspots,
            "hotspot_analysis": hotspot_analysis,
            "duplicate_analytics": {
                "total_related_reports": total_related_reports,
                "potential_duplicate_clusters": distinct_cluster_grievances,
                "avg_related_per_issue": avg_related_per_issue,
                "clusters_by_category": duplicate_clusters_by_category
            }
        }, status=status.HTTP_200_OK)


class PublicAnalyticsSummaryView(APIView):
    """
    Public-facing unauthenticated aggregated civic analytics endpoint.
    Aggregates grievances by category/department, status, priority, and returns public-safe geographic issue points
    respecting citizen privacy settings (anonymizing identity and private addresses for PROTECTED grievances).
    """
    permission_classes = [AllowAny]

    def get(self, request):
        grievances_qs = Grievance.objects.all()

        total = grievances_qs.count()
        pending = grievances_qs.filter(status__in=["SUBMITTED", "AI_PROCESSING", "UNDER_REVIEW", "ASSIGNED"]).count()
        in_progress = grievances_qs.filter(status="IN_PROGRESS").count()
        resolved = grievances_qs.filter(status__in=["RESOLVED", "CLOSED"]).count()
        reopened = grievances_qs.filter(status="REOPENED").count()

        statuses = ["SUBMITTED", "AI_PROCESSING", "UNDER_REVIEW", "ASSIGNED", "IN_PROGRESS", "RESOLVED", "CLOSED", "REOPENED"]
        status_breakdown = {s: grievances_qs.filter(status=s).count() for s in statuses}

        priorities = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        priority_breakdown = {p: grievances_qs.filter(priority=p).count() for p in priorities}

        dept_workload = {}
        for dept in Department.objects.all():
            dept_count = Grievance.objects.filter(
                models.Q(assignments__department=dept) | models.Q(ai_analysis__department=dept)
            ).distinct().count()
            dept_workload[dept.name] = dept_count

        locations = Location.objects.filter(
            grievance__in=grievances_qs,
            latitude__isnull=False,
            longitude__isnull=False
        ).select_related("grievance")

        public_map_issues = []
        for loc in locations:
            g = loc.grievance
            ai = getattr(g, "ai_analysis", None)
            latest_assignment = g.assignments.select_related("department").first()
            dept_name = latest_assignment.department.name if latest_assignment and latest_assignment.department else (ai.department.name if ai and ai.department else "General Civic")

            address_str = loc.address or "Civic Location"
            if g.privacy == "PROTECTED":
                address_str = "General Area (Identity & Private Address Protected)"

            public_map_issues.append({
                "grievance_number": g.grievance_number or f"GRV-{g.id:06d}",
                "title": g.title or "Civic Issue",
                "status": g.status,
                "priority": g.priority,
                "privacy": g.privacy,
                "department": dept_name,
                "address": address_str,
                "latitude": float(loc.latitude),
                "longitude": float(loc.longitude),
                "created_at": g.created_at.isoformat() if g.created_at else None
            })

        return Response({
            "summary": {
                "total": total,
                "pending": pending,
                "in_progress": in_progress,
                "resolved": resolved,
                "reopened": reopened,
            },
            "status_breakdown": status_breakdown,
            "priority_breakdown": priority_breakdown,
            "department_workload": dept_workload,
            "public_map_issues": public_map_issues
        }, status=status.HTTP_200_OK)
