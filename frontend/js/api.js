const API_BASE_URL = "http://127.0.0.1:8000/api";

function getToken() {
    return localStorage.getItem("access");
}

function getRefreshToken() {
    return localStorage.getItem("refresh");
}

function getAuthUser() {
    try {
        const stored = localStorage.getItem("user");
        return stored ? JSON.parse(stored) : null;
    } catch (e) {
        return null;
    }
}

function getAuthRole() {
    const role = localStorage.getItem("role");
    if (role) return role.toLowerCase();
    const user = getAuthUser();
    return user && user.role ? user.role.toLowerCase() : "";
}

function setAuthSession(data) {
    if (data.access) localStorage.setItem("access", data.access);
    if (data.refresh) localStorage.setItem("refresh", data.refresh);
    if (data.role) localStorage.setItem("role", data.role.toLowerCase());
    
    if (data.user) {
        localStorage.setItem("user", JSON.stringify(data.user));
        localStorage.setItem("grievanceUser", JSON.stringify(data.user));
    }
}

function clearAuthSession() {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    localStorage.removeItem("role");
    localStorage.removeItem("user");
    localStorage.removeItem("grievanceUser");
}

async function apiFetch(endpoint, options = {}) {
    const url = endpoint.startsWith("http")
        ? endpoint
        : `${API_BASE_URL}${endpoint.startsWith("/") ? "" : "/"}${endpoint}`;

    const headers = options.headers || {};
    const token = getToken();

    if (token && options.auth !== false) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    let body = options.body;
    if (body && typeof body === "object" && !(body instanceof FormData)) {
        headers["Content-Type"] = "application/json";
        body = JSON.stringify(body);
    }

    const fetchOptions = {
        method: options.method || "GET",
        headers,
        body
    };

    let response;
    try {
        response = await fetch(url, fetchOptions);
    } catch (err) {
        console.error("API connection failed:", err);
        throw new Error("Cannot connect to server.");
    }

    if (response.status === 401 && options.auth !== false) {
        // Attempt refresh
        const refresh = getRefreshToken();
        if (refresh) {
            try {
                const refreshRes = await fetch(`${API_BASE_URL}/auth/token/refresh/`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ refresh })
                });

                if (refreshRes.ok) {
                    const refreshData = await refreshRes.json();
                    localStorage.setItem("access", refreshData.access);
                    headers["Authorization"] = `Bearer ${refreshData.access}`;
                    response = await fetch(url, fetchOptions);
                } else {
                    clearAuthSession();
                }
            } catch (e) {
                clearAuthSession();
            }
        }
    }

    let data;
    try {
        data = await response.json();
    } catch (e) {
        data = {};
    }

    return {
        ok: response.ok,
        status: response.status,
        data
    };
}

