let availableDepartmentsList = [];

document.addEventListener("DOMContentLoaded", async () => {
    await fetchDepartmentsForStaff();
    fetchProposals();
    initProposeForm();
    window.addEventListener("languageChanged", fetchProposals);
});

async function fetchDepartmentsForStaff() {
    try {
        const token = typeof getToken === "function" ? getToken() : null;
        if (!token) return;
        const res = await fetch(`${API_BASE_URL}/grievances/departments/`, {
            headers: { "Authorization": `Bearer ${token}` }
        });
        if (res.ok) {
            availableDepartmentsList = await res.json();
        }
    } catch (e) {}
}

async function fetchProposals() {
    const listEl = document.getElementById("proposalsList");
    if (!listEl) return;

    try {
        const token = typeof getToken === "function" ? getToken() : null;
        const headers = token ? { "Authorization": `Bearer ${token}` } : {};

        const res = await fetch(`${API_BASE_URL}/public-works/`, { headers });
        const data = await res.json();

        if (res.ok && Array.isArray(data)) {
            renderProposals(data);
        } else {
            listEl.innerHTML = `<p style="color:#e5484d;">Failed to load proposals.</p>`;
        }
    } catch (err) {
        console.error("Fetch proposals error:", err);
        listEl.innerHTML = `<p style="color:#e5484d;">Cannot connect to public works server.</p>`;
    }
}

