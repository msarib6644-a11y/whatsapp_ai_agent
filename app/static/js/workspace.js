const API_BASE = "/api/v1";
const TOKEN = sessionStorage.getItem("access_token");
let currentUser = null;

// AUTHENTICATION AND LOGOUT

function logout() {

    sessionStorage.removeItem("access_token");

    window.location.replace("/login");
}

document.getElementById("logoutButton")
    .addEventListener("click", logout);

// COMMON API REQUEST FUNCTION

async function apiRequest(endpoint, options = {}) {

    if (!TOKEN) {
        logout();
        throw new Error("Please log in first.");
    }

    const response = await fetch(
        `${API_BASE}${endpoint}`,
        {
            ...options,

            headers: {
                "Authorization": `Bearer ${TOKEN}`,
                "Content-Type": "application/json",
                ...options.headers
            }
        }
    );

    const data = await response.json().catch(() => ({}));

    if (response.status === 401) {

        logout();

        throw new Error("Session expired. Please log in again.");
    }

    if (!response.ok) {

        let message = "Request failed";

        if (typeof data.detail === "string") {
            message = data.detail;
        }

        else if (Array.isArray(data.detail)) {

            message = data.detail.map(
                item => item.msg || "Invalid input"
            ).join(", ");
        }

        throw new Error(message);
    }

    return data;
}

// NOTIFICATIONS

function notify(message, type = "success") {

    const notification =
        document.getElementById("notification");

    notification.textContent = message;

    notification.className =
        `notification ${type}`;

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}

// TABLE HELPER FUNCTIONS

function addCell(row, value) {

    const cell = document.createElement("td");

    cell.textContent = value ?? "-";

    row.appendChild(cell);

    return cell;
}


function addStatusCell(row, active) {

    const cell = document.createElement("td");

    const badge = document.createElement("span");

    badge.className = active
        ? "status-badge status-active"
        : "status-badge status-inactive";

    badge.textContent = active
        ? "Active"
        : "Inactive";

    cell.appendChild(badge);

    row.appendChild(cell);
}

// FORM SUBMISSION HELPER

function handleForm(formId, handler) {

    const form = document.getElementById(formId);

    form.addEventListener("submit", async (event) => {

        event.preventDefault();

        const button = form.querySelector(
            "button[type='submit']"
        );

        button.disabled = true;

        const originalText = button.textContent;

        button.textContent = "Processing...";

        try {

            await handler(form);

        } catch (error) {

            notify(error.message, "error");

        } finally {

            button.disabled = false;

            button.textContent = originalText;
        }

    });
}

// LOAD ALL TENANTS

async function loadTenants() {

    const tenants = await apiRequest("/admin/tenants");

    const table = document.getElementById("tenantsTable");

    const select = document.getElementById("tenantSelect");

    const previousSelection = select.value;

    table.replaceChildren();
    select.replaceChildren();

    const placeholder = new Option(
        "Select a business", ""
    );

    placeholder.disabled = true;
    placeholder.selected = true;

    select.appendChild(placeholder);

    tenants.forEach(tenant => {

        if (tenant.is_active) {

            const option = new Option(
                `${tenant.name} (ID: ${tenant.id})`,
                tenant.id
            );

            select.appendChild(option);
        }

        const row = document.createElement("tr");

        addCell(row, tenant.id);
        addCell(row, tenant.name);
        addCell(row, tenant.slug);
        addStatusCell(row, tenant.is_active);

        const action = document.createElement("td");

        const button = document.createElement("button");

        button.className = "action-btn view-btn";

        button.textContent = tenant.is_active
            ? "Deactivate"
            : "Activate";

        button.addEventListener("click", async () => {

            if (!confirm(
                `Change status of ${tenant.name}?`
            )) {
                return;
            }

            button.disabled = true;

            try {

                await apiRequest(
                    `/admin/tenants/${tenant.id}/status`,
                    {
                        method: "PATCH",
                        body: JSON.stringify({
                            is_active: !tenant.is_active
                        })
                    }
                );

                await loadTenants();

                notify("Business status updated.");

            } catch (error) {

                notify(error.message, "error");

            } finally {

                button.disabled = false;
            }

        });

        action.appendChild(button);

        row.appendChild(action);

        table.appendChild(row);

    });

    if ([...select.options].some(
        option => option.value === previousSelection
    )) {

        select.value = previousSelection;
    }
}

// CREATE TENANT

handleForm("tenantForm", async (form) => {

    const values = new FormData(form);

    const payload = {

        name: values.get("name").trim(),

        slug: values.get("slug").trim(),

        support_email:
            values.get("support_email").trim() || null
    };

    await apiRequest("/admin/tenants", {

        method: "POST",

        body: JSON.stringify(payload)
    });

    form.reset();

    await loadTenants();

    notify("Business created successfully.");
});

// CREATE BUSINESS ADMIN

