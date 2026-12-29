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

const BASE = "/business-admin";

const dashboardContent = document.getElementById(
    "dashboardContent"
);


// 1. RENDER DASHBOARD STATISTICS

function renderStatistics(stats) {

    document.getElementById("total_agents").textContent =
        stats.total_agents;

    document.getElementById("active_agents").textContent =
        stats.active_agents;

    document.getElementById("inactive_agents").textContent =
        stats.inactive_agents;
}


// 2. RENDER BUSINESS PROFILE

function renderProfile(business) {

    const form = document.getElementById("businessForm");

    form.elements.namedItem("name").value = business.name;

    form.elements.namedItem("support_email").value =
        business.support_email ?? "";

    form.elements.namedItem("phone").value =
        business.phone ?? "";

    form.elements.namedItem("website_url").value =
        business.website_url ?? "";
}


// 3. UPDATE AGENT STATUS

async function updateAgentStatus(agent) {

    const action = agent.is_active
        ? "Deactivate"
        : "Activate";

    if (!confirm(`${action} ${agent.full_name}?`)) {
        return;
    }

    await apiRequest(`${BASE}/agents/${agent.id}/status`, {

        method: "PATCH",

        body: JSON.stringify({
            is_active: !agent.is_active
        })
    });

    await refreshAfterChange("Agent status updated.");
}


// 4. RENDER SUPPORT AGENTS

function renderAgents(agents) {

    const table = document.getElementById("agentsTable");

    table.replaceChildren();

    if (agents.length === 0) {

        showEmptyTable(table, 5, "No support agents found.");

        return;
    }

    agents.forEach(agent => {

        const row = table.insertRow();

        addCell(row, agent.id);
        addCell(row, agent.full_name);
        addCell(row, agent.email);

        addStatusCell(row, agent.is_active);

        const cell = row.insertCell();

        const button = document.createElement("button");

        button.type = "button";
        button.className = "action-btn view-btn";

        button.textContent = agent.is_active
            ? "Deactivate"
            : "Activate";

        button.addEventListener("click", async () => {

            button.disabled = true;

            try {

                await updateAgentStatus(agent);

            } catch (error) {

                notify(error.message, "error");

            } finally {

                button.disabled = false;
            }
        });

        cell.appendChild(button);
    });
}


// 5. LOAD AGENTS AND STATISTICS

async function loadAgents() {

    const [stats, agents] = await Promise.all([

        apiRequest(`${BASE}/dashboard`),

        apiRequest(`${BASE}/agents`)
    ]);

    renderStatistics(stats);
    renderAgents(agents);
}


// 6. LOAD COMPLETE DASHBOARD

async function loadDashboard() {

    await verifyIdentity(dashboardContent);

    const business = await apiRequest(`${BASE}/profile`);

    await loadAgents();

    renderProfile(business);

    dashboardContent.hidden = false;
}


// 7. REFRESH AFTER SUCCESSFUL CHANGE

async function refreshAfterChange(message) {

    try {

        await loadAgents();

        notify(message);

    } catch (error) {

        notify(
            `${message} Dashboard refresh failed. Please refresh.`,
            "error"
        );
    }
}


// 8. UPDATE BUSINESS PROFILE

handleForm("businessForm", async (form) => {

    const values = new FormData(form);

    const business = await apiRequest(`${BASE}/profile`, {

        method: "PATCH",

        body: JSON.stringify({

            name: values.get("name").trim(),

            support_email:
                values.get("support_email").trim() || null,

            phone:
                values.get("phone").trim() || null,

            website_url:
                values.get("website_url").trim() || null
        })
    });

    renderProfile(business);

    notify("Business profile updated successfully.");
});


// 9. CREATE SUPPORT AGENT

handleForm("agentForm", async (form) => {

    const values = new FormData(form);

    await apiRequest(`${BASE}/agents`, {

        method: "POST",

        body: JSON.stringify({

            full_name: values.get("full_name").trim(),

            email: values.get("email").trim(),

            password: values.get("password")
        })
    });

    form.reset();

    await refreshAfterChange("Support agent created successfully.");
});


// 10. REFRESH DASHBOARD

document.getElementById("refreshDashboard")
    .addEventListener("click", async () => {

        try {

            await loadDashboard();

            notify("Dashboard refreshed.");

        } catch (error) {

            notify(error.message, "error");
        }
    });


// 11. LOGOUT

document.getElementById("logoutButton")
    .addEventListener("click", async () => {

        try {

            await logout();

        } catch (error) {

            notify(error.message, "error");
        }
    });


// 12. INITIALIZE DASHBOARD

loadDashboard().catch(error => {

    notify(error.message, "error");
});