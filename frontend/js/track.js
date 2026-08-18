let currentTrackedId = null;

document.addEventListener("DOMContentLoaded", () => {
    const params = new URLSearchParams(window.location.search);
    const id = params.get("id");
    if (id) {
        currentTrackedId = id;
        document.getElementById("complaintId").value = id;
        fetchAndRenderTracking(id);
    }

    window.addEventListener("languageChanged", () => {
        if (currentTrackedId) {
            fetchAndRenderTracking(currentTrackedId);
        }
    });
});

const trackForm = document.getElementById("trackForm");
if (trackForm) {
    trackForm.addEventListener("submit", function (event) {
        event.preventDefault();
        const id = document.getElementById("complaintId").value.trim();
        if (id) fetchAndRenderTracking(id);
    });
}

async function fetchAndRenderTracking(rawId) {
    const cleanId = rawId.trim();
    const resultBox = document.getElementById("trackResult");

    if (!resultBox) return;

    resultBox.innerHTML = `
        <div class="card" style="padding: 30px; text-align: center; color: #1468e8;">
            <p>⌛ Loading grievance details for #${escapeHtml(cleanId)}...</p>
        </div>
    `;

    try {
        let res = await apiFetch(`/grievances/track/${encodeURIComponent(cleanId)}/`, { auth: false });
        if (!res.ok) {
            res = await apiFetch(`/grievances/${encodeURIComponent(cleanId)}/`);
        }


        if (!res.ok) {
            resultBox.innerHTML = `
                <div class="card" style="padding: 24px; color: #e5484d;">
                    <h3>Grievance #${escapeHtml(cleanId)} Not Found</h3>
                    <p style="font-size: 13px;">Please check the grievance number or ID and try again.</p>
                </div>
            `;
            return;
        }

        const g = res.data;
        const gNum = g.grievance_number || `GRV-${g.id}`;
        const rawStatus = g.status || "SUBMITTED";
        const statusStr = typeof translateStatus === "function" ? translateStatus(rawStatus) : rawStatus.replace(/_/g, " ");
        const createdDate = g.created_at ? new Date(g.created_at).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "Recently";

        // Timeline step calculation
        let currentStep = 1;
        if (g.ai_analysis || g.status === "AI_PROCESSING") currentStep = 2;
        if (g.assignments && g.assignments.length > 0) currentStep = 3;
        if (["UNDER_REVIEW", "ASSIGNED", "IN_PROGRESS"].includes(g.status)) currentStep = Math.max(currentStep, 4);
        if (["RESOLVED", "CLOSED"].includes(g.status)) currentStep = 5;

        function cleanLocationAddress(rawStr) {
            if (!rawStr) return "Address not available";
            let text = String(rawStr).trim();
            if (!text) return "Address not available";
            const prefixes = [
                /Exact GPS Pin Location:\s*/gi,
                /GPS Location:\s*/gi,
                /Location provided via GPS\s*/gi,
                /Location:\s*/gi,
                /Address:\s*/gi,
                /AI Extracted Landmark:\s*/gi,
                /AI Landmark:\s*/gi,
            ];
            prefixes.forEach(p => { text = text.replace(p, ""); });
            text = text.replace(/\(?\s*[\d\.]+\s*°?\s*[NnSs]?\s*,\s*[\d\.]+\s*°?\s*[EeWw]?\s*\)?/gi, "");
            text = text.replace(/\(?\s*Lat\s*[\d\.]+\s*,\s*Lng\s*[\d\.]+\s*\)?/gi, "");
            text = text.replace(/\(AI Extracted Landmark:[^\)]*\)/gi, "");
            text = text.replace(/\(Pothole Issue[^\)]*\)/gi, "");
            text = text.replace(/\(Issue:[^\)]*\)/gi, "");
            text = text.replace(/[\(\)\[\]]/g, "");
            text = text.replace(/^[,\s\-:\.]+/g, "");
            text = text.replace(/[,\s\-:\.]+$ me/g, "");
            text = text.replace(/\s*,\s*/g, ", ");
            text = text.replace(/\s+/g, " ").trim();
            const invalidWords = new Set(["रहता", "है", "था", "रहे", "होता", "होती", "address not provided", "not specified", "address not available", "n/a"]);
            if (!text || invalidWords.has(text.toLowerCase())) return "Address not available";
            return text;
        }

        // Location data
        const loc = g.location || {};
        const hasCoords = Boolean(loc && loc.latitude != null && loc.longitude != null && !isNaN(loc.latitude) && !isNaN(loc.longitude));
        const cleanedAddr = cleanLocationAddress(loc.address);
        const addressText = (cleanedAddr !== "Address not available") ? escapeHtml(cleanedAddr) : "Address not available";


        // AI Data
        const ai = g.ai_analysis || {};
        const deptName = g.department_name || (ai && ai.department_name) || (g.assignments && g.assignments[0] ? g.assignments[0].department_name : null) || "Classification unavailable";
        const rawPriority = (g.priority || ai.priority || "MEDIUM").toUpperCase();
        const priorityStr = typeof translatePriority === "function" ? translatePriority(rawPriority) : rawPriority;

        // Resolution Data
        const resData = g.resolution || null;

        resultBox.innerHTML = `
            <div class="card" style="margin-bottom: 20px;">
                <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border-color); padding-bottom: 16px; margin-bottom: 20px; flex-wrap: wrap; gap: 12px;">
                    <div>
                        <h2 style="margin: 0; font-size: 22px; color: var(--blue-600);">Grievance ${escapeHtml(gNum)}</h2>
                        <small style="color: var(--slate-500);">Submitted on ${createdDate}</small>
                    </div>
                    <div style="display: flex; gap: 10px; align-items: center; flex-wrap: wrap;">
                        <button onclick="downloadGrievanceReport('${gNum}', this)" class="btn small btn-dark">
                            <svg class="icon-svg" viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
                            Download PDF Report
                        </button>
                        <span class="badge ${currentStep === 5 ? 'resolved' : 'progress'}">${statusStr}</span>
                    </div>
                </div>

                <div class="details" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; margin-bottom: 24px;">
                    <div class="detail"><small style="color:var(--slate-500); display:block; font-size:11px; font-weight:600;">TITLE</small><b style="color:var(--navy-900);">${escapeHtml(g.title || '')}</b></div>
                    <div class="detail"><small style="color:var(--slate-500); display:block; font-size:11px; font-weight:600;">DEPARTMENT</small><b>${escapeHtml(deptName)}</b></div>
                    <div class="detail"><small style="color:var(--slate-500); display:block; font-size:11px; font-weight:600;">PRIORITY</small><span class="badge ${priorityStr.toLowerCase() === 'high' || priorityStr.toLowerCase() === 'critical' ? 'critical' : 'medium'}">${priorityStr}</span></div>
                    <div class="detail"><small style="color:var(--slate-500); display:block; font-size:11px; font-weight:600;">LOCATION ADDRESS</small><b>${addressText}</b></div>
                    ${hasCoords ? `
                        <div class="detail"><small style="color:var(--slate-500); display:block; font-size:11px; font-weight:600;">LATITUDE</small><b>${loc.latitude}</b></div>
                        <div class="detail"><small style="color:var(--slate-500); display:block; font-size:11px; font-weight:600;">LONGITUDE</small><b>${loc.longitude}</b></div>
                    ` : ''}
                </div>

                <div style="margin-bottom: 24px; padding: 16px; background: var(--slate-50); border-radius: var(--radius-md); border: 1px solid var(--slate-200);">
                    <small style="color:var(--slate-500); font-weight:600; display:block; margin-bottom: 6px;">ORIGINAL CITIZEN STATEMENT</small>
                    <p style="margin: 0; font-size: 14px; color: var(--navy-900); line-height: 1.6;">${escapeHtml(g.description || '')}</p>
                </div>


                ${hasCoords ? `
                    <div style="margin-bottom: 24px;">
                        <small style="color:var(--slate-500); font-weight:600; display:block; margin-bottom: 8px;">GRIEVANCE LOCATION MAP</small>
                        <div id="trackMap" style="height: 220px; width: 100%; border-radius: var(--radius-md); border: 1px solid var(--slate-300);"></div>
                    </div>
                ` : ''}

                <h3 style="font-size: 16px; margin: 24px 0 16px;">Complete Grievance Lifecycle Timeline</h3>
                <div class="timeline">
                    ${(() => {
                        const events = g.timeline || [];
                        if (events.length === 0) return `<p style="font-size:13px; color:#64748b;">Timeline records unavailable.</p>`;
                        return events.map((ev, idx) => `
                            <div class="step completed">
                                <i class="dot">✓</i>
                                <h4 style="margin: 0; font-size: 14px; color: var(--navy-900);">${escapeHtml(ev.label)}</h4>
                                <p style="margin: 2px 0 0; font-size: 12px; color: var(--slate-600);">
                                    ${ev.date ? escapeHtml(ev.date) : ''} ${ev.time ? '• ' + escapeHtml(ev.time) : ''}
                                    ${ev.actor ? ' &nbsp;•&nbsp; <span style="color:#0284c7; font-weight:600;">' + escapeHtml(ev.actor) + ' (' + escapeHtml(ev.role || 'Actor') + ')</span>' : ''}
                                </p>
                                ${ev.remark ? `<p style="margin: 4px 0 0; font-size: 12px; color: var(--slate-700); background: #f8fafc; padding: 6px 10px; border-radius: 6px; border: 1px solid #e2e8f0;">${escapeHtml(ev.remark)}</p>` : ''}
                            </div>
                        `).join("");
                    })()}
                </div>

                ${resData ? `
                    <div style="margin-top: 24px; padding: 20px; background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: var(--radius-md);">
                        <h4 style="margin: 0 0 8px; color: #15803d; font-size: 16px;">Official Resolution Report</h4>
                        <p style="margin: 0 0 14px; font-size: 14px; color: #166534; line-height: 1.6;">${escapeHtml(resData.description)}</p>
                        
                        <div style="margin-top: 12px; border-top: 1px solid #dcfce7; padding-top: 12px;">
                            <strong style="display: block; font-size: 13px; color: #14532d; margin-bottom: 2px;">Resolution Evidence</strong>
                            <small style="display: block; color: #166534; font-size: 11px; margin-bottom: 10px;">Evidence uploaded by the responsible department.</small>
                            <div style="display: flex; gap: 12px; flex-wrap: wrap;">
                                ${(() => {
                                    const evs = resData.evidences || g.evidences || [];
                                    const resEvs = evs.filter(e => e.evidence_type === "RESOLUTION" || !e.evidence_type);
                                    if (resEvs.length > 0) {
                                        return resEvs.map(ev => `
                                            <a href="${ev.file}" target="_blank" style="display: block; width: 140px; height: 105px; border-radius: 8px; overflow: hidden; border: 2px solid #86efac; box-shadow: 0 2px 6px rgba(0,0,0,0.08);">
                                                <img src="${ev.file}" alt="After-Repair Photograph" style="width: 100%; height: 100%; object-fit: cover;" />
                                            </a>
                                        `).join("");
                                    } else if (resData.evidence) {
                                        return `
                                            <a href="${resData.evidence}" target="_blank" style="display: block; width: 140px; height: 105px; border-radius: 8px; overflow: hidden; border: 2px solid #86efac; box-shadow: 0 2px 6px rgba(0,0,0,0.08);">
                                                <img src="${resData.evidence}" alt="After-Repair Photograph" style="width: 100%; height: 100%; object-fit: cover;" />
                                            </a>
                                        `;
                                    } else {
                                        return `<span style="font-size: 12px; color: #166534;">No photographs attached.</span>`;
                                    }
                                })()}
                            </div>
                        </div>
                    </div>
                ` : ''}

                ${g.status === "REOPENED" ? `
                    <div id="reopenedBanner" style="margin-top: 24px; padding: 20px; background: #fff7ed; border: 2px solid #ea580c; border-radius: var(--radius-md);">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; flex-wrap: wrap; gap: 8px;">
                            <h4 style="margin: 0; color: #9a3412; font-size: 16px;">⚠️ REOPEN REQUEST PENDING OFFICER REVIEW</h4>
                            <span class="badge" style="background: #ea580c; color: #ffffff; font-weight: 700;">REOPENED</span>
                        </div>
                        <p style="margin: 0 0 12px 0; font-size: 13.5px; color: #9a3412; line-height: 1.5;">
                            You requested this grievance to be reopened. The assigned department officer has been alerted to review your reopen reason and take corrective action.
                        </p>
                        <div style="background: #ffffff; padding: 12px 14px; border-radius: 8px; border: 1px solid #fed7aa; font-size: 13px; color: #7c2d12;">
                            <strong style="display: block; font-size: 12px; text-transform: uppercase; margin-bottom: 4px; color: #c2410c;">Your Reopen Reason:</strong>
                            ${escapeHtml(g.reopen_reason || "Resolution provided was incomplete or unsatisfactory.")}
                        </div>
                    </div>
                ` : ''}

                ${g.status === "RESOLVED" && !g.verified_by_citizen ? `
                    <div id="citizenVerifyCard" style="margin-top: 24px; padding: 20px; background: #f0f9ff; border: 2px solid #0284c7; border-radius: var(--radius-md);">
                        <h4 style="margin: 0 0 6px 0; color: #0369a1; font-size: 16px;" data-i18n="verificationPrompt">Was this issue actually resolved?</h4>
                        <p style="margin: 0 0 16px 0; font-size: 13px; color: #0284c7;">
                            The maintenance unit marked this grievance as resolved. Please verify if the work was completed to your satisfaction.
                        </p>

                        <div style="display: flex; gap: 12px; flex-wrap: wrap;">
                            <button type="button" onclick="handleCitizenVerification('${escapeHtml(gNum)}', 'confirm')" class="btn small btn-success" style="padding: 10px 18px; font-weight: 700;" data-i18n="verificationYes">
                                ✓ YES — Issue Resolved
                            </button>
                            <button type="button" onclick="showReopenModal('${escapeHtml(gNum)}')" class="btn small btn-danger" style="padding: 10px 18px; font-weight: 700;" data-i18n="verificationNo">
                                ✕ NO — Reopen Issue
                            </button>
                        </div>
                        <div id="verifyMsg" style="margin-top: 10px; font-size: 13px; font-weight: 600;"></div>
                    </div>

                    <div id="reopenModal_${escapeHtml(gNum)}" style="display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(15,23,42,0.5); backdrop-filter: blur(4px); justify-content: center; align-items: center; z-index: 99999;">
                        <div class="card" style="width: 100%; max-width: 480px; margin: 20px; padding: 24px; background: #ffffff; border-radius: 16px; box-shadow: 0 20px 25px -5px rgba(0,0,0,0.2);">
                            <h3 style="margin: 0 0 10px 0; font-size: 18px; color: #991b1b;">Reopen Grievance</h3>
                            <p style="font-size: 13px; color: #475569; margin-bottom: 14px;">Please specify why the resolution provided is incomplete or unsatisfactory.</p>
                            <textarea id="reopenReason_${escapeHtml(gNum)}" rows="4" style="width: 100%; padding: 12px; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 13.5px; box-sizing: border-box; margin-bottom: 16px;" placeholder="Describe why this issue is not resolved..."></textarea>
                            <div style="display: flex; justify-content: flex-end; gap: 10px;">
                                <button type="button" onclick="closeReopenModal('${escapeHtml(gNum)}')" class="btn small btn-secondary" data-i18n="reopenCancelBtn">Cancel</button>
                                <button type="button" onclick="handleCitizenVerification('${escapeHtml(gNum)}', 'reopen')" class="btn small btn-danger" data-i18n="reopenSubmitBtn">Submit Reopen Request</button>
                            </div>
                            <div id="modalReopenMsg_${escapeHtml(gNum)}" style="margin-top: 10px; font-size: 12px; font-weight: 600; color: #dc2626;"></div>
                        </div>
                    </div>
                ` : ''}


                ${["RESOLVED", "CLOSED"].includes(g.status) && (g.verified_by_citizen || g.status === "CLOSED") ? `
                    <div id="feedbackSection" style="margin-top: 24px; padding: 18px; background: var(--amber-50); border: 1px solid var(--amber-100); border-radius: var(--radius-md);">
                        <h4 style="margin: 0 0 8px; color: var(--amber-700);">Citizen Resolution Feedback</h4>
                        <form id="feedbackForm">
                            <div style="display: flex; gap: 10px; align-items: center; margin-bottom: 10px;">
                                <label style="font-size: 13px; font-weight: 600; color: #9a3412;">Rating (1 to 5):</label>
                                <select id="ratingSelect" required style="padding: 4px 8px; border-radius: 6px;">
                                    <option value="5">⭐⭐⭐⭐⭐ 5 - Excellent</option>
                                    <option value="4">⭐⭐⭐⭐ 4 - Good</option>
                                    <option value="3">⭐⭐⭐ 3 - Average</option>
                                    <option value="2">⭐⭐ 2 - Poor</option>
                                    <option value="1">⭐ 1 - Very Poor</option>
                                </select>
                            </div>
                            <textarea id="feedbackComment" placeholder="Share your experience with the resolution..." style="width: 100%; min-height: 60px; padding: 8px; border-radius: 6px; border: 1px solid #fdba74; font-size: 13px; margin-bottom: 10px;"></textarea>
                            <button type="submit" class="btn small" style="background: #ea580c; color: white;">Submit Feedback</button>
                            <div id="feedbackMsg" style="margin-top: 8px; font-size: 12px; font-weight: bold;"></div>
                        </form>
                    </div>
                ` : ''}
            </div>
        `;

        // Initialize Location Map Preview if Coords exist
        if (hasCoords && typeof L !== "undefined") {
            setTimeout(() => {
                const trackMapContainer = document.getElementById("trackMap");
                if (trackMapContainer) {
                    const trackMap = L.map("trackMap").setView([loc.latitude, loc.longitude], 14);
                    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
                        attribution: "© OpenStreetMap contributors"
                    }).addTo(trackMap);
                    L.marker([loc.latitude, loc.longitude]).addTo(trackMap)
                        .bindPopup(`<b>Grievance ${escapeHtml(gNum)}</b><br>${addressText}`).openPopup();
                    setTimeout(() => { trackMap.invalidateSize(); }, 200);
                }
            }, 100);
        }


        // Attach feedback submit handler
        const fbForm = document.getElementById("feedbackForm");
        if (fbForm) {
            fbForm.addEventListener("submit", async (e) => {
                e.preventDefault();
                const rating = parseInt(document.getElementById("ratingSelect").value);
                const comment = document.getElementById("feedbackComment").value.trim();
                const fbMsg = document.getElementById("feedbackMsg");

                try {
                    const fbRes = await apiFetch(`/grievances/${g.id}/feedback/`, {
                        method: "POST",
                        body: { rating, comment }
                    });

                    if (fbRes.ok) {
                        fbMsg.style.color = "#16a34a";
                        fbMsg.textContent = "Thank you! Your feedback has been recorded.";
                        fbForm.reset();
                    } else {
                        fbMsg.style.color = "#dc2626";
                        fbMsg.textContent = fbRes.data.error || fbRes.data.detail || "Could not submit feedback.";
                    }
                } catch (err) {
                    fbMsg.style.color = "#dc2626";
                    fbMsg.textContent = "Server connection failed.";
                }
            });
        }

    } catch (e) {
        console.error("Tracking render error:", e);
        resultBox.innerHTML = `
            <div class="card" style="padding: 20px; color: #e5484d;">
                <p>Failed to connect to server.</p>
            </div>
        `;
    }
}

