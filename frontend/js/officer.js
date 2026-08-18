let allGrievances = [];

document.addEventListener("DOMContentLoaded", () => {
    loadOfficerDashboard();
    setupFilters();
    window.addEventListener("languageChanged", renderFilteredGrievances);
});

function setupFilters() {
    const statusFilter = document.getElementById("statusFilter");
    const priorityFilter = document.getElementById("priorityFilter");
    const searchFilter = document.getElementById("searchFilter");

    if (statusFilter) statusFilter.addEventListener("change", renderFilteredGrievances);
    if (priorityFilter) priorityFilter.addEventListener("change", renderFilteredGrievances);
    if (searchFilter) searchFilter.addEventListener("input", renderFilteredGrievances);
}

async function loadOfficerDashboard() {
    const token = getToken();
    const role = getAuthRole();

    if (!token) {
        alert("Access Restricted: Please log in with an authorized Officer or Staff account.");
        window.location.href = "staff-login.html";
        return;
    }

    if (role === "citizen") {
        alert("Access Rejection: Citizen accounts are not authorized to view the Officer Inbox.");
        window.location.href = "staff-login.html";
        return;
    }

    let res;
    try {
        res = await apiFetch("/grievances/");
    } catch (e) {
        console.error("Failed to load officer complaints:", e);
        return;
    }

    if (res.status === 403) {
        alert("Officer access required. Please log in with an authorized officer account.");
        window.location.href = "staff-login.html";
        return;
    }

    if (!res.ok) {
        console.warn("Could not retrieve complaints:", res.data);
        return;
    }

    allGrievances = res.data.results || res.data || [];

    // Calculate Summary Stats
    let total = allGrievances.length;
    let pending = 0;
    let highPrio = 0;
    let inProgress = 0;
    let reopened = 0;
    let resolved = 0;

    allGrievances.forEach(g => {
        const status = g.status || "SUBMITTED";
        const priority = (g.priority || "").toUpperCase();

        if (status === "REOPENED") {
            reopened++;
        } else if (["SUBMITTED", "AI_PROCESSING", "UNDER_REVIEW", "ASSIGNED"].includes(status)) {
            pending++;
        } else if (status === "IN_PROGRESS") {
            inProgress++;
        } else if (["RESOLVED", "CLOSED"].includes(status)) {
            resolved++;
        }

        if (priority === "HIGH" || priority === "CRITICAL") {
            highPrio++;
        }
    });

    const assignedEl = document.getElementById("assignedCount");
    const pendingEl = document.getElementById("pendingCount");
    const highPrioEl = document.getElementById("highPrioCount");
    const progressEl = document.getElementById("progressCount");
    const reopenedEl = document.getElementById("reopenedCount");
    const resolvedEl = document.getElementById("resolvedCount");

    if (assignedEl) assignedEl.textContent = total;
    if (pendingEl) pendingEl.textContent = pending;
    if (highPrioEl) highPrioEl.textContent = highPrio;
    if (progressEl) progressEl.textContent = inProgress;
    if (reopenedEl) reopenedEl.textContent = reopened;
    if (resolvedEl) resolvedEl.textContent = resolved;

    renderFilteredGrievances();
}

function renderFilteredGrievances() {
    const statusVal = document.getElementById("statusFilter") ? document.getElementById("statusFilter").value : "ALL";
    const priorityVal = document.getElementById("priorityFilter") ? document.getElementById("priorityFilter").value : "ALL";
    const searchVal = document.getElementById("searchFilter") ? document.getElementById("searchFilter").value.trim().toLowerCase() : "";

    const table = document.getElementById("complaintTable");
    if (!table) return;

    table.innerHTML = "";

    const filtered = allGrievances.filter(g => {
        const status = g.status || "SUBMITTED";
        const priority = (g.priority || "MEDIUM").toUpperCase();
        const title = (g.title || "").toLowerCase();
        const idStr = String(g.id);

        let matchStatus = (statusVal === "ALL") || (status === statusVal);
        let matchPriority = (priorityVal === "ALL") || (priority === priorityVal);
        let matchSearch = !searchVal || title.includes(searchVal) || idStr.includes(searchVal);

        return matchStatus && matchPriority && matchSearch;
    });

    if (filtered.length === 0) {
        table.innerHTML = `<tr><td colspan="7" style="text-align:center; padding:20px; color:#64748b;">No matching complaints found.</td></tr>`;
        return;
    }

    filtered.forEach(g => {
        const status = g.status || "SUBMITTED";
        const ai = g.ai_analysis || {};
        const priority = (g.priority || ai.priority || "MEDIUM").toUpperCase();
        const gNum = g.grievance_number || `GRV-${g.id}`;
        const relatedCount = g.related_count !== undefined ? g.related_count : (g.related_complaints ? g.related_complaints.length : 0);
        const subDate = g.submission_formatted || (g.created_at ? new Date(g.created_at).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" }) : "Recent");

        const statusClass = (status === "RESOLVED" || status === "CLOSED") ? "resolved" : (status === "REOPENED" ? "critical" : (status === "IN_PROGRESS" ? "progress" : "submitted"));

        const prioClass = (priority === "HIGH" || priority === "CRITICAL") ? "critical" : "medium";
        const relBadgeStyle = relatedCount > 0 ? "background: #fef3c7; color: #92400e; font-weight: 700; border: 1px solid #fcd34d;" : "background: #f1f5f9; color: #64748b;";

        const translatedStatusStr = typeof translateStatus === "function" ? translateStatus(status) : status.replace(/_/g, " ");
        const translatedPrioStr = typeof translatePriority === "function" ? translatePriority(priority) : priority;

        const row = document.createElement("tr");
        row.innerHTML = `
            <td style="font-weight: 700; color: var(--blue-600);">${escapeHtml(gNum)}</td>
            <td style="font-weight: 500; color: var(--navy-900);">${escapeHtml(g.title)}</td>
            <td><span class="badge ${prioClass}">${escapeHtml(translatedPrioStr)}</span></td>
            <td><span class="badge ${statusClass}">${escapeHtml(translatedStatusStr)}</span></td>
            <td><span class="badge" style="${relBadgeStyle}">${relatedCount} ${relatedCount === 1 ? 'report' : 'reports'}</span></td>
            <td style="font-size: 12px; color: var(--slate-600);">${escapeHtml(subDate)}</td>
            <td>
                <div style="display:flex; gap: 6px;">
                    <button class="btn small btn-primary" onclick="viewComplaint('${escapeHtml(gNum)}')">Review & Triage</button>
                    <button class="btn small btn-dark" onclick="downloadGrievanceReport('${escapeHtml(gNum)}', this)">
                        <svg class="icon-svg" style="width:13px;height:13px;" viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
                        PDF
                    </button>
                </div>
            </td>
        `;
        table.appendChild(row);
    });
}

function viewComplaint(id) {
    const isOfficerSubdir = window.location.pathname.includes("/officers/");
    const targetUrl = isOfficerSubdir ? `complaint-view.html?id=${encodeURIComponent(id)}` : `officers/complaint-view.html?id=${encodeURIComponent(id)}`;
    window.location.href = targetUrl;
}


function escapeHtml(str) {
    if (!str) return "";
    return String(str).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}