function renderProposals(proposals) {
    const listEl = document.getElementById("proposalsList");
    if (!listEl) return;

    if (proposals.length === 0) {
        listEl.innerHTML = `<div class="card"><p style="color:#64748b; margin:0;">No community proposals submitted yet. Be the first to propose a small public work above!</p></div>`;
        return;
    }

    const role = typeof getAuthRole === "function" ? getAuthRole() : "";
    const isStaff = (role === "officer" || role === "admin");

    listEl.innerHTML = proposals.map(p => {
        const statusClass = `status-${p.status}`;
        const statusStr = typeof translateStatus === "function" ? translateStatus(p.status) : p.status.replace(/_/g, ' ');
        const formattedCost = p.estimated_cost ? `₹${parseFloat(p.estimated_cost).toLocaleString('en-IN')}` : "To be estimated";
        const formattedBudget = p.allocated_budget ? `₹${parseFloat(p.allocated_budget).toLocaleString('en-IN')}` : "Pending Allocation";
        const isVoted = p.is_supported_by_me ? "voted" : "";

        let deptOptionsHtml = `<option value="">Select Department</option>`;
        availableDepartmentsList.forEach(d => {
            deptOptionsHtml += `<option value="${d.id}" ${p.department === d.id ? 'selected' : ''}>${escapeHtml(d.name)}</option>`;
        });

        const relatedCount = (p.referenced_grievance_count !== undefined && p.referenced_grievance_count !== null) ? p.referenced_grievance_count : (Array.isArray(p.referenced_grievances) ? p.referenced_grievances.length : 0);

        const locLabel = typeof t === "function" ? t("locationAreaLabel", "Location / Area") : "Location / Area";
        const estLabel = typeof t === "function" ? t("estimatedCostLabel", "Estimated Cost") : "Estimated Cost";
        const alcLabel = typeof t === "function" ? t("allocatedBudgetLabel", "Allocated Budget") : "Allocated Budget";
        const noteText = typeof t === "function" ? t("communityAdvisoryNote", "ℹ️ Community prioritization is advisory and informs government budget allocation decisions.") : "ℹ️ Community prioritization is advisory and informs government budget allocation decisions.";

        return `
            <div class="proposal-card">
                <div class="proposal-header" style="display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; margin-bottom: 12px; flex-wrap: wrap;">
                    <div>
                        <div style="display: flex; gap: 8px; align-items: center; margin-bottom: 6px; flex-wrap: wrap;">
                            <h3 class="proposal-title" style="margin: 0; font-size: 18px; color: var(--navy-900);">${escapeHtml(p.title)}</h3>
                            <span class="status-tag ${statusClass}">${escapeHtml(statusStr)}</span>
                        </div>
                        <span class="badge badge-ai" style="font-size: 11px; background: #e0f2fe; color: #0369a1; border: 1px solid #bae6fd;">
                            📊 Supported by ${relatedCount} related civic reports
                        </span>
                    </div>
                    <button class="support-badge ${isVoted}" onclick="toggleSupport(${p.id})">
                        <svg class="icon-svg" style="width:14px;height:14px;" viewBox="0 0 24 24"><path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3zM7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3"/></svg>
                        <b>${p.support_count}</b> ${p.is_supported_by_me ? "Supported" : "Support"}
                    </button>
                </div>

                <p style="color:var(--slate-600); margin:0 0 16px 0; line-height: 1.6; font-size: 14px;">${escapeHtml(p.description)}</p>

                <!-- Participatory Budget & Location Grid -->
                <div class="meta-grid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; font-size: 13px; color: var(--slate-600); background: var(--slate-50); padding: 14px; border-radius: var(--radius-md); border: 1px solid var(--slate-200);">
                    <div>📍 <b>${escapeHtml(locLabel)}:</b> ${escapeHtml(p.location_address || "Not specified")}</div>
                    <div>💰 <b>${escapeHtml(estLabel)}:</b> ${formattedCost}</div>
                    <div>🏛️ <b>${escapeHtml(alcLabel)}:</b> ${formattedBudget}</div>
                    <div>🏢 <b>Department:</b> ${escapeHtml(p.department_name || "Under Review")}</div>
                </div>

                <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 14px; flex-wrap: wrap; gap: 10px;">
                    <div style="font-size: 11.5px; color: var(--slate-500); font-style: italic;">
                        ${escapeHtml(noteText)}
                    </div>
                    <button type="button" class="btn small btn-secondary" onclick="viewProjectDetails(${p.id})">
                        View Project Details →
                    </button>
                </div>

                ${p.completion_description ? `
                    <div style="margin-top:14px; background:var(--green-50); border:1px solid var(--green-100); padding:14px 16px; border-radius:var(--radius-md); font-size:13px; color:var(--green-700);">
                        <b>Completion Report & Evidence:</b> ${escapeHtml(p.completion_description)}
                        ${p.completion_evidence ? `<div style="margin-top:8px;"><a href="${p.completion_evidence}" target="_blank" class="btn small btn-success">View Completion Proof Document/Photo</a></div>` : ""}
                    </div>
                ` : ""}

                ${isStaff ? `
                    <div style="margin-top: 18px; padding-top: 16px; border-top: 1px dashed var(--slate-300);">
                        <button class="btn small btn-secondary" onclick="toggleStaffPanel(${p.id})">
                            ⚙️ Staff Review & Funding Controls
                        </button>
                        <div id="staffPanel_${p.id}" style="display: none; margin-top: 14px; background: #f8fafc; padding: 18px; border-radius: 12px; border: 1px solid var(--slate-300);">
                            <h4 style="margin: 0 0 12px 0; font-size: 14px; color: var(--navy-900);">Government Review & Funding Decision</h4>
                            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; margin-bottom: 12px;">
                                <div>
                                    <label style="font-size: 12px; font-weight: 600; display: block; margin-bottom: 4px;">Status</label>
                                    <select id="status_${p.id}" style="height: 38px; font-size: 12px;">
                                        <option value="PROPOSED" ${p.status === 'PROPOSED' ? 'selected' : ''}>PROPOSED</option>
                                        <option value="UNDER_REVIEW" ${p.status === 'UNDER_REVIEW' ? 'selected' : ''}>UNDER REVIEW</option>
                                        <option value="APPROVED" ${p.status === 'APPROVED' ? 'selected' : ''}>APPROVED</option>
                                        <option value="FUNDED" ${p.status === 'FUNDED' ? 'selected' : ''}>FUNDED</option>
                                        <option value="IN_PROGRESS" ${p.status === 'IN_PROGRESS' ? 'selected' : ''}>IN PROGRESS</option>
                                        <option value="COMPLETED" ${p.status === 'COMPLETED' ? 'selected' : ''}>COMPLETED</option>
                                        <option value="REJECTED" ${p.status === 'REJECTED' ? 'selected' : ''}>REJECTED</option>
                                    </select>
                                </div>
                                <div>
                                    <label style="font-size: 12px; font-weight: 600; display: block; margin-bottom: 4px;">Estimated Cost (₹)</label>
                                    <input type="number" id="cost_${p.id}" value="${p.estimated_cost || ''}" placeholder="e.g. 150000" style="height: 38px; font-size: 12px;" />
                                </div>
                                <div>
                                    <label style="font-size: 12px; font-weight: 600; display: block; margin-bottom: 4px;">Allocated Budget (₹)</label>
                                    <input type="number" id="budget_${p.id}" value="${p.allocated_budget || ''}" placeholder="e.g. 150000" style="height: 38px; font-size: 12px;" />
                                </div>
                                <div>
                                    <label style="font-size: 12px; font-weight: 600; display: block; margin-bottom: 4px;">Assigned Dept</label>
                                    <select id="dept_${p.id}" style="height: 38px; font-size: 12px;">
                                        ${deptOptionsHtml}
                                    </select>
                                </div>
                            </div>
                            <button class="btn small btn-primary" onclick="saveStaffReview(${p.id})">Save Review Decision</button>
                            <div id="staffMsg_${p.id}" style="margin-top: 8px; font-size: 12px; font-weight: 600;"></div>
                        </div>
                    </div>
                ` : ''}
            </div>
        `;
    }).join("");
}

