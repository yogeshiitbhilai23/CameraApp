// static/js/verify.js

document.addEventListener("DOMContentLoaded", async function () {
    const video = document.getElementById("video");
    const canvas = document.getElementById("canvas");
    const captureBtn = document.getElementById("capture-btn");
    const verifyBtn = document.getElementById("verify-btn");
    const retryBtn = document.getElementById("retry-btn");
    const previewContainer = document.getElementById("preview-container");
    const previewImg = document.getElementById("preview");
    const statusEl = document.getElementById("status");
    const resultsEl = document.getElementById("results");

    let capturedImage = null;

    // Start webcam
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = stream;
    } catch (error) {
        setStatus("Error accessing camera: " + error.message, true);
    }

    // Capture button
    captureBtn.addEventListener("click", () => {
        const context = canvas.getContext("2d");
        context.drawImage(video, 0, 0, canvas.width, canvas.height);

        capturedImage = canvas.toDataURL("image/png");

        previewImg.src = capturedImage;
        previewContainer.style.display = "block";
        verifyBtn.disabled = false;
        retryBtn.style.display = "inline-block";

        setStatus("Image captured. Click Verify Identity to continue.");
    });

    // Retry button
    retryBtn.addEventListener("click", () => {
        previewContainer.style.display = "none";
        verifyBtn.disabled = true;
        retryBtn.style.display = "none";
        capturedImage = null;
        setStatus("Please capture a new image.");
    });

    // Verify button
    verifyBtn.addEventListener("click", async () => {
        if (!capturedImage) {
            setStatus("Please capture an image first", true);
            return;
        }

        setStatus("Verifying...");

        try {
            const response = await fetch("/verify_user", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ image: capturedImage }),
            });

            const data = await response.json();

            if (data.status === "success") {
                displayResults(data.matches);
                setStatus(`Found ${data.matches.length} matching user(s)`);
            } else {
                setStatus("Verification failed: " + data.message, true);
            }
        } catch (err) {
            console.error(err);
            setStatus("Verification failed: " + err.message, true);
        }
    });

    // Helper: Update status
    function setStatus(message, isError = false) {
        statusEl.textContent = message;
        statusEl.style.color = isError ? "red" : "green";
    }

    // Helper: Display results
    function displayResults(matches) {
        resultsEl.innerHTML = "";

        if (!matches || matches.length === 0) {
            setStatus("No matching users found");
            return;
        }

        matches.forEach(user => {
            const userCard = document.createElement("div");
            userCard.className = "user-card";

            const confidence = (1 - user.distance) * 100;
            userCard.innerHTML = `
                <h3>${user.user_info.name || user.user_id}
                    <span class="match-badge">${confidence.toFixed(1)}% match</span>
                </h3>
                <p><strong>User ID:</strong> ${user.user_id}</p>
                ${user.user_info.registered_at ?
                    `<p><strong>Registered:</strong> ${new Date(user.user_info.registered_at).toLocaleDateString()}</p>` : ''}
                <img src="/images/${user.user_info.image_path}" alt="User photo" width="200">
            `;

            resultsEl.appendChild(userCard);
        });
    }
});
