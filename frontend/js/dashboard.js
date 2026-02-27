/**
 * Smart Surveillance System - Dashboard JavaScript
 * Handles video and audio detection controls and status display
 */

document.addEventListener("DOMContentLoaded", () => {
    // DOM Elements
    const startVideoBtn = document.getElementById("startVideoBtn");
    const stopVideoBtn = document.getElementById("stopVideoBtn");
    const startAudioBtn = document.getElementById("startAudioBtn");
    const stopAudioBtn = document.getElementById("stopAudioBtn");

    const videoStatus = document.getElementById("videoStatus");
    const audioStatus = document.getElementById("audioStatus");

    const videoIndicator = document.getElementById("videoIndicator");
    const audioIndicator = document.getElementById("audioIndicator");

    /**
     * Send control request to API
     */
    async function postControl(url, enable) {
        const res = await fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ enable })
        });
        if (!res.ok) throw new Error("Control failed");
        return res.json();
    }

    /**
     * Update status indicator
     */
    function setIndicator(indicator, running, isStarting = false, isStopping = false) {
        indicator.classList.remove("on", "off", "warning");
        
        if (isStarting || isStopping) {
            indicator.classList.add("warning");
            indicator.style.animation = "pulse-warning 1s infinite";
        } else if (running) {
            indicator.classList.add("on");
            indicator.style.animation = "pulse-success 2s infinite";
        } else {
            indicator.classList.add("off");
            indicator.style.animation = "none";
        }
    }

    /**
     * Update status text with spinner
     */
    function setStatusText(element, text, isLoading = false) {
        const spinner = element.querySelector(".spinner");
        const textSpan = element.querySelector("span:last-child");
        
        if (spinner) {
            spinner.style.display = isLoading ? "inline-block" : "none";
        }
        if (textSpan) {
            textSpan.textContent = text;
        }
        
        // Update status class
        element.classList.remove("active", "inactive", "pending");
        if (isLoading) {
            element.classList.add("pending");
        } else if (text.toLowerCase().includes("running") || text.toLowerCase().includes("active")) {
            element.classList.add("active");
        } else if (text.toLowerCase().includes("error")) {
            element.classList.add("inactive");
        }
    }

    /**
     * Fetch current system status
     */
    async function fetchStatus() {
        try {
            const res = await fetch("/api/status");
            if (!res.ok) throw new Error();
            const data = await res.json();

            // Update video status
            setStatusText(videoStatus, data.video ? "Running" : "Stopped");
            setIndicator(videoIndicator, data.video);

            // Update audio status
            setStatusText(audioStatus, data.audio ? "Running" : "Stopped");
            setIndicator(audioIndicator, data.audio);

        } catch {
            setStatusText(videoStatus, "Error");
            setStatusText(audioStatus, "Error");
            setIndicator(videoIndicator, false);
            setIndicator(audioIndicator, false);
        }
    }

    // Video detection controls
    startVideoBtn.onclick = async () => {
        try {
            setStatusText(videoStatus, "Starting...");
            setIndicator(videoIndicator, false, true, false);
            await postControl("/api/video", true);
            fetchStatus();
        } catch (error) {
            console.error("Failed to start video detection:", error);
            setStatusText(videoStatus, "Error");
            setIndicator(videoIndicator, false);
        }
    };

    stopVideoBtn.onclick = async () => {
        try {
            setStatusText(videoStatus, "Stopping...");
            setIndicator(videoIndicator, false, false, true);
            await postControl("/api/video", false);
            fetchStatus();
        } catch (error) {
            console.error("Failed to stop video detection:", error);
            setStatusText(videoStatus, "Error");
        }
    };

    // Audio detection controls
    startAudioBtn.onclick = async () => {
        try {
            setStatusText(audioStatus, "Starting...");
            setIndicator(audioIndicator, false, true, false);
            await postControl("/api/audio", true);
            fetchStatus();
        } catch (error) {
            console.error("Failed to start audio detection:", error);
            setStatusText(audioStatus, "Error");
            setIndicator(audioIndicator, false);
        }
    };

    stopAudioBtn.onclick = async () => {
        try {
            setStatusText(audioStatus, "Stopping...");
            setIndicator(audioIndicator, false, false, true);
            await postControl("/api/audio", false);
            fetchStatus();
        } catch (error) {
            console.error("Failed to stop audio detection:", error);
            setStatusText(audioStatus, "Error");
        }
    };

    // Initial fetch and periodic updates
    fetchStatus();
    setInterval(fetchStatus, 3000);
});