function toggleStaffPanel(proposalId) {
    const el = document.getElementById(`staffPanel_${proposalId}`);
    if (el) el.style.display = el.style.display === "none" ? "block" : "none";
}

async function saveStaffReview(proposalId) {
    const statusVal = document.getElementById(`status_${proposalId}`).value;
    const costVal = document.getElementById(`cost_${proposalId}`).value;
    const budgetVal = document.getElementById(`budget_${proposalId}`).value;
    const deptVal = document.getElementById(`dept_${proposalId}`).value;
    const msgEl = document.getElementById(`staffMsg_${proposalId}`);

    msgEl.style.color = "#0284c7";
    msgEl.textContent = "Saving review decision...";

    try {
        const token = typeof getToken === "function" ? getToken() : null;
        const res = await fetch(`${API_BASE_URL}/public-works/${proposalId}/admin-manage/`, {
            method: "PATCH",
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                status: statusVal,
                estimated_cost: costVal ? parseFloat(costVal) : null,
                allocated_budget: budgetVal ? parseFloat(budgetVal) : null,
                department_id: deptVal ? parseInt(deptVal) : null
            })
        });

        if (res.ok) {
            msgEl.style.color = "#16a34a";
            msgEl.textContent = "Review decision saved successfully!";
            setTimeout(() => { fetchProposals(); }, 800);
        } else {
            const data = await res.json();
            msgEl.style.color = "#dc2626";
            msgEl.textContent = data.error || data.detail || "Save failed.";
        }
    } catch (err) {
        msgEl.style.color = "#dc2626";
        msgEl.textContent = "Server error.";
    }
}

async function toggleSupport(proposalId) {
    const token = typeof getToken === "function" ? getToken() : null;
    if (!token) {
        alert("Please login to support or upvote public work proposals.");
        window.location.href = "login.html?redirect=public-works";
        return;
    }

    try {
        const res = await fetch(`${API_BASE_URL}/public-works/${proposalId}/support/`, {
            method: "POST",
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }
        });
        const data = await res.json();
        if (res.ok) {
            fetchProposals();
        } else {
            alert(data.error || "Could not record support vote.");
        }
    } catch (err) {
        console.error("Toggle support error:", err);
        alert("Server error while voting.");
    }
}

function initProposeForm() {
    const form = document.getElementById("proposeWorkForm");
    const geoBtn = document.getElementById("propGeoBtn");

    if (geoBtn) {
        geoBtn.addEventListener("click", () => {
            if (!navigator.geolocation) {
                alert("Geolocation is not supported by your browser.");
                return;
            }
            geoBtn.textContent = "⌛ Detecting location...";
            navigator.geolocation.getCurrentPosition(
                (pos) => {
                    const lat = pos.coords.latitude.toFixed(6);
                    const lng = pos.coords.longitude.toFixed(6);
                    const locInput = document.getElementById("propLocation");
                    if (locInput) locInput.value = `Lat: ${lat}, Lng: ${lng}`;
                    geoBtn.textContent = "📍 Location Detected";
                    setTimeout(() => { geoBtn.textContent = "📍 Use My Current Location"; }, 3000);
                },
                (err) => {
                    console.warn("Geolocation error:", err);
                    alert("Could not detect current location. Please enter area manually.");
                    geoBtn.textContent = "📍 Use My Current Location";
                },
                { enableHighAccuracy: true, timeout: 10000 }
            );
        });
    }

    if (!form) return;

    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        const token = typeof getToken === "function" ? getToken() : null;
        if (!token) {
            alert("Please login to propose a public work project.");
            window.location.href = "login.html?redirect=public-works";
            return;
        }

        const title = document.getElementById("propTitle").value.trim();
        const description = document.getElementById("propDescription").value.trim();
        const location_address = document.getElementById("propLocation").value.trim();
        const estimated_cost = document.getElementById("propCost").value;
        const msgEl = document.getElementById("proposeMsg");

        if (msgEl) {
            msgEl.style.color = "#0284c7";
            msgEl.textContent = "Submitting public work proposal...";
        }

        try {
            const res = await fetch(`${API_BASE_URL}/public-works/`, {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    title,
                    description,
                    location_address,
                    estimated_cost: estimated_cost ? parseFloat(estimated_cost) : null
                })
            });
            const data = await res.json();

            if (res.ok && data.id) {
                if (msgEl) {
                    msgEl.style.color = "#16a34a";
                    msgEl.textContent = "🎉 Public work proposal submitted successfully!";
                }
                form.reset();
                fetchProposals();
            } else {
                if (msgEl) {
                    msgEl.style.color = "#dc2626";
                    msgEl.textContent = data.detail || data.error || "Failed to submit proposal.";
                }
            }
        } catch (err) {
            console.error("Propose work error:", err);
            if (msgEl) {
                msgEl.style.color = "#dc2626";
                msgEl.textContent = "Cannot connect to server.";
            }
        }
    });
}

