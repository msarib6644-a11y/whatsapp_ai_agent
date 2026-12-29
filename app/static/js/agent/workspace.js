(() => {
    const el = id => document.getElementById(id);
    // 1. LOAD AUTHENTICATED AGENT PROFILE
    async function initialize() {
        try {
            const user = await Dashboard.verifyIdentity(
                el("agentWorkspace")
            );
            el("userName").textContent = user.full_name;
            el("userEmail").textContent = user.email;
            el("agentName").textContent = user.full_name;
            el("agentEmail").textContent = user.email;
            el("agentTenant").textContent = user.tenant_id;
            el("agentStatus").textContent =
                user.is_active ? "Active" : "Inactive";
        } catch (error) {
            Dashboard.notify(error.message, "error");
        }
    }
    // 2. LOGOUT
    el("logoutButton").addEventListener("click", async () => {
        const button = el("logoutButton");
        button.disabled = true;
        try {
            await Dashboard.logout();
        } catch (error) {
            Dashboard.notify(error.message, "error");
            button.disabled = false;
        }
    });
    // 3. INITIALIZE WORKSPACE
    initialize();
})();