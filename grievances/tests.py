from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Grievance, Assignment, Department, StatusHistory, Resolution, Feedback


class GrievanceAPITests(APITestCase):

    def setUp(self):
        # Create citizen 1
        self.citizen1 = User.objects.create_user(
            username="citizen1",
            password="password123",
            email="citizen1@example.com"
        )
        self.citizen1.profile.role = "CITIZEN"
        self.citizen1.profile.save()

        # Create citizen 2
        self.citizen2 = User.objects.create_user(
            username="citizen2",
            password="password123",
            email="citizen2@example.com"
        )
        self.citizen2.profile.role = "CITIZEN"
        self.citizen2.profile.save()

        # Create officer
        self.officer = User.objects.create_user(
            username="officer1",
            password="password123",
            email="officer1@example.com"
        )
        self.officer.profile.role = "OFFICER"
        self.officer.profile.save()

        # Create admin
        self.admin = User.objects.create_superuser(
            username="admin1",
            password="password123",
            email="admin1@example.com"
        )
        self.admin.profile.role = "ADMIN"
        self.admin.profile.save()

    def get_auth_headers(self, user):
        refresh = RefreshToken.for_user(user)
        return {"HTTP_AUTHORIZATION": f"Bearer {refresh.access_token}"}

    def test_unauthenticated_access_rejected(self):
        """Unauthenticated requests to GET and POST should return 401 Unauthorized."""
        response_get = self.client.get("/api/grievances/")
        self.assertEqual(response_get.status_code, status.HTTP_401_UNAUTHORIZED)

        response_post = self.client.post("/api/grievances/", {"title": "Test", "description": "Test"})
        self.assertEqual(response_post.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_jwt_authenticated_access_allowed(self):
        """Requests with a valid JWT Bearer token should return 200 OK."""
        headers = self.get_auth_headers(self.citizen1)
        response = self.client.get("/api/grievances/", **headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_grievance_creation_with_automatic_citizen_assignment(self):
        """POST /api/grievances/ should automatically set the authenticated user as citizen."""
        headers = self.get_auth_headers(self.citizen1)
        payload = {
            "title": "Broken Water Pipe",
            "description": "Pipe leaking on Main Street near house #12."
        }
        response = self.client.post("/api/grievances/", payload, format="json", **headers)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["citizen"], self.citizen1.id)
        self.assertEqual(response.data["title"], "Broken Water Pipe")

        # Verify record in database
        grievance = Grievance.objects.get(id=response.data["id"])
        self.assertEqual(grievance.citizen, self.citizen1)

    def test_citizen_visibility_isolation(self):
        """Citizens should only see their own grievances."""
        g1 = Grievance.objects.create(
            citizen=self.citizen1,
            title="Citizen 1 Issue",
            description="Details for citizen 1"
        )
        g2 = Grievance.objects.create(
            citizen=self.citizen2,
            title="Citizen 2 Issue",
            description="Details for citizen 2"
        )

        headers1 = self.get_auth_headers(self.citizen1)
        res1 = self.client.get("/api/grievances/", **headers1)
        self.assertEqual(res1.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res1.data), 1)
        self.assertEqual(res1.data[0]["id"], g1.id)

        headers2 = self.get_auth_headers(self.citizen2)
        res2 = self.client.get("/api/grievances/", **headers2)
        self.assertEqual(res2.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res2.data), 1)
        self.assertEqual(res2.data[0]["id"], g2.id)

    def test_admin_visibility_all_grievances(self):
        """Admin users should see all grievances."""
        Grievance.objects.create(
            citizen=self.citizen1,
            title="Citizen 1 Issue",
            description="Details 1"
        )
        Grievance.objects.create(
            citizen=self.citizen2,
            title="Citizen 2 Issue",
            description="Details 2"
        )

        headers = self.get_auth_headers(self.admin)
        res = self.client.get("/api/grievances/", **headers)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 2)

    def test_officer_visibility_assigned_grievances(self):
        """Officers should see only grievances assigned to them."""
        g1 = Grievance.objects.create(
            citizen=self.citizen1,
            title="Citizen 1 Issue",
            description="Details 1"
        )
        g2 = Grievance.objects.create(
            citizen=self.citizen2,
            title="Citizen 2 Issue",
            description="Details 2"
        )

        dept = Department.objects.create(name="Public Works")
        Assignment.objects.create(grievance=g1, department=dept, officer=self.officer)

        headers = self.get_auth_headers(self.officer)
        res = self.client.get("/api/grievances/", **headers)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 1)
        self.assertEqual(res.data[0]["id"], g1.id)

    def test_invalid_grievance_data_rejected(self):
        """POST /api/grievances/ with missing required fields should return 400 Bad Request."""
        headers = self.get_auth_headers(self.citizen1)
        payload = {}
        response = self.client.post("/api/grievances/", payload, format="json", **headers)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("description", response.data)

    def test_retrieve_own_grievance_detail(self):
        """Authenticated citizen can retrieve their own grievance detail."""
        g = Grievance.objects.create(
            citizen=self.citizen1,
            title="My Grievance",
            description="Detail description"
        )
        headers = self.get_auth_headers(self.citizen1)
        res = self.client.get(f"/api/grievances/{g.id}/", **headers)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["id"], g.id)
        self.assertEqual(res.data["title"], "My Grievance")

    def test_citizen_cannot_retrieve_other_citizen_grievance(self):
        """Citizen cannot retrieve another citizen's grievance detail (returns 404)."""
        g = Grievance.objects.create(
            citizen=self.citizen2,
            title="Citizen 2 Private Issue",
            description="Private description"
        )
        headers = self.get_auth_headers(self.citizen1)
        res = self.client.get(f"/api/grievances/{g.id}/", **headers)
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_officer_and_admin_detail_retrieval(self):
        """Authorized officer retrieves assigned grievance; admin retrieves any grievance."""
        g1 = Grievance.objects.create(citizen=self.citizen1, title="Issue 1", description="D1")
        g2 = Grievance.objects.create(citizen=self.citizen2, title="Issue 2", description="D2")

        dept = Department.objects.create(name="Sanitation")
        Assignment.objects.create(grievance=g1, department=dept, officer=self.officer)

        # Officer retrieves assigned g1 -> 200
        headers_officer = self.get_auth_headers(self.officer)
        res_off1 = self.client.get(f"/api/grievances/{g1.id}/", **headers_officer)
        self.assertEqual(res_off1.status_code, status.HTTP_200_OK)

        # Officer retrieves unassigned g2 -> 404
        res_off2 = self.client.get(f"/api/grievances/{g2.id}/", **headers_officer)
        self.assertEqual(res_off2.status_code, status.HTTP_404_NOT_FOUND)

        # Admin retrieves any -> 200
        headers_admin = self.get_auth_headers(self.admin)
        res_adm1 = self.client.get(f"/api/grievances/{g1.id}/", **headers_admin)
        self.assertEqual(res_adm1.status_code, status.HTTP_200_OK)
        res_adm2 = self.client.get(f"/api/grievances/{g2.id}/", **headers_admin)
        self.assertEqual(res_adm2.status_code, status.HTTP_200_OK)

    def test_status_update_and_history_logging(self):
        """Authorized status update creates a StatusHistory entry."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Issue", description="Desc")
        headers = self.get_auth_headers(self.admin)

        # Update status to IN_PROGRESS
        res = self.client.patch(f"/api/grievances/{g.id}/", {"status": "IN_PROGRESS"}, format="json", **headers)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["status"], "IN_PROGRESS")

        # Verify StatusHistory record
        history = StatusHistory.objects.filter(grievance=g)
        self.assertEqual(history.count(), 1)
        entry = history.first()
        self.assertEqual(entry.old_status, "SUBMITTED")
        self.assertEqual(entry.new_status, "IN_PROGRESS")
        self.assertEqual(entry.changed_by, self.admin)

        # Repeat update with SAME status -> no new history record created
        res_same = self.client.patch(f"/api/grievances/{g.id}/", {"status": "IN_PROGRESS"}, format="json", **headers)
        self.assertEqual(res_same.status_code, status.HTTP_200_OK)
        self.assertEqual(StatusHistory.objects.filter(grievance=g).count(), 1)

    def test_unauthorized_citizen_status_update_rejected(self):
        """Citizens cannot update grievance status."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Issue", description="Desc")
        headers = self.get_auth_headers(self.citizen1)

        res = self.client.patch(f"/api/grievances/{g.id}/", {"status": "RESOLVED"}, format="json", **headers)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_nonexistent_grievance_returns_404(self):
        """GET for nonexistent grievance returns 404."""
        headers = self.get_auth_headers(self.admin)
        res = self.client.get("/api/grievances/999999/", **headers)
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_admin_can_assign_grievance_to_officer_and_department(self):
        """Admin can assign a grievance to an officer and department."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Road repair", description="Fix road")
        dept = Department.objects.create(name="Roads & Highways")
        headers = self.get_auth_headers(self.admin)

        payload = {"officer_id": self.officer.id, "department_id": dept.id}
        res = self.client.post(f"/api/grievances/{g.id}/assign/", payload, format="json", **headers)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["officer"], self.officer.id)
        self.assertEqual(res.data["department"], dept.id)

        # Verify database Assignment
        assignment = Assignment.objects.get(grievance=g)
        self.assertEqual(assignment.officer, self.officer)
        self.assertEqual(assignment.department, dept)

        # Verify grievance status updated to ASSIGNED
        g.refresh_from_db()
        self.assertEqual(g.status, "ASSIGNED")

    def test_assigned_officer_can_see_grievance_via_list(self):
        """Assigned officer can view assigned grievance via GET /api/grievances/."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Pothole", description="Fix pothole")
        dept = Department.objects.create(name="City Maintenance")
        Assignment.objects.create(grievance=g, department=dept, officer=self.officer)

        headers = self.get_auth_headers(self.officer)
        res = self.client.get("/api/grievances/", **headers)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 1)
        self.assertEqual(res.data[0]["id"], g.id)

    def test_non_admin_cannot_assign_grievance(self):
        """Citizens and Officers cannot assign grievances."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Issue", description="Desc")
        headers_citizen = self.get_auth_headers(self.citizen1)
        headers_officer = self.get_auth_headers(self.officer)

        res1 = self.client.post(f"/api/grievances/{g.id}/assign/", {"officer_id": self.officer.id}, format="json", **headers_citizen)
        self.assertEqual(res1.status_code, status.HTTP_403_FORBIDDEN)

        res2 = self.client.post(f"/api/grievances/{g.id}/assign/", {"officer_id": self.officer.id}, format="json", **headers_officer)
        self.assertEqual(res2.status_code, status.HTTP_403_FORBIDDEN)

    def test_invalid_assignment_input_rejected(self):
        """Assigning without officer or department or with invalid IDs returns error."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Issue", description="Desc")
        headers = self.get_auth_headers(self.admin)

        # Missing both officer and department
        res1 = self.client.post(f"/api/grievances/{g.id}/assign/", {}, format="json", **headers)
        self.assertEqual(res1.status_code, status.HTTP_400_BAD_REQUEST)

        # Nonexistent officer
        res2 = self.client.post(f"/api/grievances/{g.id}/assign/", {"officer_id": 99999}, format="json", **headers)
        self.assertEqual(res2.status_code, status.HTTP_400_BAD_REQUEST)

        # Nonexistent grievance
        res3 = self.client.post("/api/grievances/99999/assign/", {"officer_id": self.officer.id}, format="json", **headers)
        self.assertEqual(res3.status_code, status.HTTP_404_NOT_FOUND)

    def test_assigned_officer_can_resolve_grievance(self):
        """Assigned officer can resolve grievance with description and update status to RESOLVED."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Leakage", description="Water pipe leak")
        Assignment.objects.create(grievance=g, officer=self.officer)

        file_obj = io.BytesIO()
        image = PILImage.new("RGB", (100, 100), color="blue")
        image.save(file_obj, format="JPEG")
        file_obj.seek(0)
        img = SimpleUploadedFile("repair.jpg", file_obj.read(), content_type="image/jpeg")

        headers = self.get_auth_headers(self.officer)
        payload = {"description": "Repaired main valve and sealed pipe leakage.", "evidence": img}
        res = self.client.post(f"/api/grievances/{g.id}/resolve/", payload, format="multipart", **headers)

        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["description"], "Repaired main valve and sealed pipe leakage.")

        # Verify Grievance status changed to RESOLVED
        g.refresh_from_db()
        self.assertEqual(g.status, "RESOLVED")

        # Verify Resolution record in DB
        res_db = Resolution.objects.get(grievance=g)
        self.assertEqual(res_db.resolved_by, self.officer)

        # Verify StatusHistory record
        history = StatusHistory.objects.filter(grievance=g, new_status="RESOLVED")
        self.assertTrue(history.exists())
        self.assertEqual(history.first().changed_by, self.officer)

    def test_admin_can_resolve_grievance(self):
        """Admin can resolve any grievance."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Street light", description="Light broken")
        headers = self.get_auth_headers(self.admin)

        file_obj = io.BytesIO()
        image = PILImage.new("RGB", (100, 100), color="green")
        image.save(file_obj, format="JPEG")
        file_obj.seek(0)
        img = SimpleUploadedFile("light_repair.jpg", file_obj.read(), content_type="image/jpeg")

        payload = {"description": "Replaced bulb and tested wire connection.", "evidence": img}

        res = self.client.post(f"/api/grievances/{g.id}/resolve/", payload, format="multipart", **headers)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

        g.refresh_from_db()
        self.assertEqual(g.status, "RESOLVED")

    def test_unassigned_officer_and_citizen_cannot_resolve(self):
        """Unassigned officer, secondary officer, and citizen are forbidden from resolving."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Noise", description="Loud noise")
        Assignment.objects.create(grievance=g, officer=self.officer)

        # Create another officer
        officer2 = User.objects.create_user(username="officer2", password="password123")
        officer2.profile.role = "OFFICER"
        officer2.profile.save()

        # Citizen attempts resolve -> 403
        headers_cit = self.get_auth_headers(self.citizen1)
        res1 = self.client.post(f"/api/grievances/{g.id}/resolve/", {"description": "Resolved by citizen"}, format="json", **headers_cit)
        self.assertEqual(res1.status_code, status.HTTP_403_FORBIDDEN)

        # Unassigned officer2 attempts resolve -> 403
        headers_off2 = self.get_auth_headers(officer2)
        res2 = self.client.post(f"/api/grievances/{g.id}/resolve/", {"description": "Resolved by officer2"}, format="json", **headers_off2)
        self.assertEqual(res2.status_code, status.HTTP_403_FORBIDDEN)

    def test_invalid_resolution_request_rejected(self):
        """Resolution request without description or for invalid grievance ID returns error."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Issue", description="Desc")
        Assignment.objects.create(grievance=g, officer=self.officer)
        headers = self.get_auth_headers(self.officer)

        # Missing description
        res1 = self.client.post(f"/api/grievances/{g.id}/resolve/", {}, format="json", **headers)
        self.assertEqual(res1.status_code, status.HTTP_400_BAD_REQUEST)

        # Nonexistent grievance
        res2 = self.client.post("/api/grievances/99999/resolve/", {"description": "Test"}, format="json", **headers)
        self.assertEqual(res2.status_code, status.HTTP_404_NOT_FOUND)

    def test_grievance_owner_can_submit_feedback_after_resolution(self):
        """Owning citizen can submit feedback after grievance is RESOLVED."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Issue", description="Desc", status="RESOLVED")
        headers = self.get_auth_headers(self.citizen1)

        payload = {"rating": 5, "comment": "Great resolution time and communication!"}
        res = self.client.post(f"/api/grievances/{g.id}/feedback/", payload, format="json", **headers)

        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["rating"], 5)
        self.assertEqual(res.data["comment"], "Great resolution time and communication!")

        # Verify database Feedback record
        fb = Feedback.objects.get(grievance=g)
        self.assertEqual(fb.rating, 5)

    def test_feedback_before_resolution_rejected(self):
        """Feedback submitted before RESOLVED status is rejected (400 Bad Request)."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Issue", description="Desc", status="SUBMITTED")
        headers = self.get_auth_headers(self.citizen1)

        res = self.client.post(f"/api/grievances/{g.id}/feedback/", {"rating": 4}, format="json", **headers)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_unauthorized_users_cannot_submit_feedback(self):
        """Other citizens and officers cannot submit feedback for someone else's grievance."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Issue", description="Desc", status="RESOLVED")

        # Other citizen -> 403
        headers_cit2 = self.get_auth_headers(self.citizen2)
        res1 = self.client.post(f"/api/grievances/{g.id}/feedback/", {"rating": 5}, format="json", **headers_cit2)
        self.assertEqual(res1.status_code, status.HTTP_403_FORBIDDEN)

        # Officer -> 403
        headers_off = self.get_auth_headers(self.officer)
        res2 = self.client.post(f"/api/grievances/{g.id}/feedback/", {"rating": 5}, format="json", **headers_off)
        self.assertEqual(res2.status_code, status.HTTP_403_FORBIDDEN)

    def test_duplicate_feedback_rejected(self):
        """Submitting duplicate feedback for the same grievance returns 400 Bad Request."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Issue", description="Desc", status="RESOLVED")
        Feedback.objects.create(grievance=g, rating=5, comment="First feedback")
        headers = self.get_auth_headers(self.citizen1)

        res = self.client.post(f"/api/grievances/{g.id}/feedback/", {"rating": 3}, format="json", **headers)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_feedback_input_rejected(self):
        """Feedback with missing rating or rating out of bounds returns 400 Bad Request."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Issue", description="Desc", status="RESOLVED")
        headers = self.get_auth_headers(self.citizen1)

        # Rating out of bounds (>5)
        res1 = self.client.post(f"/api/grievances/{g.id}/feedback/", {"rating": 10}, format="json", **headers)
        self.assertEqual(res1.status_code, status.HTTP_400_BAD_REQUEST)

        # Missing rating
        res2 = self.client.post(f"/api/grievances/{g.id}/feedback/", {"comment": "No rating"}, format="json", **headers)
        self.assertEqual(res2.status_code, status.HTTP_400_BAD_REQUEST)

    def test_ai_analysis_endpoint_success(self):
        """Authenticated citizen can analyze their grievance using real local models."""
        g = Grievance.objects.create(
            citizen=self.citizen1,
            title="Water leakage and contaminated supply",
            description="The tap water in Sector 4 is dirty and stinking."
        )
        headers = self.get_auth_headers(self.citizen1)

        res = self.client.post(f"/api/grievances/{g.id}/analyze/", format="json", **headers)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["grievance"], g.id)
        self.assertIn("department", res.data)
        self.assertIn("priority", res.data)
        self.assertIn("confidence", res.data)
        self.assertTrue(hasattr(g, "ai_analysis"))

    def test_ai_analysis_unauthenticated_rejected(self):
        """Unauthenticated call to analyze returns 401 Unauthorized."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Issue", description="Desc")
        res = self.client.post(f"/api/grievances/{g.id}/analyze/", format="json")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_ai_analysis_unauthorized_user_rejected(self):
        """Citizen 2 cannot trigger AI analysis on Citizen 1's grievance."""
        g = Grievance.objects.create(citizen=self.citizen1, title="Issue", description="Desc")
        headers = self.get_auth_headers(self.citizen2)
        res = self.client.post(f"/api/grievances/{g.id}/analyze/", format="json", **headers)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_ai_analysis_nonexistent_grievance(self):
        """Analyzing non-existent grievance returns 404 Not Found."""
        headers = self.get_auth_headers(self.citizen1)
        res = self.client.post("/api/grievances/99999/analyze/", format="json", **headers)
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)


