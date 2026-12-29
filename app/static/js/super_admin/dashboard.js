const {
    notify,
    apiRequest,
    verifyIdentity,
    logout,
    addCell,
    addStatusCell,
    showEmptyTable,
    handleForm
} = Dashboard;

const BASE = "/super-admin";

const dashboardContent = document.getElementById(
    "dashboardContent"
);

let currentUser = null;


// LOAD DASHBOARD STATISTICS

function renderStatistics(stats) {

    Object.entries(stats).forEach(([key, value]) => {

        const element = document.getElementById(key);

        if (element) {
            element.textContent = value;
        }
    });
}


// STATUS UPDATE BUTTON

function addStatusAction(row, item, path, name) {

    const cell = row.insertCell();

    const button = document.createElement("button");

    button.className = "action-btn view-btn";

    button.textContent = item.is_active
        ? "Deactivate"
        : "Activate";

    button.addEventListener("click", async () => {

        if (!confirm(`Change status of ${name}?`)) {
            return;
        }

        button.disabled = true;

        try {

            await apiRequest(path, {

                method: "PATCH",

                body: JSON.stringify({
                    is_active: !item.is_active
                })
            });

            await refreshAfterChange(
                "Status updated successfully."
            );

        } catch (error) {

            notify(error.message, "error");

        } finally {

            button.disabled = false;
        }
    });

    cell.appendChild(button);
}


// RENDER REGISTERED BUSINESSES

function renderTenants(tenants) {

    const table = document.getElementById("tenantsTable");

    const select = document.getElementById("tenantSelect");

    table.replaceChildren();

    select.replaceChildren(
        new Option("Select Business", "")
    );

    if (tenants.length === 0) {

        showEmptyTable(table, 5, "No businesses found.");

        return;
    }

    tenants.forEach(tenant => {

        const row = table.insertRow();

        addCell(row, tenant.id);
        addCell(row, tenant.name);
        addCell(row, tenant.slug);

        addStatusCell(row, tenant.is_active);

        addStatusAction(
            row,
            tenant,
            `${BASE}/tenants/${tenant.id}/status`,
            tenant.name
        );

        // Allow administrator creation for active tenants

        if (tenant.is_active) {

            select.add(
                new Option(tenant.name, tenant.id)
            );
        }
    });
}


// RENDER PLATFORM USERS

function renderUsers(users) {

    const table = document.getElementById("usersTable");

    table.replaceChildren();

    if (users.length === 0) {

        showEmptyTable(table, 7, "No users found.");

        return;
    }

    users.forEach(user => {

        const row = table.insertRow();

        addCell(row, user.id);
        addCell(row, user.full_name);
        addCell(row, user.email);
        addCell(row, user.role);
        addCell(row, user.tenant_id);

        addStatusCell(row, user.is_active);

        // Prevent changing own account status

        if (user.id !== currentUser.id) {

            addStatusAction(
                row,
                user,
                `${BASE}/users/${user.id}/status`,
                user.full_name
            );

        } else {

            addCell(row, "Current user");
        }
    });
}


// LOAD COMPLETE DASHBOARD

async function loadDashboard() {

    currentUser = await verifyIdentity(dashboardContent);

    const [stats, tenants, users] = await Promise.all([

        apiRequest(`${BASE}/dashboard`),

        apiRequest(`${BASE}/tenants`),

        apiRequest(`${BASE}/users`)
    ]);

    renderStatistics(stats);
    renderTenants(tenants);
    renderUsers(users);

    dashboardContent.hidden = false;
}


// REFRESH AFTER SUCCESSFUL CHANGE

async function refreshAfterChange(message) {

    try {

        await loadDashboard();

        notify(message);

    } catch (error) {

        notify(
            `${message} Dashboard refresh failed. Please refresh.`,
            "error"
        );
    }
}


// CREATE NEW BUSINESS

handleForm("tenantForm", async (form) => {

    const values = new FormData(form);

    await apiRequest(`${BASE}/tenants`, {

        method: "POST",

        body: JSON.stringify({

            name: values.get("name").trim(),

            slug: values.get("slug").trim().toLowerCase(),

            support_email:
                values.get("support_email").trim() || null
        })
    });

    form.reset();

    await refreshAfterChange(
        "Business created successfully."
    );
});


// CREATE BUSINESS ADMIN

handleForm("adminForm", async (form) => {

    const values = new FormData(form);

    const tenantId = values.get("tenant_id");

    await apiRequest(`${BASE}/tenants/${tenantId}/admins`, {

        method: "POST",

        body: JSON.stringify({

            full_name: values.get("full_name").trim(),

            email: values.get("email").trim(),

            password: values.get("password")
        })
    });

    form.reset();

    await refreshAfterChange(
        "Business Admin created successfully."
    );
});


// REFRESH DASHBOARD

document.getElementById("refreshDashboard")
    .addEventListener("click", async () => {

        try {

            await loadDashboard();

            notify("Dashboard refreshed.");

        } catch (error) {

            notify(error.message, "error");
        }
    });


// LOGOUT

document.getElementById("logoutButton")
    .addEventListener("click", async () => {

        try {

            await logout();

        } catch (error) {

            notify(error.message, "error");
        }
    });


// INITIALIZE DASHBOARD

loadDashboard().catch(error => {

    notify(error.message, "error");
});