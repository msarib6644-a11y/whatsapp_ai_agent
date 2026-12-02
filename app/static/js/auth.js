const API_BASE = "/api/v1";
const loginForm = document.getElementById("loginForm");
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
        const response = await fetch(
            `${API_BASE}/auth/login`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    email: email,
                    password: password
                })
            }
        );

        const data = await response.json();
        if (!response.ok) {
            throw new Error(
                data.detail || "Login failed"
            );
        }
        sessionStorage.setItem(
            "access_token",
            data.access_token
        );
        window.location.href = "/workspace";
    }
    catch (error) {
        message.textContent = error.message;
        message.classList.add("error");
    }
    finally {
        button.disabled = false;
        button.textContent = "Login to Dashboard";
    }
});