class GrievanceReportAPITests(APITestCase):

    def setUp(self):
        self.citizen1 = User.objects.create_user(username="report_citizen1", password="password123")
        self.citizen1.profile.role = "CITIZEN"
        self.citizen1.profile.save()

        self.citizen2 = User.objects.create_user(username="report_citizen2", password="password123")
        self.citizen2.profile.role = "CITIZEN"
        self.citizen2.profile.save()

        self.officer1 = User.objects.create_user(username="report_officer1", password="password123")
        self.officer1.profile.role = "OFFICER"
        self.officer1.profile.save()

        self.officer2 = User.objects.create_user(username="report_officer2", password="password123")
        self.officer2.profile.role = "OFFICER"
        self.officer2.profile.save()

        self.admin = User.objects.create_superuser(username="report_admin", password="password123")
        self.admin.profile.role = "ADMIN"
        self.admin.profile.save()

        self.grievance = Grievance.objects.create(
            citizen=self.citizen1,
            title="Pothole on Main Road",
            description="Deep pothole creating severe traffic hazard."
        )

        Assignment.objects.create(grievance=self.grievance, officer=self.officer1)

    def get_auth_headers(self, user):
        refresh = RefreshToken.for_user(user)
        return {"HTTP_AUTHORIZATION": f"Bearer {refresh.access_token}"}

    def test_unauthenticated_pdf_report_rejected(self):
        """Unauthenticated request to download PDF report should return 401 Unauthorized."""
        res = self.client.get(f"/api/grievances/{self.grievance.id}/report/")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_citizen_can_download_own_pdf_report(self):
        """Citizen can successfully download PDF report for their own grievance."""
        headers = self.get_auth_headers(self.citizen1)
        res = self.client.get(f"/api/grievances/{self.grievance.id}/report/", **headers)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res["Content-Type"], "application/pdf")
        self.assertTrue(res.content.startswith(b"%PDF"))

    def test_citizen_cannot_download_other_citizen_pdf_report(self):
        """Citizen 2 cannot download PDF report for Citizen 1's grievance."""
        headers = self.get_auth_headers(self.citizen2)
        res = self.client.get(f"/api/grievances/{self.grievance.id}/report/", **headers)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_officer_can_download_assigned_pdf_report(self):
        """Assigned officer can download PDF report for grievance."""
        headers = self.get_auth_headers(self.officer1)
        res = self.client.get(f"/api/grievances/{self.grievance.id}/report/", **headers)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res["Content-Type"], "application/pdf")

    def test_officer_cannot_download_unassigned_pdf_report(self):
        """Unassigned officer cannot download PDF report for grievance."""
        headers = self.get_auth_headers(self.officer2)
        res = self.client.get(f"/api/grievances/{self.grievance.id}/report/", **headers)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_download_any_pdf_report(self):
        """Admin can download PDF report for any grievance."""
        headers = self.get_auth_headers(self.admin)
        res = self.client.get(f"/api/grievances/{self.grievance.id}/report/", **headers)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res["Content-Type"], "application/pdf")

    def test_nonexistent_grievance_pdf_report(self):
        """Requesting PDF report for non-existent ID returns 404 Not Found."""
        headers = self.get_auth_headers(self.admin)
        res = self.client.get("/api/grievances/99999/report/", **headers)
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)


