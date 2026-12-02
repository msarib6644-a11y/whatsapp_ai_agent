
const API_BASE = "/api/v1";

const TOKEN = sessionStorage.getItem("access_token");


// ======================================
// AUTHENTICATION CHECK
// ======================================

if (!TOKEN) {

    window.location.href = "/login";

}

const headers = {
    "Authorization": `Bearer ${TOKEN}`
};


async function apiRequest(url, options = {}) {

    const response = await fetch(url, {
        ...options,

        headers: {
            ...headers,
            ...options.headers
        }
    });

    let data = {};

    try {
        data = await response.json();
    }

    catch {
        data = {};
    }

    if (response.status === 401) {

        sessionStorage.removeItem("access_token");

        window.location.href = "/login";

        throw new Error("Session expired");

    }

    if (!response.ok) {

        const detail = data.detail;

        let errorMessage;

        if (typeof detail === "string") {

            errorMessage = detail;

        }

        else if (Array.isArray(detail)) {

            errorMessage = detail
                .map(item => item.msg || "Invalid input")
                .join(", ");

        }

        else {

            errorMessage = "Request failed";

        }

        throw new Error(errorMessage);

    }

    return data;

}


// ======================================
// NOTIFICATIONS
// ======================================

function showNotification(message, type = "success") {

    const notification = document.getElementById(
        "notification"
    );

    notification.textContent = message;

    notification.className = `notification ${type}`;

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });

}


// ======================================
// LOAD USER PROFILE
// ======================================

async function loadUserProfile() {

    try {

        const user = await apiRequest(
            `${API_BASE}/auth/me`
        );

        if (user.role !== "business_admin") {

            throw new Error(
                "This dashboard is only available to business administrators."
            );

        }

        document.getElementById("userName").textContent =
            user.full_name;

        document.getElementById("userEmail").textContent =
            user.email;

    }

    catch (error) {

        showNotification(
            error.message,
            "error"
        );

        sessionStorage.removeItem("access_token");

        setTimeout(() => {
            window.location.href = "/login";
        }, 1500);

    }

}


// ======================================
// LOAD KNOWLEDGE SOURCES
// ======================================

