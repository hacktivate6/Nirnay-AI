# NIRNAY AI — Demonstration Credentials & SIH Testing Guide

This document lists all realistic demonstration accounts, department officer assignments, and test login procedures configured for Smart India Hackathon (SIH) live evaluation.

---

## 1. System Password
> **Universal Password for ALL Demo Accounts:** `Nirnay@SIH2026`

---

## 2. Complete Demonstration Accounts Matrix

| Role | Name | Username | Email | Department / Scope | Login URL |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Admin** | **Sanjay Kulkarni** | `sanjay.kulkarni.nirnay` | `sanjay.kulkarni.nirnay@gmail.com` | System Administrator | [`login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/login.html) |
| **Citizen** | **Aarav Sharma** | `aarav.sharma.nirnay` | `aarav.sharma.nirnay@gmail.com` | Primary Citizen | [`login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/login.html) |
| **Citizen** | **Priya Nair** | `priya.nair.nirnay` | `priya.nair.nirnay@gmail.com` | Citizen | [`login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/login.html) |
| **Citizen** | **Rahul Verma** | `rahul.verma.nirnay` | `rahul.verma.nirnay@gmail.com` | Citizen | [`login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/login.html) |
| **Citizen** | **Ananya Iyer** | `ananya.iyer.nirnay` | `ananya.iyer.nirnay@gmail.com` | Citizen | [`login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/login.html) |
| **Officer** | **Rajiv Mehta** | `rajiv.mehta.nirnay` | `rajiv.mehta.nirnay@gmail.com` | Roads & Infrastructure | [`staff-login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/staff-login.html) |
| **Officer** | **Neha Kapoor** | `neha.kapoor.nirnay` | `neha.kapoor.nirnay@gmail.com` | Sanitation | [`staff-login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/staff-login.html) |
| **Officer** | **Arjun Rao** | `arjun.rao.nirnay` | `arjun.rao.nirnay@gmail.com` | Electricity | [`staff-login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/staff-login.html) |
| **Officer** | **Kavya Menon** | `kavya.menon.nirnay` | `kavya.menon.nirnay@gmail.com` | Water Supply | [`staff-login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/staff-login.html) |
| **Officer** | **Vikram Singh** | `vikram.singh.nirnay` | `vikram.singh.nirnay@gmail.com` | Public Works | [`staff-login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/staff-login.html) |
| **Officer** | **Dr. Sunita Nayak** | `sunita.nayak.nirnay` | `sunita.nayak.nirnay@gmail.com` | Healthcare | [`staff-login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/staff-login.html) |
| **Officer** | **Rajeshwari Joshi** | `rajeshwari.joshi.nirnay` | `rajeshwari.joshi.nirnay@gmail.com` | Education | [`staff-login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/staff-login.html) |
| **Officer** | **Inspector Deepak Verma**| `deepak.verma.nirnay` | `deepak.verma.nirnay@gmail.com` | Public Safety | [`staff-login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/staff-login.html) |
| **Officer** | **Amit Bhatia** | `amit.bhatia.nirnay` | `amit.bhatia.nirnay@gmail.com` | Transport | [`staff-login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/staff-login.html) |
| **Officer** | **Alok Deshmukh** | `alok.deshmukh.nirnay` | `alok.deshmukh.nirnay@gmail.com` | Municipal Services | [`staff-login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/staff-login.html) |
| **Officer** | **Smita Mukherjee** | `smita.mukherjee.nirnay` | `smita.mukherjee.nirnay@gmail.com` | Other | [`staff-login.html`](file:///d:/Project%20Folders/Grievance%20AI/frontend/staff-login.html) |

---

## 3. Demonstration Workflow Verification

1. **Citizen Authentication**: Log in at `login.html` with `aarav.sharma.nirnay@gmail.com` (or `aarav.sharma.nirnay`) and password `Nirnay@SIH2026`.
2. **Officer Authentication**: Log in at `staff-login.html` with `rajiv.mehta.nirnay@gmail.com` (or `rajiv.mehta.nirnay`) and password `Nirnay@SIH2026` to access department-isolated complaints.
3. **Admin Authentication**: Log in with `sanjay.kulkarni.nirnay@gmail.com` and password `Nirnay@SIH2026`.

---

## 4. Reset & Seeding Command

To re-seed fresh demonstration data at any time:
```bash
python manage.py seed_demo_data
```
Or via script:
```bash
python scripts/seed_demo_data.py
```
