import os
import sys
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from grievances.models import (
    Grievance, Department, UserProfile, Location,
    AIAnalysis, Assignment, StatusHistory, Resolution, Feedback,
    GrievanceAttachment, GrievanceRelation, Notification, Evidence
)
from public_works.models import PublicWorkProposal, ProposalSupport


class Command(BaseCommand):
    help = "Seeds the database with fresh, reproducible SIH demonstration data."

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("=== Starting NIRNAY AI Fresh Demo Data Seeding ==="))

        # 1. Setup Departments
        REQUIRED_DEPTS = [
            ("Roads & Infrastructure", "Road repairs, pothole filling, bridge maintenance, and footpaths."),
            ("Sanitation", "Waste collection, garbage disposal, sewage management, and cleanliness."),
            ("Electricity", "Electrical grid, power outages, streetlight maintenance, and billing issues."),
            ("Water Supply", "Water mains, pipeline leakage, water quality, and supply schedules."),
            ("Public Works", "Civic infrastructure, footpaths, public parks, and community facilities."),
            ("Healthcare", "Public hospitals, primary health centers, medicine supply, and sanitation services."),
            ("Education", "Government schools, infrastructure, scholarship distribution, and education staff."),
            ("Public Safety", "Law & order, emergency response, crime prevention, and community safety."),
            ("Transport", "Public bus services, traffic signaling, transport hubs, and auto/cab compliance."),
            ("Municipal Services", "Property tax, trade licenses, birth/death certificates, and civic amenities."),
            ("Other", "General grievances, miscellaneous public inquiries, and uncategorized issues.")
        ]

        dept_map = {}
        for name, desc in REQUIRED_DEPTS:
            dept, created = Department.objects.get_or_create(
                name=name,
                defaults={"description": desc, "is_active": True}
            )
            if not created and not dept.description:
                dept.description = desc
                dept.save()
            dept_map[name] = dept

        # 2. Setup Demo Users
        DEMO_PASSWORD = "Nirnay@SIH2026"

        # Admin Users
        admin_user, _ = User.objects.get_or_create(
            username="sanjay.kulkarni.nirnay",
            defaults={"email": "sanjay.kulkarni.nirnay@gmail.com", "first_name": "Sanjay", "last_name": "Kulkarni", "is_staff": True, "is_superuser": True}
        )
        admin_user.email = "sanjay.kulkarni.nirnay@gmail.com"
        admin_user.first_name = "Sanjay"
        admin_user.last_name = "Kulkarni"
        admin_user.set_password(DEMO_PASSWORD)
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.save()
        admin_user.profile.role = "ADMIN"
        admin_user.profile.save()

        # Legacy fallback superuser
        admin_legacy, _ = User.objects.get_or_create(
            username="admin",
            defaults={"email": "sanjay.kulkarni.nirnay@gmail.com", "first_name": "Sanjay", "last_name": "Kulkarni", "is_staff": True, "is_superuser": True}
        )
        admin_legacy.set_password(DEMO_PASSWORD)
        admin_legacy.save()
        admin_legacy.profile.role = "ADMIN"
        admin_legacy.profile.save()

        # Realistic Fictional Citizens
        citizens_data = [
            ("aarav.sharma.nirnay", "aarav.sharma.nirnay@gmail.com", "Aarav", "Sharma"),
            ("priya.nair.nirnay", "priya.nair.nirnay@gmail.com", "Priya", "Nair"),
            ("rahul.verma.nirnay", "rahul.verma.nirnay@gmail.com", "Rahul", "Verma"),
            ("ananya.iyer.nirnay", "ananya.iyer.nirnay@gmail.com", "Ananya", "Iyer"),
            ("demo.citizen", "aarav.sharma.nirnay@gmail.com", "Aarav", "Sharma"),
        ]
        citizens = []
        for username, email, fname, lname in citizens_data:
            u, _ = User.objects.get_or_create(
                username=username,
                defaults={"email": email, "first_name": fname, "last_name": lname}
            )
            u.set_password(DEMO_PASSWORD)
            u.email = email
            u.first_name = fname
            u.last_name = lname
            u.save()
            u.profile.role = "CITIZEN"
            u.profile.officer_type = None
            u.profile.department = None
            u.profile.save()
            citizens.append(u)

        primary_citizen = citizens[0]

        # Realistic Fictional Department Officers (1 per Department)
        officers_data = [
            ("rajiv.mehta.nirnay", "rajiv.mehta.nirnay@gmail.com", "Rajiv", "Mehta", "Roads & Infrastructure", "DEPARTMENT_OFFICER"),
            ("neha.kapoor.nirnay", "neha.kapoor.nirnay@gmail.com", "Neha", "Kapoor", "Sanitation", "DEPARTMENT_OFFICER"),
            ("arjun.rao.nirnay", "arjun.rao.nirnay@gmail.com", "Arjun", "Rao", "Electricity", "DEPARTMENT_OFFICER"),
            ("kavya.menon.nirnay", "kavya.menon.nirnay@gmail.com", "Kavya", "Menon", "Water Supply", "DEPARTMENT_OFFICER"),
            ("vikram.singh.nirnay", "vikram.singh.nirnay@gmail.com", "Vikram", "Singh", "Public Works", "DEPARTMENT_OFFICER"),
            ("sunita.nayak.nirnay", "sunita.nayak.nirnay@gmail.com", "Dr. Sunita", "Nayak", "Healthcare", "DEPARTMENT_OFFICER"),
            ("rajeshwari.joshi.nirnay", "rajeshwari.joshi.nirnay@gmail.com", "Rajeshwari", "Joshi", "Education", "DEPARTMENT_OFFICER"),
            ("deepak.verma.nirnay", "deepak.verma.nirnay@gmail.com", "Inspector Deepak", "Verma", "Public Safety", "DEPARTMENT_OFFICER"),
            ("amit.bhatia.nirnay", "amit.bhatia.nirnay@gmail.com", "Amit", "Bhatia", "Transport", "DEPARTMENT_OFFICER"),
            ("alok.deshmukh.nirnay", "alok.deshmukh.nirnay@gmail.com", "Alok", "Deshmukh", "Municipal Services", "DEPARTMENT_OFFICER"),
            ("smita.mukherjee.nirnay", "smita.mukherjee.nirnay@gmail.com", "Smita", "Mukherjee", "Other", "DEPARTMENT_OFFICER"),
            # Legacy alias logins for convenience
            ("roads.officer", "rajiv.mehta.nirnay@gmail.com", "Rajiv", "Mehta", "Roads & Infrastructure", "DEPARTMENT_OFFICER"),
            ("electricity.officer", "arjun.rao.nirnay@gmail.com", "Arjun", "Rao", "Electricity", "DEPARTMENT_OFFICER"),
            ("water.officer", "kavya.menon.nirnay@gmail.com", "Kavya", "Menon", "Water Supply", "DEPARTMENT_OFFICER"),
        ]
        officer_map = {}
        for username, email, fname, lname, dept_name, off_type in officers_data:
            u, _ = User.objects.get_or_create(
                username=username,
                defaults={"email": email, "first_name": fname, "last_name": lname}
            )
            u.set_password(DEMO_PASSWORD)
            u.email = email
            u.first_name = fname
            u.last_name = lname
            u.save()
            dept = dept_map[dept_name]
            u.profile.role = "OFFICER"
            u.profile.officer_type = off_type
            u.profile.department = dept
            u.profile.save()
            officer_map[dept_name] = u

        self.stdout.write(self.style.SUCCESS(f"[OK] Created {len(citizens)} Realistic Citizens, {len(officers_data)} Officers (covering all departments), and Admin Sanjay Kulkarni."))

        # 3. Clear existing demo grievances & public works cleanly
        Resolution.objects.all().delete()
        Feedback.objects.all().delete()
        StatusHistory.objects.all().delete()
        Assignment.objects.all().delete()
        Location.objects.all().delete()
        GrievanceAttachment.objects.all().delete()
        AIAnalysis.objects.all().delete()
        Notification.objects.all().delete()
        GrievanceRelation.objects.all().delete()
        Grievance.objects.all().delete()
        PublicWorkProposal.objects.all().delete()

        # 4. Seed Realistic Grievances
        SAMPLE_GRIEVANCES = [
            {
                "title": "Hazardous Pothole Near Government High School Entrance",
                "ai_title": "Hazardous Pothole Near School Entrance",
                "ai_sentence": "A 4ft wide hazardous pothole near Government High School requires urgent asphalt patching.",
                "desc": "Since last Monday, a very large pothole has formed directly outside the main gate of Government High School on M.G. Road in Ward 12. Multiple school children and two-wheeler commuters have tripped and fallen. During evening rain, the pothole fills with water making it completely invisible to traffic. Kindly resurface the road immediately.",
                "dept": "Roads & Infrastructure",
                "priority": "HIGH",
                "status": "CLOSED", # Will demonstrate Reopen & Closed loop!
                "lat": 20.2961,
                "lng": 85.8245,
                "address": "Government High School Gate, M.G. Road, Ward 12, Bhubaneswar",
                "citizen": citizens[0],
                "verified": True,
                "reopen_scenario": True
            },
            {
                "title": "Non-Functional Streetlights on Hospital Corridor Road",
                "ai_title": "Non-Functional Streetlights on Hospital Road",
                "ai_sentence": "Eight consecutive streetlights are non-functional on Hospital Road, creating unsafe dark conditions.",
                "desc": "A continuous stretch of 8 streetlights has been out of service for over 5 days along the emergency hospital corridor. Ambulance drivers and evening visitors face severe visibility issues. Please repair the damaged transformer relay and replace blown LED bulbs.",
                "dept": "Electricity",
                "priority": "HIGH",
                "status": "RESOLVED",
                "lat": 20.2885,
                "lng": 85.8312,
                "address": "Hospital Access Corridor, Sector 5, Bhubaneswar",
                "citizen": citizens[1],
                "verified": False,
                "reopen_scenario": False
            },
            {
                "title": "Clean Drinking Water Pipeline Leak Waste Water Supply",
                "ai_title": "Drinking Water Pipeline Leak in Ward 8",
                "ai_sentence": "Underground clean water main leakage wasting drinking water in Ward 8 residential colony.",
                "desc": "Underground clean drinking water main pipe has burst near House #42 in North Zone Colony. Thousands of liters of treated water are flowing onto the road while surrounding households are receiving zero water pressure during morning supply hours.",
                "dept": "Water Supply",
                "priority": "CRITICAL",
                "status": "IN_PROGRESS",
                "lat": 20.3012,
                "lng": 85.8190,
                "address": "North Zone Housing Colony, Lane 3, Ward 8, Bhubaneswar",
                "citizen": citizens[2],
                "verified": False,
                "reopen_scenario": False
            },
            {
                "title": "Uncollected Solid Waste Accumulation at Central Market Square",
                "ai_title": "Uncollected Garbage at Central Market",
                "ai_sentence": "Commercial waste accumulation at Central Market Square creating unhygienic conditions.",
                "desc": "Municipal garbage bins at the central vegetable market square have not been emptied for 4 consecutive days. Decomposing organic waste is spilling onto the public walkway, generating foul odors and attracting stray animals.",
                "dept": "Sanitation",
                "priority": "MEDIUM",
                "status": "ASSIGNED",
                "lat": 20.2740,
                "lng": 85.8450,
                "address": "Central Vegetable Market Square, Zone 3, Bhubaneswar",
                "citizen": citizens[0],
                "verified": False,
                "reopen_scenario": False
            },
            {
                "title": "Open Drain Concrete Slab Broken Posing Pedestrian Danger",
                "ai_title": "Broken Drain Slab near Bus Stop",
                "ai_sentence": "Broken concrete drain cover slab posing falling hazard near city bus terminal.",
                "desc": "A heavy concrete storm drain slab has cracked open near the main bus terminal footpath. Pedestrians waiting for buses at night are at high risk of falling into the 4-foot deep open sewage trench.",
                "dept": "Roads & Infrastructure",
                "priority": "CRITICAL",
                "status": "UNDER_REVIEW",
                "lat": 20.2910,
                "lng": 85.8280,
                "address": "City Bus Terminal Walkway, Main Road, Bhubaneswar",
                "citizen": citizens[1],
                "verified": False,
                "reopen_scenario": False
            },
            {
                "title": "Low Water Supply Pressure and Silt Contamination",
                "ai_title": "Water Contamination & Low Pressure",
                "ai_sentence": "Tap water supply in Ward 14 contains sediment and lacks adequate pressure.",
                "desc": "Tap water received during the 6:00 AM supply window in Ward 14 contained brown silt particles and smelled murky. Water pressure was insufficient to fill overhead tanks. Urgent inspection of filtration unit required.",
                "dept": "Water Supply",
                "priority": "HIGH",
                "status": "SUBMITTED",
                "lat": 20.2990,
                "lng": 85.8350,
                "address": "Block C, Apartment Complex, Ward 14, Bhubaneswar",
                "citizen": citizens[2],
                "verified": False,
                "reopen_scenario": False
            },
            {
                "title": "Overhanging Tree Branches Threatening Power Cables",
                "ai_title": "Overhanging Tree Branches on Power Cables",
                "ai_sentence": "Overgrown tree limbs resting on high-voltage power lines near Primary Health Center.",
                "desc": "Heavy banyan tree branches are resting directly against high-tension power cables opposite the Primary Health Center. During wind gusts, visible electric sparks occur, threatening power cutouts to the clinic.",
                "dept": "Electricity",
                "priority": "HIGH",
                "status": "IN_PROGRESS",
                "lat": 20.2850,
                "lng": 85.8210,
                "address": "Health Center Road, Ward 6, Bhubaneswar",
                "citizen": citizens[0],
                "verified": False,
                "reopen_scenario": False
            },
            {
                "title": "Broken Traffic Signal at Busy Airport Junction",
                "ai_title": "Broken Traffic Signal at Airport Junction",
                "ai_sentence": "Signal failure at Airport 4-way crossroad causing chaotic traffic jams.",
                "desc": "The traffic control signal light at Airport Road 4-way intersection has stopped cycling. Traffic from all four directions is crossing simultaneously without regulation, causing near-miss collisions during peak rush hours.",
                "dept": "Public Safety",
                "priority": "CRITICAL",
                "status": "ASSIGNED",
                "lat": 20.2790,
                "lng": 85.8150,
                "address": "Airport Junction 4-Way Crossing, Bhubaneswar",
                "citizen": citizens[1],
                "verified": False,
                "reopen_scenario": False
            }
        ]

        seeded_grievances = []
        for item in SAMPLE_GRIEVANCES:
            g = Grievance.objects.create(
                citizen=item["citizen"],
                title=item["title"],
                description=item["desc"],
                priority=item["priority"],
                status=item["status"],
                verified_by_citizen=item["verified"]
            )

            Location.objects.create(
                grievance=g,
                address=item["address"],
                latitude=item["lat"],
                longitude=item["lng"]
            )

            dept = dept_map[item["dept"]]
            officer = officer_map.get(item["dept"]) or admin_user

            AIAnalysis.objects.create(
                grievance=g,
                issue_title=item["ai_title"],
                core_issue=item["ai_sentence"],
                summary=item["ai_sentence"],
                keywords="civic issue, municipal priority, public safety",
                department=dept,
                priority=item["priority"],
                confidence=0.94
            )

            Assignment.objects.create(
                grievance=g,
                department=dept,
                officer=officer
            )

            StatusHistory.objects.create(
                grievance=g,
                old_status="",
                new_status="SUBMITTED",
                actor_role="CITIZEN",
                changed_by=item["citizen"],
                remark="Grievance submitted by citizen."
            )

            if item["status"] != "SUBMITTED":
                StatusHistory.objects.create(
                    grievance=g,
                    old_status="SUBMITTED",
                    new_status=item["status"],
                    actor_role="OFFICER",
                    changed_by=officer,
                    remark=f"Status updated to {item['status']} by municipal department officer."
                )

            # Reopen & Verification Scenario Execution
            if item.get("reopen_scenario"):
                # Initial Resolution
                res1 = Resolution.objects.create(
                    grievance=g,
                    description="Initial road patch work performed using temporary cold aggregate filler. Work marked complete by ground repair crew.",
                    resolved_by=officer
                )

                # Status History: RESOLVED -> REOPENED -> IN_PROGRESS -> RESOLVED -> CLOSED
                StatusHistory.objects.create(
                    grievance=g,
                    old_status="IN_PROGRESS",
                    new_status="RESOLVED",
                    actor_role="OFFICER",
                    changed_by=officer,
                    remark="Initial resolution completed."
                )

                StatusHistory.objects.create(
                    grievance=g,
                    old_status="RESOLVED",
                    new_status="REOPENED",
                    actor_role="CITIZEN",
                    changed_by=item["citizen"],
                    remark="Citizen Verification Failed: Work was left incomplete, cold aggregate filler washed away after heavy rain."
                )

                # Secondary Final Resolution
                res1.description = "Full bitumen road excavation and high-density hot-mix asphalt resurfacing completed across 25 square meters. Secondary repair verified by Senior Executive Engineer."
                res1.save()

                StatusHistory.objects.create(
                    grievance=g,
                    old_status="REOPENED",
                    new_status="CLOSED",
                    actor_role="CITIZEN",
                    changed_by=item["citizen"],
                    remark="Resolution confirmed and verified by citizen."
                )

                # Feedback creation
                Feedback.objects.create(
                    grievance=g,
                    rating=5,
                    comment="Secondary repair work was excellent! High-grade asphalt used and road is completely smooth now."
                )

                # Resolution Evidence
                Evidence.objects.create(
                    grievance=g,
                    evidence_type="RESOLUTION",
                    file="resolutions/demo_resolution_evidence.png",
                    description="Secondary hot-mix asphalt resurfacing proof photo."
                )

            elif item["status"] in ["RESOLVED", "CLOSED"]:
                Resolution.objects.create(
                    grievance=g,
                    description="Field inspection completed and full maintenance action performed. Resolution approved by department authority.",
                    resolved_by=officer
                )
                Feedback.objects.create(
                    grievance=g,
                    rating=4,
                    comment="Issue was resolved promptly within 48 hours."
                )
                Evidence.objects.create(
                    grievance=g,
                    evidence_type="RESOLUTION",
                    file="resolutions/demo_resolution_evidence.png",
                    description="Official department resolution maintenance proof photo."
                )

            # Create In-App Notifications
            Notification.objects.create(
                user=item["citizen"],
                title=f"Grievance #{g.id} Update",
                message=f"Your grievance '{g.title}' is currently marked as {g.status}.",
                link=f"/track.html?id=GRV-{g.id}"
            )

            if officer:
                Notification.objects.create(
                    user=officer,
                    title=f"Case Assigned: GRV-{g.id}",
                    message=f"Grievance '{g.title}' assigned to {dept.name} department.",
                    link=f"/officers/complaint-view.html?id={g.id}"
                )

            seeded_grievances.append(g)

        self.stdout.write(self.style.SUCCESS(f"[OK] Seeded {len(seeded_grievances)} Realistic Grievances with Status Timeline & Reopen Loop."))

        # 5. Seed Public Works & Participatory Budgeting Proposals
        PROPOSALS = [
            {
                "title": "Smart LED Streetlight Infrastructure Upgrade — Ward 12",
                "description": "Comprehensive replacement of non-functional sodium lamps with solar-assisted smart LED streetlights across 4.2 km of school zones and main thoroughfares.",
                "location": "Ward 12, M.G. Road & School Corridor",
                "lat": 20.2961,
                "lng": 85.8245,
                "est_cost": 450000.00,
                "alloc_budget": 450000.00,
                "dept": dept_map["Electricity"],
                "status": "IN_PROGRESS"
            },
            {
                "title": "Stormwater Drainage Reconstruction & Flood Mitigation",
                "description": "Widening and desilting of primary civic drainage channels to prevent urban waterlogging during monsoons.",
                "location": "Sector 5 & Airport Road Junction",
                "lat": 20.2885,
                "lng": 85.8312,
                "est_cost": 1200000.00,
                "alloc_budget": 1000000.00,
                "dept": dept_map["Roads & Infrastructure"],
                "status": "APPROVED"
            },
            {
                "title": "Clean Drinking Water Pipeline Extension — North Zone",
                "description": "Laying 2.8 km of high-density polyethylene (HDPE) water mains to supply 1,200 households with clean tap water.",
                "location": "North Zone Housing Colony, Ward 8",
                "lat": 20.3012,
                "lng": 85.8190,
                "est_cost": 850000.00,
                "alloc_budget": 850000.00,
                "dept": dept_map["Water Supply"],
                "status": "FUNDED"
            },
            {
                "title": "Automated Municipal Waste Processing & Recycling Composter",
                "description": "Establishment of a decentralized organic waste composter and plastic segregation unit for 15 municipal wards.",
                "location": "Civic Sanitation Complex, Zone 3",
                "lat": 20.2740,
                "lng": 85.8450,
                "est_cost": 2100000.00,
                "alloc_budget": 1500000.00,
                "dept": dept_map["Sanitation"],
                "status": "UNDER_REVIEW"
            },
            {
                "title": "Pedestrian Safety Foot Overbridge & Speed Table Corridor",
                "description": "Construction of a foot overbridge with escalators and speed table crossings near Government High School.",
                "location": "Hospital Road & School Junction",
                "lat": 20.2910,
                "lng": 85.8280,
                "est_cost": 1800000.00,
                "alloc_budget": 0.00,
                "dept": dept_map["Roads & Infrastructure"],
                "status": "PROPOSED"
            }
        ]

        for p_data in PROPOSALS:
            prop = PublicWorkProposal.objects.create(
                title=p_data["title"],
                description=f"[DEMO / SIMULATED DATA] {p_data['description']}",
                location_address=p_data["location"],
                latitude=p_data["lat"],
                longitude=p_data["lng"],
                estimated_cost=p_data["est_cost"],
                allocated_budget=p_data["alloc_budget"],
                department=p_data["dept"],
                created_by=admin_user,
                status=p_data["status"]
            )
            # Add supports from citizens
            for c in citizens:
                ProposalSupport.objects.create(proposal=prop, citizen=c)

        self.stdout.write(self.style.SUCCESS(f"[OK] Seeded {len(PROPOSALS)} Public Works & Participatory Budgeting Proposals."))
        self.stdout.write(self.style.SUCCESS("=== NIRNAY AI Fresh Demo Data Seeding Completed Successfully! ==="))