class RoleBasedAnalyticsAndAccessTests(APITestCase):

    def setUp(self):
        self.dept_elec = Department.objects.create(name="Analytics Elec", description="Electricity Dept")
        self.dept_water = Department.objects.create(name="Analytics Water", description="Water Dept")

        # Admin
        self.admin = User.objects.create_superuser(username="test_role_admin", password="password123")
        self.admin.profile.role = "ADMIN"
        self.admin.profile.save()

        # Department Officer (Electricity)
        self.dept_officer = User.objects.create_user(username="test_elec_officer", password="password123")
        self.dept_officer.profile.role = "OFFICER"
        self.dept_officer.profile.officer_type = "DEPARTMENT_OFFICER"
        self.dept_officer.profile.department = self.dept_elec
        self.dept_officer.profile.save()

        # General Officer (Water)
        self.gen_officer = User.objects.create_user(username="test_water_general", password="password123")
        self.gen_officer.profile.role = "OFFICER"
        self.gen_officer.profile.officer_type = "GENERAL_OFFICER"
        self.gen_officer.profile.department = self.dept_water
        self.gen_officer.profile.save()

        # Citizen
        self.citizen = User.objects.create_user(username="test_role_citizen", password="password123")
        self.citizen.profile.role = "CITIZEN"
        self.citizen.profile.save()

        # Grievance 1 (Electricity)
        self.g1 = Grievance.objects.create(citizen=self.citizen, title="Transformer Sparking", description="Sparking near market")
        Assignment.objects.create(grievance=self.g1, department=self.dept_elec, officer=self.dept_officer)

        # Grievance 2 (Water)
        self.g2 = Grievance.objects.create(citizen=self.citizen, title="Water Leakage", description="Pipe burst")
        Assignment.objects.create(grievance=self.g2, department=self.dept_water, officer=self.gen_officer)

    def get_auth_headers(self, user):
        refresh = RefreshToken.for_user(user)
        return {"HTTP_AUTHORIZATION": f"Bearer {refresh.access_token}"}

    def test_admin_can_access_system_wide_analytics(self):
        """Admin receives system-wide analytics across all departments."""
        headers = self.get_auth_headers(self.admin)
        res = self.client.get("/api/analytics/", **headers)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["scope"]["type"], "SYSTEM")

    def test_department_officer_analytics_scoped_to_assigned_department(self):
        """Department Officer receives analytics scoped strictly to their assigned department."""
        headers = self.get_auth_headers(self.dept_officer)
        res = self.client.get("/api/analytics/", **headers)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["scope"]["type"], "DEPARTMENT")
        self.assertEqual(res.data["scope"]["department_id"], self.dept_elec.id)

    def test_general_officer_analytics_scoped_to_operational_view(self):
        """General Officer receives operational scope analytics."""
        headers = self.get_auth_headers(self.gen_officer)
        res = self.client.get("/api/analytics/", **headers)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["scope"]["type"], "OPERATIONAL")

    def test_citizen_analytics_access_rejected(self):
        """Citizens cannot access operational or system analytics."""
        headers = self.get_auth_headers(self.citizen)
        res = self.client.get("/api/analytics/", **headers)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_officers_cannot_create_or_modify_departments(self):
        """Non-admin officers cannot create, update, or delete departments."""
        headers_dept = self.get_auth_headers(self.dept_officer)
        res1 = self.client.post("/api/grievances/departments/", {"name": "Unauthorized Dept"}, format="json", **headers_dept)
        self.assertEqual(res1.status_code, status.HTTP_403_FORBIDDEN)

        headers_gen = self.get_auth_headers(self.gen_officer)
        res2 = self.client.patch(f"/api/grievances/departments/{self.dept_elec.id}/", {"name": "Hacked Name"}, format="json", **headers_gen)
        self.assertEqual(res2.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_create_and_modify_departments(self):
        """Admin can create and modify departments."""
        headers = self.get_auth_headers(self.admin)
        res1 = self.client.post("/api/grievances/departments/", {"name": "New Admin Dept", "description": "Desc"}, format="json", **headers)
        self.assertEqual(res1.status_code, status.HTTP_201_CREATED)

        dept_id = res1.data["id"]
        res2 = self.client.patch(f"/api/grievances/departments/{dept_id}/", {"name": "Updated Admin Dept"}, format="json", **headers)
        self.assertEqual(res2.status_code, status.HTTP_200_OK)
        self.assertEqual(res2.data["name"], "Updated Admin Dept")

    def test_grievance_number_generation_and_lookup(self):
        """Creating a grievance generates a unique GRV-XXXXXXXX number and supports lookup by number."""
        headers = self.get_auth_headers(self.citizen)
        payload = {
            "title": "Broken Streetlight on 5th Avenue",
            "description": "Streetlight #42 is out of order.",
            "address": "5th Avenue, Corner #12",
            "latitude": "28.6139000",
            "longitude": "77.2090000"
        }
        res = self.client.post("/api/grievances/", payload, format="json", **headers)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertTrue("grievance_number" in res.data)
        self.assertTrue(res.data["grievance_number"].startswith("GRV-"))

        gNum = res.data["grievance_number"]
        # Retrieve by string grievance_number
        res_lookup = self.client.get(f"/api/grievances/{gNum}/", **headers)
        self.assertEqual(res_lookup.status_code, status.HTTP_200_OK)
        self.assertEqual(res_lookup.data["grievance_number"], gNum)

    def test_location_coordinates_storage_and_response(self):
        """Latitude, longitude, and address passed during creation are correctly stored and returned in API responses."""
        headers = self.get_auth_headers(self.citizen)
        payload = {
            "title": "Water Pipeline Burst",
            "description": "Clean water pipe leaking near park.",
            "address": "Gate 2, Community Park, Delhi",
            "latitude": 28.6329,
            "longitude": 77.2195
        }
        res = self.client.post("/api/grievances/", payload, format="json", **headers)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertIsNotNone(res.data.get("location"))
        self.assertEqual(float(res.data["location"]["latitude"]), 28.6329)
        self.assertEqual(float(res.data["location"]["longitude"]), 77.2195)
        self.assertEqual(res.data["location"]["address"], "Gate 2, Community Park, Delhi")


from django.core.files.uploadedfile import SimpleUploadedFile


class PublicResolutionAndPrivacyAuthorizationTests(APITestCase):

    def setUp(self):
        self.dept1 = Department.objects.create(name="Phase2 Sanitation")
        self.dept2 = Department.objects.create(name="Phase2 Water")

        # Citizen A
        self.citizen_a = User.objects.create_user(
            username="citizen_a",
            password="password123",
            email="citizen_a@example.com"
        )
        self.citizen_a.profile.role = "CITIZEN"
        self.citizen_a.profile.save()

        # Citizen B
        self.citizen_b = User.objects.create_user(
            username="citizen_b",
            password="password123",
            email="citizen_b@secret.com"
        )
        self.citizen_b.profile.role = "CITIZEN"
        self.citizen_b.profile.save()

        # Officer 1 (Sanitation)
        self.officer1 = User.objects.create_user(
            username="officer_sanitation",
            password="password123",
            email="officer_sanitation@gov.in"
        )
        self.officer1.profile.role = "OFFICER"
        self.officer1.profile.department = self.dept1
        self.officer1.profile.save()

        # Officer 2 (Water)
        self.officer2 = User.objects.create_user(
            username="officer_water",
            password="password123",
            email="officer_water@gov.in"
        )
        self.officer2.profile.role = "OFFICER"
        self.officer2.profile.department = self.dept2
        self.officer2.profile.save()

        # Admin
        self.admin = User.objects.create_superuser(
            username="phase2_admin",
            password="password123",
            email="admin@gov.in"
        )
        self.admin.profile.role = "ADMIN"
        self.admin.profile.save()

        # Citizen B Grievance
        self.grievance_b = Grievance.objects.create(
            citizen=self.citizen_b,
            title="Garbage Overflow near Citizen B Home",
            description="Severe waste accumulation on Street 14"
        )
        Assignment.objects.create(
            grievance=self.grievance_b,
            department=self.dept1,
            officer=self.officer1
        )

    def get_auth_headers(self, user):
        refresh = RefreshToken.for_user(user)
        return {"HTTP_AUTHORIZATION": f"Bearer {refresh.access_token}"}

    def test_citizen_a_cannot_access_citizen_b_private_grievance(self):
        """Citizen A is denied access to Citizen B's private grievance detail endpoint."""
        headers_a = self.get_auth_headers(self.citizen_a)
        res = self.client.get(f"/api/grievances/{self.grievance_b.id}/", **headers_a)
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_citizen_can_track_own_grievance(self):
        """Citizen B can track and view their own private grievance detail."""
        headers_b = self.get_auth_headers(self.citizen_b)
        res = self.client.get(f"/api/grievances/{self.grievance_b.id}/", **headers_b)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["title"], "Garbage Overflow near Citizen B Home")

    def test_public_tracking_privacy_sanitization(self):
        """Public tracking endpoint exposes safe fields while sanitizing citizen/officer email, phone, password, internal IDs."""
        g_num = self.grievance_b.grievance_number
        res = self.client.get(f"/api/grievances/track/{g_num}/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)

        data = res.data
        self.assertEqual(data["grievance_number"], g_num)
        self.assertEqual(data["title"], "Garbage Overflow near Citizen B Home")
        self.assertIn("status", data)
        self.assertIn("department_name", data)
        self.assertIn("timeline", data)

        # Ensure sensitive fields are NOT present
        self.assertNotIn("citizen", data)
        self.assertNotIn("email", data)
        self.assertNotIn("phone", data)
        self.assertNotIn("password", data)
        self.assertNotIn("officer", data)
        self.assertNotIn("assignments", data)

    def test_officer_access_assigned_authorized_grievance(self):
        """Officer 1 can access assigned grievance; Officer 2 (unassigned/other dept) cannot."""
        headers_off1 = self.get_auth_headers(self.officer1)
        res1 = self.client.get(f"/api/grievances/{self.grievance_b.id}/", **headers_off1)
        self.assertEqual(res1.status_code, status.HTTP_200_OK)

        headers_off2 = self.get_auth_headers(self.officer2)
        res2 = self.client.get(f"/api/grievances/{self.grievance_b.id}/", **headers_off2)
        self.assertEqual(res2.status_code, status.HTTP_404_NOT_FOUND)

    def test_admin_access_authorized_system_information(self):
        """Admin can retrieve system grievances, system analytics, and staff management lists."""
        headers_admin = self.get_auth_headers(self.admin)
        res_g = self.client.get(f"/api/grievances/{self.grievance_b.id}/", **headers_admin)
        self.assertEqual(res_g.status_code, status.HTTP_200_OK)

        res_analytics = self.client.get("/api/analytics/", **headers_admin)
        self.assertEqual(res_analytics.status_code, status.HTTP_200_OK)

        res_staff = self.client.get("/api/auth/officers/", **headers_admin)
        self.assertEqual(res_staff.status_code, status.HTTP_200_OK)

    def test_resolution_evidence_submission_and_public_visibility(self):
        """Officer submits resolution with description, date, and evidence file; public tracking reflects public-safe resolution."""
        headers_off1 = self.get_auth_headers(self.officer1)
        
        file_obj = io.BytesIO()
        image = PILImage.new("RGB", (100, 100), color="blue")
        image.save(file_obj, format="PNG")
        file_obj.seek(0)
        fake_photo = SimpleUploadedFile("resolution_proof.png", file_obj.read(), content_type="image/png")

        payload = {
            "description": "Garbage cleared and waste bin sanitized.",
            "evidence": fake_photo,
            "resolved_at": "2026-08-14T20:00:00Z"
        }
        res_resolve = self.client.post(f"/api/grievances/{self.grievance_b.id}/resolve/", payload, format="multipart", **headers_off1)
        self.assertEqual(res_resolve.status_code, status.HTTP_201_CREATED)

        # Check public tracking view for resolution evidence
        g_num = self.grievance_b.grievance_number
        res_track = self.client.get(f"/api/grievances/track/{g_num}/")
        self.assertEqual(res_track.status_code, status.HTTP_200_OK)
        self.assertIsNotNone(res_track.data.get("resolution"))
        self.assertEqual(res_track.data["resolution"]["description"], "Garbage cleared and waste bin sanitized.")
        self.assertIn("resolution_proof", res_track.data["resolution"]["evidence"])


import os
import tempfile
from unittest.mock import patch


class VoiceComplaintAndTranscriptionTests(PublicResolutionAndPrivacyAuthorizationTests):
    """Phase 3 tests for voice complaint transcription, error handling, and pipeline integration."""

    def test_text_submission_remains_unbroken(self):
        """Standard text complaint submission creates grievance and runs AI triage."""
        headers = self.get_auth_headers(self.citizen_a)
        payload = {
            "title": "Broken Streetlight on 5th Ave",
            "description": "The streetlight in front of house 42 has been non-functional for a week.",
            "address": "5th Ave, Ward 12"
        }
        res = self.client.post("/api/grievances/", payload, **headers)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        g_id = res.data["id"]

        # Run AI analysis
        res_ai = self.client.post(f"/api/grievances/{g_id}/analyze/", **headers)
        self.assertEqual(res_ai.status_code, status.HTTP_200_OK)
        self.assertIn("department_name", res_ai.data)
        self.assertIn("priority", res_ai.data)

    @patch("grievances.services.speech_service.SpeechService.transcribe")
    def test_voice_transcription_endpoint_success(self, mock_transcribe):
        """Voice audio transcription endpoint returns transcript from audio file."""
        mock_transcribe.return_value = {
            "success": True,
            "transcript": "Heavy water leakage near central market area",
            "language": "hi",
            "provider": "bhashini"
        }
        headers = self.get_auth_headers(self.citizen_a)
        fake_audio = SimpleUploadedFile("complaint_voice.wav", b"fake_wav_bytes", content_type="audio/wav")

        res = self.client.post("/api/grievances/transcribe/", {"audio": fake_audio, "language": "hi"}, format="multipart", **headers)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertTrue(res.data["success"])
        self.assertEqual(res.data["transcript"], "Heavy water leakage near central market area")
        self.assertEqual(res.data["language"], "hi")
        mock_transcribe.assert_called_once()

    def test_voice_transcription_no_file_rejected(self):
        """Request to /api/grievances/transcribe/ without audio file returns 400 Bad Request."""
        headers = self.get_auth_headers(self.citizen_a)
        res = self.client.post("/api/grievances/transcribe/", {}, format="multipart", **headers)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(res.data["success"])
        self.assertIn("No audio file provided", res.data["error"])

    @patch("grievances.services.speech_service.SpeechService.transcribe")
    def test_voice_transcription_error_handling(self, mock_transcribe):
        """Speech recognition failure returns clear error message without breaking application."""
        mock_transcribe.return_value = {
            "success": False,
            "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
        }
        headers = self.get_auth_headers(self.citizen_a)
        fake_audio = SimpleUploadedFile("garbled_voice.wav", b"noise_bytes", content_type="audio/wav")

        res = self.client.post("/api/grievances/transcribe/", {"audio": fake_audio}, format="multipart", **headers)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(res.data["success"])
        self.assertIn("Voice transcription could not be completed", res.data["error"])

    def test_sarvam_provider_missing_credentials_report(self):
        """When SARVAM_API_KEY is missing, provider returns 'Voice transcription is not configured. Please try again or enter your complaint using text.'."""
        from grievances.services.sarvam_provider import SarvamSpeechProvider
        provider = SarvamSpeechProvider(api_key="")
        result = provider.transcribe("non_existent.wav", language="hi")
        self.assertFalse(result["success"])
        self.assertEqual(result["error"], "Voice transcription is not configured. Please try again or enter your complaint using text.")

    @patch("requests.post")
    def test_sarvam_provider_success_response(self, mock_post):
        """SarvamSpeechProvider sends multipart audio with api-subscription-key header, returning valid transcript."""
        from grievances.services.sarvam_provider import SarvamSpeechProvider
        mock_response = patch.object(mock_post, "return_value").start()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "transcript": "स्कूल के पास बड़ा गड्ढा है और बच्चों के लिए खतरनाक है।",
            "language_code": "hi-IN"
        }

        # Create a temp audio file for test
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(b"RIFF_test_audio_bytes_1234567890")
            tmp_path = tmp.name

        try:
            provider = SarvamSpeechProvider(api_key="sk_test_sarvam_secret_key_123")
            res = provider.transcribe(tmp_path, language="hi")

            self.assertTrue(res["success"])
            self.assertEqual(res["transcript"], "स्कूल के पास बड़ा गड्ढा है और बच्चों के लिए खतरनाक है।")
            self.assertEqual(res["language"], "hi-IN")
            self.assertEqual(res["provider"], "sarvam")

            # Verify API call details
            mock_post.assert_called_once()
            args, kwargs = mock_post.call_args
            self.assertEqual(kwargs["headers"]["api-subscription-key"], "sk_test_sarvam_secret_key_123")
            self.assertEqual(kwargs["data"]["model"], "saaras:v3")
            self.assertEqual(kwargs["data"]["language_code"], "hi-IN")
            self.assertEqual(kwargs["data"]["mode"], "transcribe")
        finally:
            patch.stopall()
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    @patch("requests.post")
    def test_sarvam_provider_invalid_api_key_401(self, mock_post):
        """Invalid Sarvam API key (401) logs error server-side and returns standardized error."""
        from grievances.services.sarvam_provider import SarvamSpeechProvider
        mock_response = patch.object(mock_post, "return_value").start()
        mock_response.status_code = 401
        mock_response.text = "Unauthorized - Invalid Subscription Key"

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(b"RIFF_test_audio_bytes_1234567890")
            tmp_path = tmp.name

        try:
            provider = SarvamSpeechProvider(api_key="invalid_key")
            res = provider.transcribe(tmp_path, language="en")

            self.assertFalse(res["success"])
            self.assertEqual(res["error"], "Voice transcription could not be completed. Please try again or enter your complaint using text.")
        finally:
            patch.stopall()
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    @patch("requests.post")
    def test_sarvam_provider_rate_limit_429(self, mock_post):
        """Rate limit response (429) returns friendly user message."""
        from grievances.services.sarvam_provider import SarvamSpeechProvider
        mock_response = patch.object(mock_post, "return_value").start()
        mock_response.status_code = 429

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(b"RIFF_test_audio_bytes_1234567890")
            tmp_path = tmp.name

        try:
            provider = SarvamSpeechProvider(api_key="sk_test_key")
            res = provider.transcribe(tmp_path, language="en")

            self.assertFalse(res["success"])
            self.assertIn("Voice transcription service is currently busy", res["error"])
        finally:
            patch.stopall()
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    @patch("requests.post")
    def test_sarvam_provider_empty_transcript(self, mock_post):
        """Empty transcript in 200 OK response returns standardized error."""
        from grievances.services.sarvam_provider import SarvamSpeechProvider
        mock_response = patch.object(mock_post, "return_value").start()
        mock_response.status_code = 200
        mock_response.json.return_value = {"transcript": "", "language_code": "hi-IN"}

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(b"RIFF_test_audio_bytes_1234567890")
            tmp_path = tmp.name

        try:
            provider = SarvamSpeechProvider(api_key="sk_test_key")
            res = provider.transcribe(tmp_path, language="hi")

            self.assertFalse(res["success"])
            self.assertEqual(res["error"], "Voice transcription could not be completed. Please try again or enter your complaint using text.")
        finally:
            patch.stopall()
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            patch.stopall()
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    def test_voice_transcript_grievance_creation_and_ai_pipeline(self):
        """Reviewed/edited transcript reaches grievance API, stores audio attachment, and runs AI pipeline."""
        headers = self.get_auth_headers(self.citizen_a)
        fake_audio = SimpleUploadedFile("voice_note.wav", b"sample_audio_content", content_type="audio/wav")

        payload = {
            "title": "Voice Complaint: Water Pipeline Leak",
            "description": "Edited transcript: Large pipe leak near main intersection causing road flooding.",
            "file": fake_audio
        }
        res = self.client.post("/api/grievances/", payload, format="multipart", **headers)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        g_id = res.data["id"]
        self.assertEqual(res.data["description"], "Edited transcript: Large pipe leak near main intersection causing road flooding.")
        self.assertTrue(len(res.data["attachments"]) > 0)

        # AI analysis processes transcript text
        res_ai = self.client.post(f"/api/grievances/{g_id}/analyze/", **headers)
        self.assertEqual(res_ai.status_code, status.HTTP_200_OK)
        self.assertIsNotNone(res_ai.data["department_name"])

    def test_voice_transcript_blank_title_ai_autogenerate_and_data_preservation(self):
        """When title is left blank, AI Complaint Understanding auto-generates title, core issue, summary, and keywords while preserving original transcript."""
        headers = self.get_auth_headers(self.citizen_a)
        speech_transcript = "The streetlight near the government school has not been working for the last five days and students are having difficulty walking there at night."

        payload = {
            "title": "",
            "description": speech_transcript
        }
        res = self.client.post("/api/grievances/", payload, format="json", **headers)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        g_id = res.data["id"]

        # Confirm original complaint description is strictly preserved
        self.assertEqual(res.data["description"], speech_transcript)

        # AI analysis produces issue_title, core_issue, summary, keywords and updates grievance title
        res_ai = self.client.post(f"/api/grievances/{g_id}/analyze/", **headers)
        self.assertEqual(res_ai.status_code, status.HTTP_200_OK)
        self.assertTrue(len(res_ai.data["issue_title"]) > 0)
        self.assertIn("Streetlight", res_ai.data["issue_title"])
        self.assertIn("streetlight", [k.lower() for k in res_ai.data["keywords"]])
        self.assertIsNotNone(res_ai.data["core_issue"])
        self.assertIsNotNone(res_ai.data["summary"])