function renderNavbar() {
    const token = getToken();
    const role = getAuthRole();
    const user = getAuthUser();
    const username = user ? (user.username || user.email || "User") : "";
    const officerType = user && user.officer_type ? user.officer_type : "";

    const navbarEl = document.querySelector(".navbar");
    if (navbarEl && !document.querySelector(".mobile-menu-toggle")) {
        const toggleBtn = document.createElement("button");
        toggleBtn.className = "mobile-menu-toggle";
        toggleBtn.type = "button";
        toggleBtn.setAttribute("aria-label", "Toggle Menu");
        toggleBtn.innerHTML = `
            <svg class="icon-svg" style="width:22px;height:22px;" viewBox="0 0 24 24"><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
        `;
        toggleBtn.addEventListener("click", () => {
            const navlinks = navbarEl.querySelector(".navlinks, .nav-links");
            if (navlinks) navlinks.classList.toggle("mobile-active");
        });
        navbarEl.appendChild(toggleBtn);
    }

    const navlinksEls = document.querySelectorAll(".navlinks, .nav-links");
    const langSelectorHtml = typeof renderLanguageSelectorHTML === "function" ? renderLanguageSelectorHTML() : "";
    const notifBellHtml = token ? `
        <div class="notif-bell-container" style="position:relative; display:inline-flex; align-items:center;">
            <button type="button" onclick="toggleNotificationMenu(event)" class="btn small btn-secondary" style="position:relative; padding:6px 10px; border-radius:8px; cursor:pointer;" aria-label="Notifications">
                🔔 <span id="navNotifBadge" style="display:none; position:absolute; top:-4px; right:-4px; background:#ef4444; color:#ffffff; font-size:10px; font-weight:700; padding:1px 5px; border-radius:10px; border:1px solid #ffffff;">0</span>
            </button>
            <div id="navNotifDropdown" style="display:none; position:absolute; right:0; top:42px; width:310px; background:#ffffff; border:1px solid #cbd5e1; border-radius:12px; box-shadow:0 12px 28px rgba(15,23,42,0.18); z-index:99999; padding:14px; text-align:left;">
                <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #f1f5f9; padding-bottom:8px; margin-bottom:8px;">
                    <strong style="font-size:13px; color:#0f172a;" data-i18n="notificationsTitle">Notifications</strong>
                    <button type="button" onclick="markAllNotificationsRead()" style="border:none; background:transparent; color:#0284c7; font-size:11px; font-weight:600; cursor:pointer;" data-i18n="markAllRead">Mark all read</button>
                </div>
                <div id="navNotifList" style="max-height:240px; overflow-y:auto; font-size:12px; color:#475569;">
                    <p style="text-align:center; color:#94a3b8; font-size:12px; margin:12px 0;">Loading notifications...</p>
                </div>
            </div>
        </div>
    ` : "";

    navlinksEls.forEach(container => {
        const path = window.location.pathname.toLowerCase();
        let html = "";
        const prefix = getRelativePrefix();

        if (token) {
            if (role === "admin") {
                html = `
                    <a href="${prefix}analytics.html" class="${path.includes('analytics.html') ? 'active' : ''}" data-i18n="navDashboard">Dashboard</a>
                    <a href="${prefix}officer.html" class="${path.includes('officer.html') ? 'active' : ''}">Grievances</a>
                    <a href="${prefix}analytics.html" class="${path.includes('analytics.html') ? 'active' : ''}" data-i18n="navAnalytics">Analytics</a>
                    <a href="${prefix}public-works.html" class="${path.includes('public-works.html') ? 'active' : ''}" data-i18n="navPublicWorks">Public Works</a>
                    ${notifBellHtml}
                    <a href="#" onclick="showProfileModal(event)" class="nav-profile-btn">
                        <svg class="icon-svg" style="width:14px;height:14px;" viewBox="0 0 24 24"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
                        Profile
                    </a>
                    ${langSelectorHtml}
                    <button onclick="handleLogout()" class="btn small btn-secondary" data-i18n="navLogout">Logout</button>
                `;
            } else if (role === "officer") {
                html = `
                    <a href="${prefix}officer.html" class="${path.includes('officer.html') ? 'active' : ''}" data-i18n="navDashboard">Dashboard</a>
                    <a href="${prefix}officer.html" class="${path.includes('officer.html') ? 'active' : ''}">Grievances</a>
                    <a href="${prefix}analytics.html" class="${path.includes('analytics.html') ? 'active' : ''}" data-i18n="navAnalytics">Analytics</a>
                    <a href="${prefix}public-works.html" class="${path.includes('public-works.html') ? 'active' : ''}" data-i18n="navPublicWorks">Public Works</a>
                    ${notifBellHtml}
                    <a href="#" onclick="showProfileModal(event)" class="nav-profile-btn">
                        <svg class="icon-svg" style="width:14px;height:14px;" viewBox="0 0 24 24"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
                        Profile
                    </a>
                    ${langSelectorHtml}
                    <button onclick="handleLogout()" class="btn small btn-secondary" data-i18n="navLogout">Logout</button>
                `;
            } else {
                // Authenticated Citizen
                html = `
                    <a href="${prefix}index.html" class="${path.endsWith('index.html') || path.endsWith('/') ? 'active' : ''}" data-i18n="navHome">Home</a>
                    <a href="${prefix}complaint.html" class="${path.includes('complaint.html') ? 'active' : ''}" data-i18n="navSubmit">Submit Grievance</a>
                    <a href="${prefix}citizen-dashboard.html" class="${path.includes('citizen-dashboard.html') ? 'active' : ''}" data-i18n="navMyGrievances">My Grievances</a>
                    <a href="${prefix}track.html" class="${path.includes('track.html') ? 'active' : ''}" data-i18n="navTrack">Track</a>
                    <a href="${prefix}public-works.html" class="${path.includes('public-works.html') ? 'active' : ''}" data-i18n="navPublicWorks">Public Works</a>
                    ${notifBellHtml}
                    <a href="#" onclick="showProfileModal(event)" class="nav-profile-btn">
                        <svg class="icon-svg" style="width:14px;height:14px;" viewBox="0 0 24 24"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
                        Profile
                    </a>
                    ${langSelectorHtml}
                    <button onclick="handleLogout()" class="btn small btn-secondary" data-i18n="navLogout">Logout</button>
                `;
            }
        } else {
            // Unauthenticated Citizen / Public Navigation
            html = `
                <a href="${prefix}index.html" class="${path.endsWith('index.html') || path.endsWith('/') ? 'active' : ''}" data-i18n="navHome">Home</a>
                <a href="${prefix}track.html" class="${path.includes('track.html') ? 'active' : ''}" data-i18n="navTrack">Track</a>
                <a href="${prefix}public-works.html" class="${path.includes('public-works.html') ? 'active' : ''}" data-i18n="navPublicWorks">Public Works</a>
                <a href="${prefix}login.html" class="${path.includes('login.html') && !path.includes('staff-login') ? 'active' : ''}" data-i18n="navLogin">Login</a>
                <a href="${prefix}register.html" class="${path.includes('register.html') ? 'active' : ''}" data-i18n="navRegister">Register</a>
                ${langSelectorHtml}
                <a href="${prefix}staff-login.html" class="btn small btn-secondary" style="margin-left: 8px;" data-i18n="navOfficerPortal">Officer Portal</a>
            `;
        }
        container.innerHTML = html;
    });

    if (token) {
        fetchNotifications();
    }
}

