// common.js
// Initialize webcam
function initWebcam(videoElement) {
    return new Promise((resolve, reject) => {
        if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
            navigator.mediaDevices
                .getUserMedia({ video: true })
                .then((stream) => {
                    videoElement.srcObject = stream;
                    resolve();
                })
                .catch((err) => {
                    console.error("Error accessing camera: ", err);
                    reject("Camera access denied/unavailable");
                });
        } else {
            reject("getUserMedia not supported in this browser");
        }
    });
}

// Capture frame from video
// Improved capture frame function
function captureFrame(videoElement, canvasElement) {
    const context = canvasElement.getContext('2d');

    // Set canvas dimensions to match video
    canvasElement.width = videoElement.videoWidth;
    canvasElement.height = videoElement.videoHeight;

    // Draw video frame
    context.drawImage(videoElement, 0, 0, canvasElement.width, canvasElement.height);

    // Return as JPEG to avoid alpha channel issues
    return canvasElement.toDataURL('image/jpeg', 0.92);
}

// Set status message
function setStatus(message, isError = false) {
    const statusEl = document.getElementById('status');
    if (statusEl) {
        statusEl.textContent = message;
        statusEl.className = isError ? 'status error' : 'status ok';
    }
}