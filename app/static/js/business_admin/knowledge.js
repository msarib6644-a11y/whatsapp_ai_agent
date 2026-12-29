(() => {
    const BASE = "/business-admin/knowledge-sources";
    const el = id => document.getElementById(id);
    let ready = false;
    // 1. AUTHENTICATION CHECK
    function requireReady() {
        if (!ready) {
            throw new Error("Please wait for authentication.");
        }
    }
    // 2. BUTTON HANDLER
    function onClick(button, action) {
        button.addEventListener("click", async () => {
            button.disabled = true;
            try {
                await action();
            } catch (error) {
                Dashboard.notify(error.message, "error");
            } finally {
                button.disabled = false;
            }
        });
    }
    function actionButton(label, className, action) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "action-btn " + className;
        button.textContent = label;
        onClick(button, action);
        return button;
    }
    // 3. LOAD KNOWLEDGE SOURCES
    async function loadSources() {
        requireReady();
        const table = el("sourcesTableBody");
        table.replaceChildren();
        try {
            const sources = await Dashboard.apiRequest(BASE);
            el("totalSources").textContent = sources.length;
            el("totalDocuments").textContent =
                sources.filter(
                    s => s.source_type === "document"
                ).length;
            el("totalFaqs").textContent =
                sources.filter(
                    s => s.source_type === "faq"
                ).length;
            el("totalWebsites").textContent =
                sources.filter(
                    s => s.source_type === "website"
                ).length;
            table.replaceChildren();
            if (!sources.length) {
                Dashboard.showEmptyTable(
                    table,
                    7,
                    "No knowledge sources found."
                );
                return;
            }
            for (const source of sources) {
                const row = table.insertRow();
                Dashboard.addCell(row, source.id);
                Dashboard.addCell(row, source.title);
                Dashboard.addCell(row, source.source_type);
                Dashboard.addCell(
                    row,
                    source.original_filename ||
                    source.source_url ||
                    "-"
                );
                Dashboard.addStatusCell(
                    row,
                    source.is_active
                );
                Dashboard.addCell(
                    row,
                    new Date(
                        source.created_at
                    ).toLocaleDateString()
                );
                const actions = document.createElement("div");
                actions.className = "action-buttons";
                actions.append(
                    actionButton(
                        "View",
                        "view-btn",
                        () => viewSource(source.id)
                    ),
                    actionButton(
                        "Delete",
                        "delete-btn",
                        () => deleteSource(source.id)
                    )
                );
                row.insertCell().appendChild(actions);
            }
        } catch (error) {
            table.replaceChildren();
            for (const id of [
                "totalSources",
                "totalDocuments",
                "totalFaqs",
                "totalWebsites"
            ]) {
                el(id).textContent = "-";
            }
            Dashboard.showEmptyTable(
                table,
                7,
                "Unable to load knowledge sources."
            );
            Dashboard.notify(error.message, "error");
        }
    }
    // 4. SHARED CREATE SOURCE FUNCTION
    async function saveSource(form, path, body, message) {
        requireReady();
        await Dashboard.apiRequest(BASE + path, {
            method: "POST",
            body
        });
        form.reset();
        Dashboard.notify(message);
        await loadSources();
    }
    // 5. UPLOAD DOCUMENT
    Dashboard.handleForm("documentForm", async form => {
        requireReady();
        const data = new FormData(form);
        const file = data.get("file");
        if (!file || !file.name || !file.size) {
            throw new Error(
                "Please select a non-empty document."
            );
        }
        if (file.size > 10 * 1024 * 1024) {
            throw new Error(
                "Maximum file size is 10 MB."
            );
        }
        await saveSource(
            form,
            "/documents",
            data,
            "Document uploaded successfully."
        );
    });
    // 6. CREATE FAQ
    Dashboard.handleForm("faqForm", async form => {
        const data = new FormData(form);
        await saveSource(
            form,
            "/faqs",
            JSON.stringify({
                question: data.get("question").trim(),
                answer: data.get("answer").trim()
            }),
            "FAQ created successfully."
        );
    });
    // 7. REGISTER WEBSITE
    Dashboard.handleForm("websiteForm", async form => {
        const data = new FormData(form);
        await saveSource(
            form,
            "/websites",
            JSON.stringify({
                title: data.get("title").trim(),
                url: data.get("url").trim()
            }),
            "Website registered successfully."
        );
    });
    // 8. VIEW KNOWLEDGE SOURCE
    async function viewSource(id) {
        requireReady();
        const source = await Dashboard.apiRequest(
            BASE + "/" + id
        );
        const details = el("sourceDetails");
        details.replaceChildren();
        const fields = [
            ["Title", source.title],
            ["Type", source.source_type],
            ["File", source.original_filename || "-"],
            ["Website", source.source_url || "-"],
            ["Status", source.is_active ? "Active" : "Inactive"]
        ];
        for (const [label, value] of fields) {
            const line = document.createElement("p");
            line.textContent = label + ": " + value;
            details.appendChild(line);
        }
        const heading = document.createElement("h3");
        heading.textContent = "Source Content";
        const content = document.createElement("div");
        content.className = "detail-content";
        content.textContent = source.content_text;
        details.append(heading, content);
        el("sourceModal").classList.add("show");
    }
    // 9. DELETE KNOWLEDGE SOURCE
    async function deleteSource(id) {
        requireReady();
        if (!window.confirm("Delete this knowledge source?")) {
            return;
        }
        const result = await Dashboard.apiRequest(
            BASE + "/" + id,
            {
                method: "DELETE"
            }
        );
        Dashboard.notify(
            result.message,
            result.file_cleanup_pending ? "error" : "success"
        );
        await loadSources();
    }
    // 10. MODAL CONTROLS
    el("closeModal").addEventListener("click", () => {
        el("sourceModal").classList.remove("show");
    });
    el("sourceModal").addEventListener("click", event => {
        if (event.target === el("sourceModal")) {
            el("sourceModal").classList.remove("show");
        }
    });
    // 11. REFRESH AND LOGOUT
    onClick(el("refreshButton"), loadSources);
    onClick(el("logoutButton"), Dashboard.logout);
    // 12. INITIALIZE KNOWLEDGE PAGE
    async function initialize() {
        try {
            const user = await Dashboard.verifyIdentity(
                el("knowledgePage")
            );
            el("userName").textContent = user.full_name;
            el("userEmail").textContent = user.email;
            ready = true;
            await loadSources();
        } catch (error) {
            Dashboard.notify(error.message, "error");
        }
    }
    initialize();
})();