async function fetchNotifications() {
    const token = getToken();
    if (!token) return;

    try {
        const res = await apiFetch("/grievances/notifications/");
        if (res.ok && res.data) {
            const badge = document.getElementById("navNotifBadge");
            if (badge) {
                if (res.data.unread_count > 0) {
                    badge.textContent = res.data.unread_count;
                    badge.style.display = "inline-block";
                } else {
                    badge.style.display = "none";
                }
            }

            const listEl = document.getElementById("navNotifList");
            if (listEl) {
                const results = res.data.results || [];
                if (results.length === 0) {
                    listEl.innerHTML = `<p style="text-align:center; color:#94a3b8; font-size:12px; margin:12px 0;">No notifications yet.</p>`;
                } else {
                    listEl.innerHTML = results.map(n => `
                        <div style="padding: 8px 10px; border-bottom: 1px solid #f1f5f9; background: ${n.is_read ? '#ffffff' : '#f0f9ff'}; border-radius: 6px; margin-bottom: 4px;">
                            <strong style="display:block; font-size:12px; color:#0f172a;">${escapeNavHtml(n.title)}</strong>
                            <p style="margin:2px 0 4px 0; color:#475569; font-size:11px; line-height:1.4;">${escapeNavHtml(n.message)}</p>
                            ${n.link ? `<a href="${n.link}" style="font-size:11px; color:#0284c7; font-weight:600; text-decoration:none;">View Detail →</a>` : ''}
                        </div>
                    `).join("");
                }
            }
        }
    } catch (e) {
        console.warn("Notifications fetch error:", e);
    }
}

