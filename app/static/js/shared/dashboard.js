const Dashboard = (() => {
    const API_BASE = "/api/v1";
    // DISPLAY NOTIFICATION
    function notify(message, type = "success") {
        const element = document.getElementById("notification");
        element.textContent = message;
        element.className = `notification ${type}`;
    }
    // SEND AUTHENTICATED API REQUEST
    async function apiRequest(path, options = {}) {
        const token = sessionStorage.getItem("access_token");
        if (!token) {
            window.location.replace("/login");
            throw new Error("Authentication required");
        }
        const headers = new Headers(options.headers || {});
        headers.set("Authorization", `Bearer ${token}`);
        if (typeof options.body === "string") {
            headers.set("Content-Type", "application/json");
        }
        const response = await fetch(`${API_BASE}${path}`, {
            ...options,
            headers: headers,
            credentials: "same-origin",
            cache: "no-store"
        });
        if (response.status === 401) {
            sessionStorage.removeItem("access_token");
            window.location.replace("/login");
            throw new Error("Session expired");
        }
        const data = await response.json().catch(() => null);
        if (!response.ok) {
            throw new Error(
                typeof data?.detail === "string"
                    ? data.detail
                    : data?.detail?.[0]?.msg || "Request failed"
            );
        }
        return data;
    }
    // VERIFY BROWSER TOKEN AND WEB USER
    async function verifyIdentity(element) {
        const user = await apiRequest("/auth/me");
        if (
            user.id !== Number(element.dataset.userId) ||
            user.role !== element.dataset.role
        ) {
            sessionStorage.removeItem("access_token");
            window.location.replace("/login");
            throw new Error("Session identity mismatch");
        }
        return user;
    }
    // LOGOUT
    async function logout() {
        const response = await fetch("/web/session", {
            method: "DELETE",
            credentials: "same-origin"
        });
        if (!response.ok) {
            throw new Error("Logout failed. Please try again.");
        }
        sessionStorage.removeItem("access_token");
        window.location.replace("/login");
    }
    // TABLE CELL
    function addCell(row, value) {
        const cell = row.insertCell();
        cell.textContent = value ?? "-";
        return cell;
    }
    // STATUS BADGE
    function addStatusCell(row, isActive) {
        const cell = row.insertCell();
        const badge = document.createElement("span");
        badge.className = isActive
            ? "status-badge status-active"
            : "status-badge status-inactive";
        badge.textContent = isActive
            ? "Active"
            : "Inactive";
        cell.appendChild(badge);
    }
    // EMPTY TABLE
    function showEmptyTable(table, columns, message) {
        const row = table.insertRow();
        const cell = row.insertCell();
        cell.colSpan = columns;
        cell.className = "empty-state";
        cell.textContent = message;
    }
    // FORM SUBMISSION HANDLER
    function handleForm(formId, handler) {
        const form = document.getElementById(formId);
        form.addEventListener("submit", async (event) => {
            event.preventDefault();
            const button = form.querySelector(
                'button[type="submit"]'
            );
            button.disabled = true;
            try {
                await handler(form);
            } catch (error) {
                notify(error.message, "error");
            } finally {
                button.disabled = false;
            }
        });
    }
    return {
        notify,
        apiRequest,
        verifyIdentity,
        logout,
        addCell,
        addStatusCell,
        showEmptyTable,
        handleForm
    };
})();