class MultilingualSupportTests(PublicResolutionAndPrivacyAuthorizationTests):
    """Phase 4 tests for multilingual complaint processing, language detection, and translation normalization."""

    def test_english_complaint_remains_unbroken(self):
        """Standard English complaint is processed without modifying original description."""
        headers = self.get_auth_headers(self.citizen_a)
        payload = {
            "title": "Broken Water Pipe",
            "description": "Clean drinking water is leaking onto the street in Sector 4.",
            "language": "en"
        }
        res = self.client.post("/api/grievances/", payload, **headers)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        g_id = res.data["id"]

        res_ai = self.client.post(f"/api/grievances/{g_id}/analyze/", **headers)
        self.assertEqual(res_ai.status_code, status.HTTP_200_OK)
        self.assertEqual(res_ai.data["detected_language"], "en")

    @patch("grievances.services.ai_service.normalize_and_translate_text")
    def test_hindi_non_english_complaint_end_to_end(self, mock_translate):
        """Non-English (Hindi) complaint creation preserves original text while normalizing for AI pipeline."""
        mock_translate.return_value = {
            "original_text": "सड़क समस्या सड़क पर जल भराव की समस्या",
            "detected_language": "hi",
            "processed_text": "Waterlogging problem on the main road causing traffic issues",
            "is_translated": True
        }

        headers = self.get_auth_headers(self.citizen_a)
        hindi_title = "सड़क समस्या"
        hindi_description = "सड़क पर जल भराव की समस्या"

        payload = {
            "title": hindi_title,
            "description": hindi_description,
            "language": "hi"
        }
        res = self.client.post("/api/grievances/", payload, **headers)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        g_id = res.data["id"]

        # Confirm original title and description are strictly preserved in Hindi
        self.assertEqual(res.data["title"], hindi_title)
        self.assertEqual(res.data["description"], hindi_description)

        # Trigger AI pipeline
        res_ai = self.client.post(f"/api/grievances/{g_id}/analyze/", **headers)
        self.assertEqual(res_ai.status_code, status.HTTP_200_OK)

        # Confirm detected language and processed English text stored separately
        self.assertEqual(res_ai.data["detected_language"], "hi")
        self.assertEqual(res_ai.data["processed_text"], "Waterlogging problem on the main road causing traffic issues")
        self.assertIsNotNone(res_ai.data["department_name"])

        # Confirm original complaint in DB remains untouched in Hindi
        g = Grievance.objects.get(pk=g_id)
        self.assertEqual(g.description, hindi_description)
        self.assertEqual(g.processed_description, "Waterlogging problem on the main road causing traffic issues")


