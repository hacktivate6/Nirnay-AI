from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from grievances.models import Department, Grievance
from public_works.models import PublicWorkProposal, ProposalSupport


class PublicWorksModuleTests(APITestCase):

    def setUp(self):
        # Create Sanitation Department
        self.dept = Department.objects.create(name="Sanitation & Public Works")

        # Citizen 1
        self.citizen1 = User.objects.create_user(
            username="pw_citizen1",
            password="password123",
            email="pw1@example.com"
        )
        self.citizen1.profile.role = "CITIZEN"
        self.citizen1.profile.save()

        # Citizen 2
        self.citizen2 = User.objects.create_user(
            username="pw_citizen2",
            password="password123",
            email="pw2@example.com"
        )
        self.citizen2.profile.role = "CITIZEN"
        self.citizen2.profile.save()

        # Admin
        self.admin = User.objects.create_superuser(
            username="pw_admin",
            password="password123",
            email="pw_admin@example.com"
        )
        self.admin.profile.role = "ADMIN"
        self.admin.profile.save()

        # Create a sample grievance for reference
        self.grievance = Grievance.objects.create(
            citizen=self.citizen1,
            title="Road Pothole Hazard",
            description="Massive potholes on main street"
        )

    def get_auth_headers(self, user):
        refresh = RefreshToken.for_user(user)
        return {"HTTP_AUTHORIZATION": f"Bearer {refresh.access_token}"}

    def test_citizen_can_propose_public_work(self):
        """Citizens can submit proposals for small public works."""
        headers = self.get_auth_headers(self.citizen1)
        payload = {
            "title": "Repair Damaged Road near Ward 12",
            "description": "Rebuild asphalt road and clear rainwater drainage channels.",
            "location_address": "Ward 12 Main St",
            "estimated_cost": 250000.00
        }
        res = self.client.post("/api/public-works/", payload, **headers)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["title"], "Repair Damaged Road near Ward 12")
        self.assertEqual(res.data["status"], "PROPOSED")

    def test_community_support_voting_and_prevent_double_voting(self):
        """Citizens can support proposals, with database constraint preventing double voting."""
        headers1 = self.get_auth_headers(self.citizen1)
        headers2 = self.get_auth_headers(self.citizen2)

        proposal = PublicWorkProposal.objects.create(
            title="Install Streetlights in Park",
            description="Install solar powered streetlights",
            created_by=self.citizen1
        )

        # Citizen 1 votes
        res1 = self.client.post(f"/api/public-works/{proposal.id}/support/", **headers1)
        self.assertEqual(res1.status_code, status.HTTP_201_CREATED)
        self.assertTrue(res1.data["supported"])
        self.assertEqual(res1.data["support_count"], 1)

        # Citizen 2 votes
        res2 = self.client.post(f"/api/public-works/{proposal.id}/support/", **headers2)
        self.assertEqual(res2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res2.data["support_count"], 2)

        # Citizen 1 votes again -> Toggles/Removes vote, preventing duplicate counting
        res1_toggle = self.client.post(f"/api/public-works/{proposal.id}/support/", **headers1)
        self.assertEqual(res1_toggle.status_code, status.HTTP_200_OK)
        self.assertFalse(res1_toggle.data["supported"])
        self.assertEqual(res1_toggle.data["support_count"], 1)

    def test_admin_can_review_approve_assign_department_and_budget(self):
        """Admin can review, approve proposal, assign department, and allocate budget."""
        headers_admin = self.get_auth_headers(self.admin)
        proposal = PublicWorkProposal.objects.create(
            title="Drainage Canal Dredging",
            description="Dredge blocked canal before monsoon season",
            created_by=self.citizen1
        )

        payload = {
            "status": "APPROVED",
            "department_id": self.dept.id,
            "allocated_budget": 180000.00
        }
        res = self.client.patch(f"/api/public-works/{proposal.id}/admin-manage/", payload, **headers_admin)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["status"], "APPROVED")
        self.assertEqual(res.data["department_name"], "Sanitation & Public Works")
        self.assertEqual(float(res.data["allocated_budget"]), 180000.00)

    def test_public_transparency_sanitizes_proposer_private_info(self):
        """Public list endpoint exposes transparency fields while withholding private proposer details."""
        proposal = PublicWorkProposal.objects.create(
            title="Community Garbage Shed",
            description="Construct covered waste disposal shed",
            created_by=self.citizen1
        )

        res = self.client.get("/api/public-works/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertTrue(len(res.data) > 0)
        item = res.data[0]
        self.assertIn("title", item)
        self.assertIn("status", item)
        self.assertIn("support_count", item)
        # Ensure private proposer info (email, password, user_id) is NOT exposed
        self.assertNotIn("created_by", item)
        self.assertNotIn("email", item)
        self.assertNotIn("password", item)

    def test_proposal_can_reference_grievance_patterns(self):
        """Public work proposals can reference aggregated civic grievances."""
        proposal = PublicWorkProposal.objects.create(
            title="Major Drain Repair Project",
            description="Upgrade drainage network based on recurring waterlogging complaints",
            created_by=self.citizen1
        )
        proposal.referenced_grievances.add(self.grievance)

        headers_admin = self.get_auth_headers(self.admin)
        res = self.client.get(f"/api/public-works/{proposal.id}/", **headers_admin)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["referenced_grievance_count"], 1)

    def test_officer_can_review_and_manage_proposals(self):
        """Authorized Department Officers can review proposals, set cost estimates, allocate budget, and update status."""
        officer = User.objects.create_user(username="pw_officer", password="password123", email="officer@example.com")
        officer.profile.role = "OFFICER"
        officer.profile.department = self.dept
        officer.profile.save()

        proposal = PublicWorkProposal.objects.create(
            title="Solar Streetlight Installation",
            description="Install 10 solar streetlights in public square",
            created_by=self.citizen1
        )

        headers_officer = self.get_auth_headers(officer)
        payload = {
            "status": "FUNDED",
            "department_id": self.dept.id,
            "estimated_cost": 120000.00,
            "allocated_budget": 120000.00
        }
        res = self.client.patch(f"/api/public-works/{proposal.id}/admin-manage/", payload, **headers_officer)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["status"], "FUNDED")
        self.assertEqual(res.data["department_name"], "Sanitation & Public Works")