async function loadKnowledgeSources() {

    const tableBody = document.getElementById(
        "sourcesTableBody"
    );

    tableBody.innerHTML = "";

    try {

        const sources = await apiRequest(
            `${API_BASE}/knowledge-sources/`
        );

        // Update statistics

        document.getElementById("totalSources").textContent =
            sources.length;

        document.getElementById("totalDocuments").textContent =
            sources.filter(
                item => item.source_type === "document"
            ).length;

        document.getElementById("totalFaqs").textContent =
            sources.filter(
                item => item.source_type === "faq"
            ).length;

        document.getElementById("totalWebsites").textContent =
            sources.filter(
                item => item.source_type === "website"
            ).length;


        if (sources.length === 0) {

            tableBody.innerHTML = `
                <tr>
                    <td colspan="7" class="empty-state">
                        No knowledge sources found.
                        Start by adding a document, FAQ or website.
                    </td>
                </tr>
            `;

            return;

        }


        sources.forEach(source => {

            const row = document.createElement("tr");

            const createdAt = new Date(
                source.created_at
            ).toLocaleDateString();

            const fileOrUrl =
                source.original_filename ||
                source.source_url ||
                "-";

            const idCell = document.createElement("td");
            idCell.textContent = source.id;

            const titleCell = document.createElement("td");
            titleCell.className = "source-title";
            titleCell.textContent = source.title;

            const typeCell = document.createElement("td");
            const typeBadge = document.createElement("span");
            typeBadge.className = "type-badge";
            typeBadge.textContent = source.source_type;
            typeCell.appendChild(typeBadge);

            const fileCell = document.createElement("td");
            fileCell.textContent = fileOrUrl;

            const statusCell = document.createElement("td");
            const statusBadge = document.createElement("span");

            statusBadge.className = source.is_active
                ? "status-badge status-active"
                : "status-badge status-inactive";

            statusBadge.textContent = source.is_active
                ? "Active"
                : "Inactive";

            statusCell.appendChild(statusBadge);

            const dateCell = document.createElement("td");
            dateCell.textContent = createdAt;

            const actionCell = document.createElement("td");

            const actions = document.createElement("div");
            actions.className = "action-buttons";

            const viewButton = document.createElement("button");
            viewButton.className = "action-btn view-btn";
            viewButton.textContent = "View";

            viewButton.addEventListener("click", () => {
                viewSource(source.id);
            });

            const deleteButton = document.createElement("button");
            deleteButton.className = "action-btn delete-btn";
            deleteButton.textContent = "Delete";

            deleteButton.addEventListener("click", () => {
                deleteSource(source.id);
            });

            actions.append(viewButton, deleteButton);

            actionCell.appendChild(actions);

            row.append(
                idCell,
                titleCell,
                typeCell,
                fileCell,
                statusCell,
                dateCell,
                actionCell
            );

            tableBody.appendChild(row);

        });

    }

    catch (error) {

        tableBody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    Unable to load knowledge sources.
                </td>
            </tr>
        `;

        showNotification(
            error.message,
            "error"
        );

    }

}


// ======================================
// UPLOAD DOCUMENT
// ======================================

const documentForm = document.getElementById(
    "documentForm"
);

documentForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const button = documentForm.querySelector(
        "button[type='submit']"
    );

    const formData = new FormData(documentForm);

    const file = formData.get("file");

    if (!file || !file.name) {

        showNotification(
            "Please select a document.",
            "error"
        );

        return;

    }

    if (file.size > 10 * 1024 * 1024) {

        showNotification(
            "File size must not exceed 10 MB.",
            "error"
        );

        return;

    }

    button.disabled = true;
    button.textContent = "Uploading...";

    try {

        await apiRequest(
            `${API_BASE}/knowledge-sources/documents`,
            {
                method: "POST",
                body: formData
            }
        );

        showNotification(
            "Document uploaded and text extracted successfully."
        );

        documentForm.reset();

        await loadKnowledgeSources();

    }

    catch (error) {

        showNotification(
            error.message,
            "error"
        );

    }

    finally {

        button.disabled = false;
        button.textContent = "Upload Document";

    }

});


// ======================================
// CREATE FAQ
// ======================================

const faqForm = document.getElementById("faqForm");

faqForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const button = faqForm.querySelector(
        "button[type='submit']"
    );

    const formData = new FormData(faqForm);

    const payload = {
        question: formData.get("question").trim(),
        answer: formData.get("answer").trim()
    };

    button.disabled = true;
    button.textContent = "Saving...";

    try {

        await apiRequest(
            `${API_BASE}/knowledge-sources/faqs`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(payload)
            }
        );

        showNotification(
            "FAQ created successfully."
        );

        faqForm.reset();

        await loadKnowledgeSources();

    }

    catch (error) {

        showNotification(
            error.message,
            "error"
        );

    }

    finally {

        button.disabled = false;
        button.textContent = "Save FAQ";

    }

});


// ======================================
// REGISTER WEBSITE
// ======================================

const websiteForm = document.getElementById(
    "websiteForm"
);

websiteForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const button = websiteForm.querySelector(
        "button[type='submit']"
    );

    const formData = new FormData(websiteForm);

    const payload = {
        title: formData.get("title").trim(),
        url: formData.get("url").trim()
    };

    button.disabled = true;
    button.textContent = "Saving...";

    try {

        await apiRequest(
            `${API_BASE}/knowledge-sources/websites`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(payload)
            }
        );

        showNotification(
            "Website registered successfully."
        );

        websiteForm.reset();

        await loadKnowledgeSources();

    }

    catch (error) {

        showNotification(
            error.message,
            "error"
        );

    }

    finally {

        button.disabled = false;
        button.textContent = "Save Website";

    }

});


// ======================================
// VIEW KNOWLEDGE SOURCE
// ======================================

async function viewSource(sourceId) {

    try {

        const source = await apiRequest(
            `${API_BASE}/knowledge-sources/${sourceId}`
        );

        const details = document.getElementById(
            "sourceDetails"
        );

        details.innerHTML = "";

        const fields = [
            ["ID", source.id],
            ["Title", source.title],
            ["Type", source.source_type],
            ["Tenant ID", source.tenant_id],
            ["Created By", source.created_by],
            ["Original Filename", source.original_filename || "-"],
            ["Website URL", source.source_url || "-"],
            ["Status", source.is_active ? "Active" : "Inactive"]
        ];

        fields.forEach(([label, value]) => {

            const paragraph = document.createElement("p");

            const strong = document.createElement("strong");

            strong.textContent = `${label}: `;

            paragraph.append(
                strong,
                document.createTextNode(String(value))
            );

            details.appendChild(paragraph);

        });

        const contentHeading = document.createElement("h3");

        contentHeading.textContent = "Extracted Content";

        const content = document.createElement("div");

        content.className = "detail-content";

        content.textContent = source.content_text;

        details.append(
            contentHeading,
            content
        );

        document.getElementById(
            "sourceModal"
        ).classList.add("show");

    }

    catch (error) {

        showNotification(
            error.message,
            "error"
        );

    }

}


// ======================================
// DELETE KNOWLEDGE SOURCE
// ======================================

async function deleteSource(sourceId) {

    const confirmed = window.confirm(
        "Are you sure you want to delete this knowledge source?"
    );

    if (!confirmed) {
        return;
    }

    try {

        await apiRequest(
            `${API_BASE}/knowledge-sources/${sourceId}`,
            {
                method: "DELETE"
            }
        );

        showNotification(
            "Knowledge source deleted successfully."
        );

        await loadKnowledgeSources();

    }

    catch (error) {

        showNotification(
            error.message,
            "error"
        );

    }

}


// ======================================
// MODAL CONTROLS
// ======================================

document.getElementById(
    "closeModal"
).addEventListener("click", function () {

    document.getElementById(
        "sourceModal"
    ).classList.remove("show");

});


document.getElementById(
    "sourceModal"
).addEventListener("click", function (event) {

    if (event.target === this) {

        this.classList.remove("show");

    }

});


// ======================================
// REFRESH SOURCES
// ======================================

document.getElementById(
    "refreshButton"
).addEventListener("click", loadKnowledgeSources);


// ======================================
// LOGOUT
// ======================================

document.getElementById(
    "logoutButton"
).addEventListener("click", function () {

    sessionStorage.removeItem("access_token");

    window.location.href = "/login";

});


// ======================================
// INITIALIZE DASHBOARD
// ======================================

async function initializeDashboard() {

    await loadUserProfile();

    if (sessionStorage.getItem("access_token")) {

        await loadKnowledgeSources();

    }

}

initializeDashboard();