function toggleNotificationMenu(event) {
    if (event) event.stopPropagation();
    const dropdown = document.getElementById("navNotifDropdown");
    if (dropdown) {
        dropdown.style.display = dropdown.style.display === "none" ? "block" : "none";
    }
}

async function markAllNotificationsRead() {
    try {
        const res = await apiFetch("/grievances/notifications/read-all/", { method: "POST" });
        if (res.ok) {
            fetchNotifications();
        }
    } catch (e) {}
}

function showProfileModal(event) {
    if (event) event.preventDefault();
    const user = getAuthUser();
    if (!user) return;

    let profileModal = document.getElementById("profileModal");
    if (!profileModal) {
        profileModal = document.createElement("div");
        profileModal.id = "profileModal";
        profileModal.style.cssText = "position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(15,23,42,0.4); backdrop-filter:blur(4px); display:flex; align-items:center; justify-content:center; z-index:9999;";
        document.body.appendChild(profileModal);
    }

    const roleStr = (user.role || getAuthRole() || "Citizen").toUpperCase();
    const deptStr = user.department_name ? user.department_name : (user.officer_type ? user.officer_type.replace('_', ' ') : "General");

    profileModal.innerHTML = `
        <div class="card" style="width:100%; max-width:420px; margin:20px; padding:28px; background:#ffffff; box-shadow:0 20px 25px -5px rgba(15,23,42,0.15); border-radius:18px; position:relative;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:18px;">
                <h3 style="margin:0; font-size:18px; color:var(--navy-900);">User Profile</h3>
                <button onclick="closeProfileModal()" style="border:none; background:transparent; font-size:20px; cursor:pointer; color:var(--slate-500);">&times;</button>
            </div>
            <div style="display:flex; align-items:center; gap:14px; margin-bottom:20px; background:var(--bg-main); padding:14px; border-radius:12px; border:1px solid var(--border-color);">
                <div style="width:44px; height:44px; border-radius:50%; background:var(--blue-50); color:var(--blue-600); display:flex; align-items:center; justify-content:center; font-weight:700; font-size:18px;">
                    ${(user.username || 'U')[0].toUpperCase()}
                </div>
                <div>
                    <strong style="display:block; font-size:15px; color:var(--navy-900);">${escapeNavHtml(user.username || user.email)}</strong>
                    <span class="badge progress" style="margin-top:2px;">${roleStr}</span>
                </div>
            </div>
            <div style="display:flex; flex-direction:column; gap:12px; font-size:13px; color:var(--slate-600); margin-bottom:20px;">
                <div><small style="color:var(--slate-500); font-weight:600; display:block;">EMAIL ADDRESS</small><b>${escapeNavHtml(user.email || 'N/A')}</b></div>
                <div><small style="color:var(--slate-500); font-weight:600; display:block;">JURISDICTION / DEPARTMENT</small><b>${escapeNavHtml(deptStr)}</b></div>
                <div><small style="color:var(--slate-500); font-weight:600; display:block;">ACCOUNT STATUS</small><span style="color:var(--green-600); font-weight:600;">✓ Active Authorized Account</span></div>
            </div>
            <button onclick="closeProfileModal()" class="btn btn-secondary" style="width:100%;">Close Profile</button>
        </div>
    `;
    profileModal.style.display = "flex";
}

function closeProfileModal() {
    const profileModal = document.getElementById("profileModal");
    if (profileModal) profileModal.style.display = "none";
}

function getRelativePrefix() {
    return window.location.pathname.includes("/officers/") ? "../" : "";
}

function handleLogout() {
    clearAuthSession();
    window.location.href = getRelativePrefix() + "login.html";
}