function escapeHtml(text) {
    if (!text) return "";
    return String(text)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

async function viewProjectDetails(proposalId) {
    try {
        const token = typeof getToken === "function" ? getToken() : null;
        const headers = token ? { "Authorization": `Bearer ${token}` } : {};
        const res = await fetch(`${API_BASE_URL}/public-works/${proposalId}/`, { headers });
        const p = await res.json();
        if (!res.ok) {
            alert(p.error || "Could not fetch proposal details.");
            return;
        }

        let modal = document.getElementById("projectDetailModal");
        if (!modal) {
            modal = document.createElement("div");
            modal.id = "projectDetailModal";
            modal.style.cssText = "position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(15,23,42,0.5); backdrop-filter:blur(4px); display:flex; align-items:center; justify-content:center; z-index:99999;";
            document.body.appendChild(modal);
        }

        const formattedCost = p.estimated_cost ? `₹${parseFloat(p.estimated_cost).toLocaleString('en-IN')}` : "To be estimated";
        const formattedBudget = p.allocated_budget ? `₹${parseFloat(p.allocated_budget).toLocaleString('en-IN')}` : "Pending Allocation";
        const relatedCount = (p.referenced_grievance_count !== undefined && p.referenced_grievance_count !== null) ? p.referenced_grievance_count : 0;

        modal.innerHTML = `
            <div class="card" style="width:100%; max-width:580px; margin:20px; padding:28px; background:#ffffff; box-shadow:0 25px 50px -12px rgba(15,23,42,0.25); border-radius:18px; max-height:85vh; overflow-y:auto;">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:16px;">
                    <div>
                        <h3 style="margin:0 0 6px 0; font-size:20px; color:var(--navy-900);">${escapeHtml(p.title)}</h3>
                        <span class="status-tag status-${p.status}">${p.status.replace(/_/g, ' ')}</span>
                    </div>
                    <button onclick="document.getElementById('projectDetailModal').style.display='none'" style="border:none; background:transparent; font-size:24px; cursor:pointer; color:var(--slate-500);">&times;</button>
                </div>
                <div style="background:var(--slate-50); padding:16px; border-radius:10px; border:1px solid var(--slate-200); margin-bottom:16px;">
                    <strong style="font-size:12px; color:var(--slate-500); display:block; margin-bottom:4px; text-transform:uppercase;">Civic Infrastructure Problem Statement</strong>
                    <p style="margin:0; font-size:14px; color:var(--navy-900); line-height:1.6;">${escapeHtml(p.description)}</p>
                </div>
                <div style="display:grid; grid-template-columns:1fr 1fr; gap:12px; font-size:13px; margin-bottom:16px; background:#f0f9ff; padding:14px; border-radius:10px; border:1px solid #bae6fd;">
                    <div>📍 <b>Location:</b> ${escapeHtml(p.location_address || 'Not specified')}</div>
                    <div>🏢 <b>Responsible Unit:</b> ${escapeHtml(p.department_name || 'Under Review')}</div>
                    <div>💰 <b>Estimated Cost:</b> ${formattedCost}</div>
                    <div>🏛️ <b>Approved Allocation:</b> ${formattedBudget}</div>
                    <div>📊 <b>Supporting Reports:</b> ${relatedCount} related grievances</div>
                    <div>👍 <b>Community Supporters:</b> ${p.support_count} citizens</div>
                </div>
                <div style="font-size:12px; color:var(--slate-500); background:var(--amber-50); border:1px solid var(--amber-100); padding:10px; border-radius:8px; margin-bottom:18px;">
                    ℹ️ <b>Participatory Budget Transparency Note:</b> This project proposal is based on aggregated civic complaint trends. Funding status is updated as municipal budget allocation decisions proceed.
                </div>
                <button onclick="document.getElementById('projectDetailModal').style.display='none'" class="btn btn-secondary" style="width:100%;">Close Details</button>
            </div>
        `;
        modal.style.display = "flex";
    } catch (e) {
        console.error("View project details error:", e);
    }
}
