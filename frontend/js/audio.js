/**
 * Smart Surveillance System - Audio Monitoring JavaScript
 * Handles audio detection controls and status display
 */

document.addEventListener("DOMContentLoaded", () => {
    const startAudioBtn = document.getElementById("startAudioBtn");
    const stopAudioBtn = document.getElementById("stopAudioBtn");

    const audioStatus = document.getElementById("audioStatus");
    const audioState = document.getElementById("audioState");
    const lastAudioEvent = document.getElementById("lastAudioEvent");
    const audioConfidence = document.getElementById("audioConfidence");
    const audioIndicator = document.getElementById("audioIndicator");
    const audioVisualization = document.getElementById("audioVisualization");

    /**
     * Send control request to API
     */
    async function postControl(url, enable) {
        const response = await fetch(url, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ enable: enable }),
        });

        if (!response.ok) {
            throw new Error("Audio control request failed");
        }
        return response.json();
    }

    /**
     * Update indicator
     */
    function setIndicator(running, isStarting = false, isStopping = false) {
        audioIndicator.classList.remove("on", "off", "warning");
        
        if (isStarting || isStopping) {
            audioIndicator.classList.add("warning");
            audioIndicator.style.animation = "pulse-warning 1s infinite";
        } else if (running) {
            audioIndicator.classList.add("on");
            audioIndicator.style.animation = "pulse-success 2s infinite";
        } else {
            audioIndicator.classList.add("off");
            audioIndicator.style.animation = "none";
        }
    }

    /**
     * Update status text with spinner
     */
    function setStatusText(element, text, isLoading = false) {
        element.textContent = text;
        element.classList.remove("active", "inactive", "pending");
        if (isLoading) {
            element.classList.add("pending");
        } else if (text.toLowerCase().includes("running") || text.toLowerCase().includes("active")) {
            element.classList.add("badge-success");
            element.classList.remove("badge-info", "badge-warning");
        } else if (text.toLowerCase().includes("error")) {
            element.classList.add("badge-danger");
            element.classList.remove("badge-info", "badge-success");
        } else {
            element.classList.add("badge-info");
        }
    }

    /**
     * Fetch current system status
     */
    async function fetchStatus() {
        try {
            const response = await fetch("/api/status");
            if (!response.ok) {
                throw new Error("Failed to fetch audio status");
            }

            const data = await response.json();
            const isRunning = data.audio;

            audioState.textContent = isRunning ? "Running" : "Stopped";
            setStatusText(audioStatus, isRunning ? "Running" : "Stopped");
            setIndicator(isRunning);

            // Update visualization based on status
            updateVisualization(isRunning);

        } catch (err) {
            console.error(err);
            audioState.textContent = "Error";
            audioStatus.textContent = "Error";
            setIndicator(false);
            updateVisualization(false);
        }
    }

    /**
     * Update audio visualization
     */
    function updateVisualization(isRunning) {
        if (isRunning) {
            audioVisualization.innerHTML = `
                <div style="display: flex; align-items: center; justify-content: center; gap: 4px; width: 100%; height: 100%; padding: 0 20px;">
                    ${generateAudioBars()}
                </div>
            `;
            animateAudioBars();
        } else {
            audioVisualization.innerHTML = `
                <div style="text-align: center; color: var(--text-tertiary);">
                    <span style="font-size: 2rem; display: block; margin-bottom: var(--spacing-sm);">&#128266;</span>
                    <span>Audio visualization will appear when detection is active</span>
                </div>
            `;
        }
    }

    /**
     * Generate audio bars HTML
     */
    function generateAudioBars() {
        let bars = "";
        for (let i = 0; i < 20; i++) {
            bars += `<div class="audio-bar" style="width: 6px; background: linear-gradient(to top, var(--primary), var(--primary-light)); border-radius: var(--radius-full); transition: height 0.1s ease;"></div>`;
        }
        return bars;
    }

    /**
     * Animate audio bars
     */
    function animateAudioBars() {
        const bars = audioVisualization.querySelectorAll(".audio-bar");
        if (!bars || bars.length === 0) return;

        bars.forEach((bar, index) => {
            const height = Math.random() * 60 + 20;
            bar.style.height = `${height}px`;
            bar.style.animationDelay = `${index * 0.05}s`;
        });

        if (audioState.textContent === "Running") {
            setTimeout(animateAudioBars, 150);
        }
    }

    /**
     * Fetch latest audio event from alerts
     */
    async function fetchLatestAudioEvent() {
        try {
            const response = await fetch("/api/alerts?limit=50");
            if (!response.ok) {
                throw new Error("Failed to fetch alerts");
            }

            const alerts = await response.json();
            if (!Array.isArray(alerts) || alerts.length === 0) {
                lastAudioEvent.textContent = "None";
                audioConfidence.textContent = "N/A";
                return;
            }

            // Filter for audio detection events only
            const audioAlerts = alerts.filter(
                alert => alert.type === "audio_detection"
            );

            if (audioAlerts.length === 0) {
                lastAudioEvent.textContent = "None";
                audioConfidence.textContent = "N/A";
                return;
            }

            // Get the most recent audio alert
            const latest = audioAlerts[0];
            lastAudioEvent.textContent = latest.payload?.label ?? "Unknown";
            
            if (latest.payload?.confidence !== undefined) {
                const confValue = (latest.payload.confidence * 100).toFixed(1);
                audioConfidence.textContent = `${confValue}%`;
            } else {
                audioConfidence.textContent = "N/A";
            }
        } catch (err) {
            console.error("Failed to fetch audio events:", err);
        }
    }

    // Start audio detection button
    startAudioBtn.addEventListener("click", async () => {
        try {
            audioStatus.textContent = "Starting...";
            audioState.textContent = "Starting...";
            setIndicator(false, true, false);
            await postControl("/api/audio", true);
            fetchStatus();
        } catch (err) {
            console.error(err);
            audioStatus.textContent = "Error";
            audioState.textContent = "Error";
            setIndicator(false);
        }
    });

    // Stop audio detection button
    stopAudioBtn.addEventListener("click", async () => {
        try {
            audioStatus.textContent = "Stopping...";
            audioState.textContent = "Stopping...";
            setIndicator(false, false, true);
            await postControl("/api/audio", false);
            fetchStatus();
        } catch (err) {
            console.error(err);
            audioStatus.textContent = "Error";
            audioState.textContent = "Error";
            setIndicator(false);
        }
    });

    // Initial load
    fetchStatus();
    fetchLatestAudioEvent();

    // Periodic refresh
    setInterval(() => {
        fetchStatus();
        fetchLatestAudioEvent();
    }, 3000);
});