function escapeNavHtml(str) {
    if (!str) return "";
    return String(str).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

document.addEventListener("DOMContentLoaded", renderNavbar);

async function downloadGrievanceReport(grievanceId, buttonElement) {
    if (!grievanceId) return;

    let origText = "";
    if (buttonElement) {
        origText = buttonElement.innerHTML;
        buttonElement.disabled = true;
        buttonElement.innerHTML = "⌛ Generating PDF...";
    }

    try {
        const headers = {};
        const token = getToken();
        if (token) {
            headers["Authorization"] = `Bearer ${token}`;
        }

        const response = await fetch(`${API_BASE_URL}/grievances/${encodeURIComponent(grievanceId)}/report/`, {
            method: "GET",
            headers: headers
        });

        if (!response.ok) {
            let errText = "Unable to generate PDF. Please try again.";
            try {
                const errJson = await response.json();
                errText = errJson.error || errJson.detail || errText;
            } catch (e) {}
            console.error(`PDF Generation Technical Error (${response.status}):`, errText);
            if (buttonElement) {
                buttonElement.innerHTML = "⚠️ Unable to generate PDF. Please try again.";
                setTimeout(() => {
                    buttonElement.disabled = false;
                    buttonElement.innerHTML = origText;
                }, 4000);
            } else {
                alert("Unable to generate PDF. Please try again.");
            }
            return;
        }

        const blob = await response.blob();
        const downloadUrl = window.URL.createObjectURL(blob);

        let filename = `NirnayAI_${String(grievanceId).startsWith("GRV-") ? grievanceId : 'GRV-' + grievanceId}.pdf`;
        const disposition = response.headers.get("Content-Disposition");
        if (disposition && disposition.includes("filename=")) {
            const matches = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/.exec(disposition);
            if (matches != null && matches[1]) {
                filename = matches[1].replace(/['"]/g, '');
            }
        }

        const a = document.createElement("a");
        a.href = downloadUrl;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(downloadUrl);

        if (buttonElement) {
            buttonElement.innerHTML = "✅ Download started";
            setTimeout(() => {
                buttonElement.disabled = false;
                buttonElement.innerHTML = origText;
            }, 3000);
        }
    } catch (err) {
        console.error("Technical PDF Download Error:", err);
        if (buttonElement) {
            buttonElement.innerHTML = "⚠️ Unable to generate PDF. Please try again.";
            setTimeout(() => {
                buttonElement.disabled = false;
                buttonElement.innerHTML = origText;
            }, 4000);
        } else {
            alert("Unable to generate PDF. Please try again.");
        }
    }
}

async function apiTranslateText(text, targetLang = "en", sourceLang = "auto") {
    try {
        const res = await apiFetch("/grievances/translate/", {
            method: "POST",
            auth: false,
            body: { text, target_language: targetLang, source_language: sourceLang }
        });
        if (res.ok) return res.data;
    } catch (e) {
        console.warn("Translation API failed:", e);
    }
    return { original_text: text, translated_text: text, is_translated: false };
}

async function apiTranslateGrievance(grievanceId, targetLang) {
    try {
        const res = await apiFetch(`/grievances/${encodeURIComponent(grievanceId)}/translate/`, {
            method: "POST",
            body: { target_language: targetLang }
        });
        if (res.ok) return res.data;
    } catch (e) {
        console.warn("Grievance translate API failed:", e);
    }
    return null;
}

async function apiUpdatePreferredLanguage(langCode) {
    try {
        const token = getToken();
        if (token) {
            await apiFetch("/auth/me/", {
                method: "PATCH",
                body: { preferred_language: langCode }
            });
            const user = getAuthUser();
            if (user) {
                user.preferred_language = langCode;
                localStorage.setItem("user", JSON.stringify(user));
            }
        }
    } catch (e) {
        console.warn("Failed to update user preferred language on backend:", e);
    }
}


