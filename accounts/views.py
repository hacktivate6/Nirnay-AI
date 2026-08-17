from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.db import models
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from grievances.models import UserProfile, Department
from grievances.permissions import IsAdmin


class RegisterView(APIView):
    """
    Public Citizen Registration endpoint.
    Strictly forces role to CITIZEN to prevent public creation of OFFICER or ADMIN accounts.
    """
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        username = request.data.get("username") or request.data.get("email") or request.data.get("name")
        password = request.data.get("password")
        email = request.data.get("email", "")

        if not username or not password:
            return Response(
                {"error": "Username/email and password are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {"error": "Username already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if email and User.objects.filter(email=email).exists():
            return Response(
                {"error": "Email already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = User.objects.create_user(
            username=username,
            password=password,
            email=email
        )

        # Public registrations are strictly CITIZEN accounts
        user.profile.role = "CITIZEN"
        user.profile.officer_type = None
        user.profile.save()

        return Response(
            {
                "message": "Citizen user registered successfully.",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "role": "CITIZEN"
                }
            },
            status=status.HTTP_201_CREATED
        )


class LoginView(APIView):
    """
    Unified JWT Login endpoint for all users (CITIZEN, OFFICER, ADMIN).
    Returns authenticated user details and role to allow frontend to route appropriately.
    """
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        username_or_email = request.data.get("username") or request.data.get("email")
        password = request.data.get("password")

        if not username_or_email or not password:
            return Response(
                {"error": "Username and password are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        username_clean = str(username_or_email).strip()
        target_user = User.objects.filter(
            models.Q(username__iexact=username_clean) | models.Q(email__iexact=username_clean)
        ).first()

        target_username = target_user.username if target_user else username_clean

        user = authenticate(
            username=target_username,
            password=password
        )

        if user is None:
            return Response(
                {"error": "Invalid username or password."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not user.is_active:
            return Response(
                {"error": "This account has been deactivated by an Administrator."},
                status=status.HTTP_403_FORBIDDEN
            )

        refresh = RefreshToken.for_user(user)
        profile = getattr(user, "profile", None)
        user_role = getattr(profile, "role", "CITIZEN") if profile else "CITIZEN"
        if user.is_superuser:
            user_role = "ADMIN"

        officer_type = getattr(profile, "officer_type", None) if profile else None
        pref_lang = getattr(profile, "preferred_language", "en") if profile else "en"

        return Response(
            {
                "message": "Login successful.",
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "role": user_role.lower(),
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "role": user_role,
                    "officer_type": officer_type,
                    "department_id": profile.department.id if profile and profile.department else None,
                    "department_name": profile.department.name if profile and profile.department else None,
                    "preferred_language": pref_lang,
                },
                "tokens": {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token)
                }
            },
            status=status.HTTP_200_OK
        )


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        profile = getattr(user, "profile", None)
        role = profile.role if profile else ("ADMIN" if user.is_superuser else "CITIZEN")
        dept = profile.department if profile else None
        officer_type = getattr(profile, "officer_type", None) if profile else None
        pref_lang = getattr(profile, "preferred_language", "en") if profile else "en"

        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": role,
                "officer_type": officer_type,
                "department_id": dept.id if dept else None,
                "department_name": dept.name if dept else None,
                "preferred_language": pref_lang,
                "is_active": user.is_active,
            }
        )

    def patch(self, request):
        user = request.user
        profile = getattr(user, "profile", None)
        if not profile:
            profile, _ = UserProfile.objects.get_or_create(user=user)

        data = request.data
        if "preferred_language" in data:
            profile.preferred_language = str(data["preferred_language"]).strip()
            profile.save()

        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": profile.role,
                "preferred_language": profile.preferred_language,
                "message": "User profile updated successfully."
            }
        )


class StaffOfficerManagementView(APIView):
    """
    Admin-only endpoint for managing staff officer accounts.
    Allows Admins to list all officers and create new Officer accounts.
    """
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        officer_profiles = UserProfile.objects.filter(role__in=["OFFICER", "ADMIN"]).select_related("user", "department")
        officers_data = []

        for p in officer_profiles:
            officers_data.append({
                "id": p.user.id,
                "username": p.user.username,
                "email": p.user.email,
                "role": p.role,
                "officer_type": p.officer_type,
                "is_active": p.user.is_active,
                "department_id": p.department.id if p.department else None,
                "department_name": p.department.name if p.department else "Unassigned",
                "date_joined": p.user.date_joined.strftime("%Y-%m-%d %H:%M") if p.user.date_joined else "",
            })

        return Response(officers_data, status=status.HTTP_200_OK)

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        email = request.data.get("email", "")
        department_id = request.data.get("department_id") or request.data.get("department")
        is_active = request.data.get("is_active", True)
        role = request.data.get("role", "OFFICER").upper()

        if role not in ["OFFICER", "ADMIN"]:
            role = "OFFICER"

        if not username or not password:
            return Response(
                {"error": "Username and password are required for staff creation."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {"error": f"Username '{username}' already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = User.objects.create_user(
            username=username,
            password=password,
            email=email,
            is_active=bool(is_active)
        )

        user.profile.role = role

        if department_id:
            try:
                dept = Department.objects.get(pk=department_id)
                user.profile.department = dept
            except Department.DoesNotExist:
                pass

        user.profile.save()

        return Response(
            {
                "message": f"Staff {role} account '{username}' created successfully.",
                "officer": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "role": user.profile.role,
                    "is_active": user.is_active,
                    "department_id": user.profile.department.id if user.profile.department else None,
                    "department_name": user.profile.department.name if user.profile.department else "Unassigned"
                }
            },
            status=status.HTTP_201_CREATED
        )


class StaffOfficerDetailView(APIView):
    """
    Admin-only endpoint to update or deactivate/remove a specific staff officer.
    """
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({"error": "Officer not found."}, status=status.HTTP_404_NOT_FOUND)

        data = request.data
        if "email" in data:
            user.email = data["email"]

        if "is_active" in data:
            user.is_active = bool(data["is_active"])

        if "password" in data and data["password"]:
            user.set_password(data["password"])

        user.save()

        profile = user.profile
        if "role" in data and data["role"].upper() in ["OFFICER", "ADMIN"]:
            profile.role = data["role"].upper()

        if "department_id" in data:
            dept_id = data["department_id"]
            if dept_id:
                try:
                    dept = Department.objects.get(pk=dept_id)
                    profile.department = dept
                except Department.DoesNotExist:
                    profile.department = None
            else:
                profile.department = None

        profile.save()

        return Response(
            {
                "message": f"Officer '{user.username}' updated successfully.",
                "officer": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "role": profile.role,
                    "is_active": user.is_active,
                    "department_id": profile.department.id if profile.department else None,
                    "department_name": profile.department.name if profile.department else "Unassigned"
                }
            },
            status=status.HTTP_200_OK
        )

    def delete(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({"error": "Officer not found."}, status=status.HTTP_404_NOT_FOUND)

        user.is_active = False
        user.save()

        return Response(
            {"message": f"Officer '{user.username}' deactivated successfully."},
            status=status.HTTP_200_OK
        )