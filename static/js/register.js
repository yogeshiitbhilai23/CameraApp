// register.js
const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const captureBtn = document.getElementById("capture-btn");
const retryBtn = document.getElementById("retry-btn");
const registerBtn = document.getElementById("register-btn");
const registrationForm = document.getElementById("registration-form");
const previewContainer = document.getElementById("preview-container");
const previewImg = document.getElementById("preview");
const previewStatus = document.getElementById("preview-status");
let capturedImage = null;

document.addEventListener('DOMContentLoaded', async () => {
    try {
        await initWebcam(video);
    } catch (error) {
        setStatus(error, true);
    }
});

captureBtn.addEventListener("click", () => {
    capturedImage = captureFrame(video, canvas);
    previewImg.src = capturedImage;
    previewContainer.style.display = 'block';
    captureBtn.disabled = true;
    retryBtn.style.display = 'inline-block';
    registerBtn.disabled = false;
    previewStatus.textContent = "Review your photo. Click Register if face is clear.";
});

retryBtn.addEventListener("click", () => {
    previewContainer.style.display = 'none';
    captureBtn.disabled = false;
    retryBtn.style.display = 'none';
    registerBtn.disabled = true;
    capturedImage = null;
    previewStatus.textContent = "";
    setStatus("Ready to capture again.");
});

registrationForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    if (!capturedImage) {
        setStatus("Please capture an image first", true);
        return;
    }

    const userId = document.getElementById("user-id").value;
    const userName = document.getElementById("user-name").value;

    if (!userId) {
        setStatus("Please enter a User ID", true);
        return;
    }

    setStatus("Registering user...");

    try {
        const response = await fetch("/register_user", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                image: capturedImage,
                user_id: userId,
                user_info: {
                    name: userName,
                    registered_at: new Date().toISOString()
                }
            }),
        });

        const data = await response.json();

        if (data.status === "success") {
            setStatus(`User ${userId} registered successfully!`);
            // Reset form
            registrationForm.reset();
            capturedImage = null;
            previewContainer.style.display = 'none';
            captureBtn.disabled = false;
            retryBtn.style.display = 'none';
            registerBtn.disabled = true;
        } else {
            setStatus("Error: " + data.message, true);
            // Keep preview visible for retry
            previewStatus.textContent = "Error: " + data.message + ". Please retry.";
            registerBtn.disabled = false;
        }
    } catch (err) {
        console.error(err);
        setStatus("Registration failed", true);
        previewStatus.textContent = "Registration failed. Please try again.";
    }
});