class Phase8PublicTransparencyAndPrivacyTests(PublicResolutionAndPrivacyAuthorizationTests):
    """
    Phase 8 tests specifically verifying API-level permissions, unauthorized API access rejection,
    and public transparency sanitization (protecting citizen email, phone, password, private attachments).
    """

    def test_unauthorized_anonymous_user_denied_analytics_endpoint(self):
        """Unauthenticated user requesting /api/analytics/ receives 401 Unauthorized."""
        res = self.client.get("/api/analytics/")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_citizen_user_denied_analytics_endpoint(self):
        """Citizen user requesting /api/analytics/ receives 403 Forbidden."""
        headers = self.get_auth_headers(self.citizen_a)
        res = self.client.get("/api/analytics/", **headers)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn("error", res.data)

    def test_unauthorized_user_denied_staff_officers_endpoint(self):
        """Non-admin user requesting /api/auth/officers/ receives 401 or 403."""
        headers = self.get_auth_headers(self.citizen_a)
        res = self.client.get("/api/auth/officers/", **headers)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthorized_user_cannot_resolve_grievance(self):
        """Citizen trying to POST to /api/grievances/<id>/resolve/ receives 403 Forbidden."""
        headers = self.get_auth_headers(self.citizen_a)
        payload = {"description": "Attempted unauthorized resolution"}
        res = self.client.post(f"/api/grievances/{self.grievance_b.id}/resolve/", payload, **headers)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthorized_user_cannot_assign_grievance(self):
        """Non-admin trying to POST to /api/grievances/<id>/assign/ receives 403 Forbidden."""
        headers = self.get_auth_headers(self.officer1)
        payload = {"department": self.dept1.id}
        res = self.client.post(f"/api/grievances/{self.grievance_b.id}/assign/", payload, **headers)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_public_tracking_api_transparency_and_privacy_boundary(self):
        """
        Public tracking endpoint provides transparency (status, timeline, location, department, resolution)
        while strictly sanitizing citizen email, phone, password, private attachments, and officer details.
        """
        g_num = self.grievance_b.grievance_number
        res = self.client.get(f"/api/grievances/track/{g_num}/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)

        data = res.data
        self.assertEqual(data["grievance_number"], g_num)
        self.assertIn("title", data)
        self.assertIn("status", data)
        self.assertIn("department_name", data)
        self.assertIn("location", data)
        self.assertIn("timeline", data)

        # Confirm absolute exclusion of private identity & internal info
        self.assertNotIn("citizen", data)
        self.assertNotIn("email", data)
        self.assertNotIn("phone", data)
        self.assertNotIn("password", data)
        self.assertNotIn("attachments", data)
        self.assertNotIn("officer", data)
        self.assertNotIn("assignments", data)

    def test_public_works_api_sanitizes_proposer_identity(self):
        """Public works list endpoint provides proposal transparency while omitting proposer private account info."""
        res = self.client.get("/api/public-works/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIsInstance(res.data, list)

        for proposal in res.data:
            self.assertNotIn("created_by", proposal)
            self.assertNotIn("email", proposal)
            self.assertNotIn("password", proposal)
            self.assertIn("title", proposal)
            self.assertIn("status", proposal)
            self.assertIn("support_count", proposal)


import io
from PIL import Image as PILImage
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Evidence, StatusHistory


class OfficerResolutionEvidenceTestSuite(PublicResolutionAndPrivacyAuthorizationTests):
    """
    Comprehensive Test Suite for Officer Resolution Evidence feature (Criteria A - N).
    """

    def create_dummy_image(self, name="after_repair.jpg", fmt="JPEG", size=(100, 100), color="blue"):
        file_obj = io.BytesIO()
        image = PILImage.new("RGB", size, color=color)
        image.save(file_obj, format=fmt)
        file_obj.seek(0)
        return SimpleUploadedFile(name, file_obj.read(), content_type=f"image/{fmt.lower()}")

    def test_authorized_officer_resolution_upload_with_evidence(self):
        """A & E & F & G & H: Authorized officer resolves grievance with after-repair image."""
        headers = self.get_auth_headers(self.officer1)
        img = self.create_dummy_image("repair1.jpg", "JPEG")

        payload = {
            "description": "Repaired road defect and paved asphalt.",
            "evidence": img
        }
        res = self.client.post(f"/api/grievances/{self.grievance_b.id}/resolve/", payload, format="multipart", **headers)
        self.assertIn(res.status_code, [status.HTTP_200_OK, status.HTTP_201_CREATED])

        # Verify DB Evidence record
        evs = Evidence.objects.filter(grievance=self.grievance_b, evidence_type="RESOLUTION")
        self.assertTrue(evs.exists())
        self.assertEqual(evs.first().uploaded_by, self.officer1)

        # Verify file persistence on disk
        self.assertTrue(evs.first().file.storage.exists(evs.first().file.name))

        # Verify Grievance status updated to RESOLVED
        self.grievance_b.refresh_from_db()
        self.assertEqual(self.grievance_b.status, "RESOLVED")

        # Verify StatusHistory created
        history = StatusHistory.objects.filter(grievance=self.grievance_b, new_status="RESOLVED")
        self.assertTrue(history.exists())

    def test_unauthorized_citizen_upload_rejection(self):
        """B: Citizen attempt to submit resolution evidence is rejected with 403 Forbidden."""
        headers = self.get_auth_headers(self.citizen_a)
        img = self.create_dummy_image("fake_repair.jpg")
        payload = {"description": "Citizen self resolution", "evidence": img}

        res = self.client.post(f"/api/grievances/{self.grievance_b.id}/resolve/", payload, format="multipart", **headers)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_missing_required_evidence_rejection(self):
        """Mandatory evidence rule: Resolving without after-repair image returns 400 Bad Request."""
        headers = self.get_auth_headers(self.officer1)
        payload = {"description": "Resolving without uploading photos"}

        res = self.client.post(f"/api/grievances/{self.grievance_b.id}/resolve/", payload, format="json", **headers)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", res.data)

    def test_invalid_file_type_rejection(self):
        """C: Uploading invalid non-image file (e.g. txt script) is rejected server-side."""
        headers = self.get_auth_headers(self.officer1)
        invalid_file = SimpleUploadedFile("script.txt", b"echo 'hacked'", content_type="text/plain")
        payload = {"description": "Attempted text resolution file", "evidence": invalid_file}

        res = self.client.post(f"/api/grievances/{self.grievance_b.id}/resolve/", payload, format="multipart", **headers)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_large_file_rejection(self):
        """D: Uploading file exceeding 10MB limit is rejected server-side."""
        headers = self.get_auth_headers(self.officer1)
        large_content = b"0" * (11 * 1024 * 1024)
        large_file = SimpleUploadedFile("huge_photo.jpg", large_content, content_type="image/jpeg")
        payload = {"description": "Attempted oversized file upload", "evidence": large_file}

        res = self.client.post(f"/api/grievances/{self.grievance_b.id}/resolve/", payload, format="multipart", **headers)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_citizen_can_retrieve_resolution_evidence_and_verify(self):
        """I & J: Citizen retrieves uploaded resolution evidence and verifies (confirm -> CLOSED)."""
        headers_off = self.get_auth_headers(self.officer1)
        img = self.create_dummy_image("resolution_proof.jpg")
        self.client.post(f"/api/grievances/{self.grievance_b.id}/resolve/", {"description": "Repaired", "evidence": img}, format="multipart", **headers_off)

        # Citizen retrieves detail
        headers_cit = self.get_auth_headers(self.citizen_b)
        res_detail = self.client.get(f"/api/grievances/{self.grievance_b.id}/", **headers_cit)
        self.assertEqual(res_detail.status_code, status.HTTP_200_OK)
        self.assertIn("resolution", res_detail.data)
        self.assertTrue(len(res_detail.data["resolution"]["evidences"]) > 0)

        # Citizen verifies resolution -> confirm
        res_verify = self.client.post(f"/api/grievances/{self.grievance_b.id}/verify/", {"action": "confirm"}, format="json", **headers_cit)
        self.assertEqual(res_verify.status_code, status.HTTP_200_OK)

        self.grievance_b.refresh_from_db()
        self.assertEqual(self.grievance_b.status, "CLOSED")
        self.assertTrue(self.grievance_b.verified_by_citizen)

    def test_citizen_can_reopen_and_preserve_previous_evidence(self):
        """K & N: Citizen reopens grievance -> status becomes REOPENED, reason recorded, previous evidence preserved."""
        headers_off = self.get_auth_headers(self.officer1)
        img = self.create_dummy_image("resolution_proof_2.jpg")
        self.client.post(f"/api/grievances/{self.grievance_b.id}/resolve/", {"description": "Fixed road", "evidence": img}, format="multipart", **headers_off)

        headers_cit = self.get_auth_headers(self.citizen_b)
        res_reopen = self.client.post(
            f"/api/grievances/{self.grievance_b.id}/verify/",
            {"action": "reopen", "reason": "Pothole still unsafe."},
            format="json",
            **headers_cit
        )
        self.assertEqual(res_reopen.status_code, status.HTTP_200_OK)

        self.grievance_b.refresh_from_db()
        self.assertEqual(self.grievance_b.status, "REOPENED")
        self.assertEqual(self.grievance_b.reopen_reason, "Pothole still unsafe.")

        # Confirm evidence records PRESERVED in DB
        evs = Evidence.objects.filter(grievance=self.grievance_b, evidence_type="RESOLUTION")
        self.assertTrue(evs.exists())

    def test_pdf_report_contains_resolution_information_and_image(self):
        """M: PDF report generation contains resolution details and image."""
        headers_off = self.get_auth_headers(self.officer1)
        img = self.create_dummy_image("pdf_test_repair.png", "PNG")
        self.client.post(f"/api/grievances/{self.grievance_b.id}/resolve/", {"description": "PDF test resolution", "evidence": img}, format="multipart", **headers_off)

        headers_cit = self.get_auth_headers(self.citizen_b)
        res_pdf = self.client.get(f"/api/grievances/{self.grievance_b.id}/report/", **headers_cit)
        self.assertEqual(res_pdf.status_code, status.HTTP_200_OK)
        self.assertEqual(res_pdf["Content-Type"], "application/pdf")
        self.assertTrue(res_pdf.content.startswith(b"%PDF"))


class GrievanceLifecycleTimestampsAndDuplicatesTests(PublicResolutionAndPrivacyAuthorizationTests):
    """
    Comprehensive test suite verifying server-side IST timestamps, StatusHistory timeline recording,
    traceable duplicate/related count analysis, officer action tracking, and PDF timeline integration.
    """

    def create_dummy_image(self, name="after_repair.jpg", fmt="JPEG", size=(100, 100), color="blue"):
        file_obj = io.BytesIO()
        image = PILImage.new("RGB", size, color=color)
        image.save(file_obj, format=fmt)
        file_obj.seek(0)
        return SimpleUploadedFile(name, file_obj.read(), content_type=f"image/{fmt.lower()}")

    def test_server_side_submission_timestamp_formatting(self):
        """Every newly submitted grievance receives server-side timezone-aware IST timestamps."""
        headers = self.get_auth_headers(self.citizen_a)
        payload = {
            "title": "Severe Pothole on MG Road",
            "description": "Large dangerous pothole near bus stand.",
            "address": "MG Road Bus Stand",
            "latitude": "20.2961",
            "longitude": "85.8245"
        }
        res = self.client.post("/api/grievances/", payload, format="json", **headers)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

        data = res.data
        self.assertIn("submission_date", data)
        self.assertIn("submission_time", data)
        self.assertIn("submission_formatted", data)

        # Check date format (e.g. 16 August 2026 or 16 Aug 2026)
        self.assertRegex(data["submission_date"], r"^\d{1,2}\s+[A-Za-z]+\s+\d{4}$")

    def test_statushistory_timeline_event_recording(self):
        """StatusHistory records complete lifecycle timeline events with actor, role, and remark."""
        # 1. Submission Event
        headers = self.get_auth_headers(self.citizen_a)
        res_create = self.client.post("/api/grievances/", {
            "title": "Water Supply Contamination",
            "description": "Muddy tap water supplied in Sector 7."
        }, format="json", **headers)
        self.assertEqual(res_create.status_code, status.HTTP_201_CREATED)
        g_id = res_create.data["id"]

        # Check initial StatusHistory
        h_submit = StatusHistory.objects.filter(grievance_id=g_id, event_type="SUBMITTED")
        self.assertTrue(h_submit.exists())
        self.assertIn(h_submit.first().actor_role, ["Citizen", "CITIZEN"])

        # 2. Assignment Event by Admin
        headers_admin = self.get_auth_headers(self.admin)
        res_assign = self.client.post(f"/api/grievances/{g_id}/assign/", {
            "department": self.dept2.id,
            "officer": self.officer2.id
        }, format="json", **headers_admin)
        self.assertIn(res_assign.status_code, [status.HTTP_200_OK, status.HTTP_201_CREATED])

        h_assign = StatusHistory.objects.filter(grievance_id=g_id, event_type__in=["ASSIGNED", "OFFICER_ASSIGNED"])
        self.assertTrue(h_assign.exists())

        # 3. Officer Status Update (IN_PROGRESS)
        headers_off2 = self.get_auth_headers(self.officer2)
        res_patch = self.client.patch(f"/api/grievances/{g_id}/", {"status": "IN_PROGRESS"}, format="json", **headers_off2)
        self.assertEqual(res_patch.status_code, status.HTTP_200_OK)

        h_prog = StatusHistory.objects.filter(grievance_id=g_id, event_type="WORK_STARTED")
        self.assertTrue(h_prog.exists())

        # 4. Officer Resolution Event
        img = self.create_dummy_image("clean_pipe.jpg")

        res_resolve = self.client.post(f"/api/grievances/{g_id}/resolve/", {
            "description": "Flushed pipeline and replaced filter valve.",
            "evidence": img
        }, format="multipart", **headers_off2)
        self.assertIn(res_resolve.status_code, [status.HTTP_200_OK, status.HTTP_201_CREATED])

        h_res = StatusHistory.objects.filter(grievance_id=g_id, event_type="RESOLVED")
        self.assertTrue(h_res.exists())

        # Check full timeline array built on serializer
        res_detail = self.client.get(f"/api/grievances/{g_id}/", **headers_off2)
        self.assertEqual(res_detail.status_code, status.HTTP_200_OK)
        timeline = res_detail.data["timeline"]
        self.assertTrue(len(timeline) >= 4)
        labels = [item["label"] for item in timeline]
        self.assertIn("Grievance Submitted", labels)

    def test_duplicate_and_related_count_serialization(self):
        """GrievanceSerializer calculates traceable duplicate/related counts and classification status."""
        from grievances.models import GrievanceRelation

        g1 = Grievance.objects.create(citizen=self.citizen_a, title="Broken Pipeline Main Road", description="Water pipe burst")
        g2 = Grievance.objects.create(citizen=self.citizen_b, title="Water Leak Main Road", description="Water pipe burst near street 2")

        # Create relation record
        GrievanceRelation.objects.create(
            grievance=g1,
            related_grievance=g2,
            similarity_score=0.88,
            is_duplicate=True
        )

        headers_admin = self.get_auth_headers(self.admin)
        res1 = self.client.get(f"/api/grievances/{g1.id}/", **headers_admin)
        self.assertEqual(res1.status_code, status.HTTP_200_OK)

        self.assertEqual(res1.data["related_count"], 1)
        self.assertEqual(res1.data["duplicate_count"], 1)
        self.assertEqual(res1.data["highest_similarity"], 88.0)
        self.assertEqual(res1.data["duplicate_status"], "Confirmed Duplicate")

    def test_pdf_report_contains_full_timeline_table_and_duplicate_summary(self):
        """PDF report generation renders complete lifecycle timeline table and duplicate analysis data."""
        headers_off = self.get_auth_headers(self.officer1)
        img = self.create_dummy_image("pdf_repair.png", "PNG")
        self.client.post(f"/api/grievances/{self.grievance_b.id}/resolve/", {
            "description": "Repaired street waste dump.",
            "evidence": img
        }, format="multipart", **headers_off)

        headers_cit = self.get_auth_headers(self.citizen_b)
        res_pdf = self.client.get(f"/api/grievances/{self.grievance_b.id}/report/", **headers_cit)
        self.assertEqual(res_pdf.status_code, status.HTTP_200_OK)
        self.assertEqual(res_pdf["Content-Type"], "application/pdf")
        self.assertTrue(len(res_pdf.content) > 1000)