function escapeHtml(str) {
    if (!str) return "";
    return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}

function showReopenModal(grievanceId) {
    const modal = document.getElementById(`reopenModal_${grievanceId}`);
    if (modal) modal.style.display = "flex";
}

function closeReopenModal(grievanceId) {
    const modal = document.getElementById(`reopenModal_${grievanceId}`);
    if (modal) modal.style.display = "none";
}

async function handleCitizenVerification(grievanceId, action) {
    const msgEl = document.getElementById("verifyMsg") || document.getElementById(`modalReopenMsg_${grievanceId}`);
    let reason = "";

    if (action === "reopen") {
        const reasonInput = document.getElementById(`reopenReason_${grievanceId}`);
        reason = reasonInput ? reasonInput.value.trim() : "";
        if (!reason) {
            if (msgEl) {
                msgEl.style.color = "#dc2626";
                msgEl.textContent = "Please enter a reason for reopening this grievance.";
            }
            return;
        }
    }

    if (msgEl) {
        msgEl.style.color = "#0284c7";
        msgEl.textContent = "Processing request...";
    }

    try {
        const res = await apiFetch(`/grievances/${grievanceId}/verify/`, {
            method: "POST",
            body: { action, reason }
        });

        if (res.ok) {
            closeReopenModal(grievanceId);
            if (msgEl) {
                msgEl.style.color = "#16a34a";
                msgEl.textContent = action === "confirm" ? "✅ Resolution verified and closed!" : "✅ Grievance reopened.";
            }
            setTimeout(() => {
                fetchAndRenderTracking(grievanceId);
            }, 800);
        } else {
            if (msgEl) {
                msgEl.style.color = "#dc2626";
                msgEl.textContent = res.data.error || res.data.detail || "Action failed.";
            }
        }
    } catch (e) {
        if (msgEl) {
            msgEl.style.color = "#dc2626";
            msgEl.textContent = "Server connection error.";
        }
    }
}