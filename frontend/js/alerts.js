/**
 * Smart Surveillance System - Alerts JavaScript
 * Handles alert history polling, rendering, and filtering
 */

document.addEventListener("DOMContentLoaded", () => {
    const tableBody = document.getElementById("alertsTableBody");
    const emptyState = document.getElementById("noAlerts");
    const filterSelect = document.getElementById("filterType");
    const totalAlertsEl = document.getElementById("totalAlerts");
    const videoAlertsEl = document.getElementById("videoAlerts");
    const audioAlertsEl = document.getElementById("audioAlerts");
    const lastAlertEl = document.getElementById("lastAlert");

    let allAlerts = [];

    /**
     * Get badge class based on alert type
     */
    function getBadgeClass(type) {
        if (type.includes("video")) return "badge-success";
        if (type.includes("audio")) return "badge-warning";
        return "badge-info";
    }

    /**
     * Format timestamp for display
     */
    function formatTimestamp(timestamp) {
        if (!timestamp) return "N/A";
        try {
            const date = new Date(timestamp);
            return date.toISOString().replace("T", " ").substring(0, 19);
        } catch {
            return timestamp;
        }
    }

    /**
     * Render alerts table
     */
    function renderAlerts(alerts) {
        tableBody.innerHTML = "";

        if (!Array.isArray(alerts) || alerts.length === 0) {
            emptyState.style.display = "block";
            tableBody.style.display = "none";
            return;
        }

        emptyState.style.display = "none";
        tableBody.style.display = "";

        alerts.forEach(alert => {
            const row = document.createElement("tr");

            const timeCell = document.createElement("td");
            timeCell.textContent = formatTimestamp(alert.timestamp);

            const typeCell = document.createElement("td");
            const typeBadge = document.createElement("span");
            typeBadge.className = `badge ${getBadgeClass(alert.type)}`;
            typeBadge.textContent = alert.type?.replace("_", " ") || "Unknown";
            typeCell.appendChild(typeBadge);

            const labelCell = document.createElement("td");
            labelCell.textContent = alert.payload?.label ?? "N/A";
            labelCell.style.fontWeight = "500";

            const confCell = document.createElement("td");
            if (alert.payload?.confidence !== undefined) {
                const confValue = (alert.payload.confidence * 100).toFixed(1);
                confCell.innerHTML = `
                    <div style="display: flex; align-items: center; gap: var(--spacing-sm);">
                        <div style="width: 60px; height: 6px; background: var(--bg-tertiary); border-radius: var(--radius-full); overflow: hidden;">
                            <div style="width: ${confValue}%; height: 100%; background: linear-gradient(90deg, var(--primary), var(--primary-light)); border-radius: var(--radius-full);"></div>
                        </div>
                        <span>${confValue}%</span>
                    </div>
                `;
            } else {
                confCell.textContent = "N/A";
            }

            const statusCell = document.createElement("td");
            const statusBadge = document.createElement("span");
            statusBadge.className = "badge badge-info";
            statusBadge.textContent = "Processed";
            statusCell.appendChild(statusBadge);

            row.appendChild(timeCell);
            row.appendChild(typeCell);
            row.appendChild(labelCell);
            row.appendChild(confCell);
            row.appendChild(statusCell);

            tableBody.appendChild(row);
        });
    }

    /**
     * Update stats
     */
    function updateStats(alerts) {
        totalAlertsEl.textContent = alerts.length;
        
        const videoCount = alerts.filter(a => a.type?.includes("video")).length;
        const audioCount = alerts.filter(a => a.type?.includes("audio")).length;
        
        videoAlertsEl.textContent = videoCount;
        audioAlertsEl.textContent = audioCount;
        
        if (alerts.length > 0) {
            lastAlertEl.textContent = formatTimestamp(alerts[0].timestamp).split(" ")[1];
        } else {
            lastAlertEl.textContent = "--";
        }
    }

    /**
     * Filter alerts based on selection
     */
    function filterAlerts() {
        const filter = filterSelect?.value || "all";
        let filtered = allAlerts;
        
        if (filter !== "all") {
            filtered = allAlerts.filter(alert => alert.type === filter);
        }
        
        renderAlerts(filtered);
    }

    /**
     * Fetch alerts from API
     */
    async function fetchAlerts() {
        try {
            const response = await fetch("/api/alerts?limit=100");
            if (!response.ok) {
                throw new Error("Failed to fetch alerts");
            }

            allAlerts = await response.json();
            
            updateStats(allAlerts);
            filterAlerts();
        } catch (err) {
            console.error(err);
            emptyState.style.display = "block";
            tableBody.style.display = "none";
        }
    }

    // Event listeners
    if (filterSelect) {
        filterSelect.addEventListener("change", filterAlerts);
    }

    // Initial load and periodic refresh
    fetchAlerts();
    setInterval(fetchAlerts, 5000);
});
