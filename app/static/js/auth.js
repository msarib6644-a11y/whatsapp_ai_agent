const API_BASE = "/api/v1";
const loginForm = document.getElementById("loginForm");
const DASHBOARD_PATHS = new Set([
    "/super-admin",
    "/business-admin",
    "/agent"
]);
// HANDLE API RESPONSE
async function readResponse(response, fallback) {
    const data = await response.json().catch(() => null);
    if (response.status >= 500) {
        throw new Error(
            "Server temporarily unavailable. Please try again."
        );
    }
    if (!response.ok) {
        throw new Error(
            typeof data?.detail === "string"
                ? data.detail
                : fallback
        );
    }
    if (!data || typeof data !== "object") {
        throw new Error(
            "Invalid server response. Please try again."
        );
    }
    return data;
}
// CLEAR PREVIOUS WEB SESSION
async function clearWebSession() {
    sessionStorage.removeItem("access_token");
    const response = await fetch("/web/session", {
        method: "DELETE",
        credentials: "same-origin"
    });
    if (!response.ok) {
        throw new Error("Unable to clear previous session");
    }
}
// HANDLE LOGIN
loginForm.addEventListener("submit", async function (event) {
    event.preventDefault();
    const button = document.getElementById("loginButton");
    const message = document.getElementById("loginMessage");
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    button.disabled = true;
    button.textContent = "Signing in...";
    message.textContent = "";
    message.className = "message";
    try {
        // 1. Clear previous authentication session
        await clearWebSession();
        // 2. Authenticate user
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                email: email,
                password: password
            })
        });
        const data = await response.json();
            response,
            "Login failed. Check your details."

            );
        }
        const token = data.access_token;
        if (typeof token !== "string" || !token) {
            throw new Error("Authentication token is missing");
        }
        // 3. Create secure web session
        const sessionResponse = await fetch("/web/session", {
            method: "POST",
            credentials: "same-origin",
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });
        const sessionData = await readResponse(
            sessionResponse,
            "Unable to create web session."
        );
        }
        // 4. Validate dashboard URL
        if (!DASHBOARD_PATHS.has(sessionData.redirect_url)) {
            throw new Error("Invalid dashboard destination");
        }
        // 5. Store token for existing API requests
        sessionStorage.setItem("access_token", token);
        // 6. Redirect to role-specific dashboard
        window.location.replace(sessionData.redirect_url);
    }
    catch (error) {
        message.textContent = error.message;
        message.classList.add("error");
        try {
            await clearWebSession();
        }
        catch {
            message.textContent += ". Unable to clear web session.";
        }
    }
    finally {
        button.disabled = false;
        button.textContent = "Login to Dashboard";
    }
});
