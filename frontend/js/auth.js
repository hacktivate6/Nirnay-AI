// Citizen Login Form Handler
const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const username = document.getElementById("username").value.trim();
        const password = document.getElementById("password").value;
        const msgEl = document.getElementById("loginMessage");

        if (msgEl) {
            msgEl.style.color = "#0284c7";
            msgEl.textContent = "Logging in...";
        }

        try {
            const res = await apiFetch("/auth/login/", {
                method: "POST",
                auth: false,
                body: { username, password }
            });

            if (res.ok && (res.data.access || (res.data.tokens && res.data.tokens.access))) {
                setAuthSession(res.data);
                const role = getAuthRole();

                if (msgEl) {
                    msgEl.style.color = "#16a34a";
                    msgEl.textContent = "Login successful! Redirecting...";
                }

                setTimeout(() => {
                    if (role === "admin") {
                        window.location.href = "analytics.html";
                    } else if (role === "officer") {
                        window.location.href = "officer.html";
                    } else {
                        window.location.href = "citizen-dashboard.html";
                    }
                }, 500);
            } else {
                if (msgEl) {
                    msgEl.style.color = "#dc2626";
                    msgEl.textContent = res.data.error || res.data.detail || "Login failed. Invalid credentials.";
                }
            }
        } catch (error) {
            if (msgEl) {
                msgEl.style.color = "#dc2626";
                msgEl.textContent = "Cannot connect to server.";
            }
        }
    });
}

// Officer & Staff Login Form Handler
const staffLoginForm = document.getElementById("staffLoginForm");

if (staffLoginForm) {
    staffLoginForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const username = document.getElementById("staffUsername").value.trim();
        const password = document.getElementById("staffPassword").value;
        const msgEl = document.getElementById("staffLoginMessage");

        if (msgEl) {
            msgEl.style.color = "#0284c7";
            msgEl.textContent = "Authenticating staff credentials...";
        }

        try {
            const res = await apiFetch("/auth/login/", {
                method: "POST",
                auth: false,
                body: { username, password }
            });

            if (res.ok && (res.data.access || (res.data.tokens && res.data.tokens.access))) {
                setAuthSession(res.data);
                const role = getAuthRole();

                if (role === "admin") {
                    if (msgEl) {
                        msgEl.style.color = "#16a34a";
                        msgEl.textContent = "Admin Login verified. Redirecting to Admin Dashboard...";
                    }
                    setTimeout(() => {
                        window.location.href = "analytics.html";
                    }, 500);
                } else if (role === "officer") {
                    if (msgEl) {
                        msgEl.style.color = "#16a34a";
                        msgEl.textContent = "Officer Login verified. Redirecting to Officer Inbox...";
                    }
                    setTimeout(() => {
                        window.location.href = "officer.html";
                    }, 500);
                } else {
                    // Citizen account tried to log in through Staff Login
                    clearAuthSession();
                    if (msgEl) {
                        msgEl.style.color = "#dc2626";
                        msgEl.textContent = "Access Denied: Citizen accounts cannot log in through Staff Portal. Please use Citizen Login.";
                    }
                }
            } else {
                if (msgEl) {
                    msgEl.style.color = "#dc2626";
                    msgEl.textContent = res.data.error || res.data.detail || "Staff authentication failed. Check your credentials.";
                }
            }
        } catch (error) {
            if (msgEl) {
                msgEl.style.color = "#dc2626";
                msgEl.textContent = "Cannot connect to server.";
            }
        }
    });
}

// Public Citizen Registration Handler
const registerForm = document.getElementById("registerForm");

if (registerForm) {
    registerForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const name = document.getElementById("name").value.trim();
        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;
        const district = document.getElementById("district") ? document.getElementById("district").value : "";
        const msgEl = document.getElementById("registerMessage");

        if (msgEl) {
            msgEl.style.color = "#0284c7";
            msgEl.textContent = "Creating citizen account...";
        }

        try {
            const res = await apiFetch("/auth/register/", {
                method: "POST",
                auth: false,
                body: {
                    username: name,
                    email,
                    password,
                    district
                }
            });

            if (res.ok) {
                if (msgEl) {
                    msgEl.style.color = "#16a34a";
                    msgEl.textContent = "Registration successful! Redirecting to login...";
                }
                setTimeout(() => {
                    window.location.href = "login.html";
                }, 1200);
            } else {
                if (msgEl) {
                    msgEl.style.color = "#dc2626";
                    msgEl.textContent = res.data.error || res.data.detail || "Registration failed.";
                }
            }
        } catch (error) {
            if (msgEl) {
                msgEl.style.color = "#dc2626";
                msgEl.textContent = "Server connection failed.";
            }
        }
    });
}