handleForm("adminForm", async (form) => {

    const values = new FormData(form);

    const tenantId = values.get("tenant_id");

    if (!tenantId) {
        throw new Error("Please select a business.");
    }

    const payload = {

        full_name: values.get("full_name").trim(),

        email: values.get("email").trim(),

        password: values.get("password")
    };

    await apiRequest(
        `/admin/tenants/${tenantId}/admins`,
        {
            method: "POST",

            body: JSON.stringify(payload)
        }
    );

    form.reset();

    await loadUsers();

    notify("Business administrator created successfully.");
});

// LOAD BUSINESS PROFILE


async function loadBusinessProfile() {

    const business = await apiRequest("/businesses/me");

    const form = document.getElementById("businessForm");

    form.elements.namedItem("name").value =
        business.name;

    form.elements.namedItem("support_email").value =
        business.support_email || "";

    form.elements.namedItem("phone").value =
        business.phone || "";

    form.elements.namedItem("website_url").value =
        business.website_url || "";
}

// UPDATE BUSINESS PROFILE

handleForm("businessForm", async (form) => {

    const values = new FormData(form);

    const payload = {

        name: values.get("name").trim(),

        support_email:
            values.get("support_email").trim() || null,

        phone:
            values.get("phone").trim() || null,

        website_url:
            values.get("website_url").trim() || null
    };

    await apiRequest("/businesses/me", {

        method: "PATCH",

        body: JSON.stringify(payload)
    });

    await loadBusinessProfile();

    notify("Business profile updated successfully.");
});

// CREATE SUPPORT AGENT

handleForm("agentForm", async (form) => {

    const values = new FormData(form);

    const payload = {

        full_name: values.get("full_name").trim(),

        email: values.get("email").trim(),

        password: values.get("password")
    };

    await apiRequest("/admin/users/agents", {

        method: "POST",

        body: JSON.stringify(payload)
    });

    form.reset();

    await loadUsers();

    notify("Support agent created successfully.");
});


// LOAD USERS


async function loadUsers() {

    const users = await apiRequest("/admin/users");

    const table = document.getElementById("usersTable");

    table.replaceChildren();

    users.forEach(user => {

        const row = document.createElement("tr");

        addCell(row, user.id);
        addCell(row, user.full_name);
        addCell(row, user.email);
        addCell(row, user.role);
        addCell(row, user.tenant_id);
        addStatusCell(row, user.is_active);

        const action = document.createElement("td");

        const canManage =

            (
                currentUser.role === "platform_admin" &&
                currentUser.id !== user.id
            )

            ||

            (
                currentUser.role === "business_admin" &&
                user.role === "agent" &&
                user.tenant_id === currentUser.tenant_id
            );

        if (canManage) {

            const button = document.createElement("button");

            button.className = "action-btn view-btn";

            button.textContent = user.is_active
                ? "Deactivate"
                : "Activate";

            button.addEventListener("click", async () => {

                if (!confirm(
                    `Change status of ${user.full_name}?`
                )) {
                    return;
                }

                button.disabled = true;

                try {

                    await apiRequest(
                        `/admin/users/${user.id}/status`,
                        {
                            method: "PATCH",

                            body: JSON.stringify({
                                is_active: !user.is_active
                            })
                        }
                    );

                    await loadUsers();

                    notify("User status updated.");

                } catch (error) {

                    notify(error.message, "error");

                } finally {

                    button.disabled = false;
                }

            });

            action.appendChild(button);

        } else {

            action.textContent = "-";
        }

        row.appendChild(action);

        table.appendChild(row);

    });
}



// REFRESH BUTTONS

document.getElementById("refreshTenants")
    .addEventListener("click", async () => {

        try {
            await loadTenants();
        } catch (error) {
            notify(error.message, "error");
        }

    });


document.getElementById("refreshUsers")
    .addEventListener("click", async () => {

        try {
            await loadUsers();
        } catch (error) {
            notify(error.message, "error");
        }

    });


// INITIALIZE WORKSPACE BY USER ROLE


async function initializeWorkspace() {

    if (!TOKEN) {
        logout();
        return;
    }

    try {

        currentUser = await apiRequest("/auth/me");

        document.getElementById("welcomeText").textContent =

            `Welcome, ${currentUser.full_name} | ${currentUser.role}`;

        if (currentUser.role === "platform_admin") {

            await loadTenants();

            await loadUsers();

            document.getElementById(
                "platformWorkspace"
            ).hidden = false;

            document.getElementById(
                "usersWorkspace"
            ).hidden = false;

        }

        else if (currentUser.role === "business_admin") {

            await loadBusinessProfile();

            await loadUsers();

            document.getElementById(
                "businessWorkspace"
            ).hidden = false;

            document.getElementById(
                "usersWorkspace"
            ).hidden = false;

        }

        else if (currentUser.role === "agent") {

            document.getElementById(
                "agentWorkspace"
            ).hidden = false;

        }

        else {

            logout();
        }

    } catch (error) {

        notify(error.message, "error");
    }
}
initializeWorkspace();
