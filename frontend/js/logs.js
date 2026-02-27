/**
 * Smart Surveillance System - Logs JavaScript
 * Handles system log polling, rendering, and filtering
 */

document.addEventListener("DOMContentLoaded", () => {
    const tableBody = document.getElementById("logsTableBody");
    const emptyState = document.getElementById("noLogs");
    const filterSelect = document.getElementById("filterLevel");
    const totalLogsEl = document.getElementById("totalLogs");
    const infoLogsEl = document.getElementById("infoLogs");
    const errorLogsEl = document.getElementById("errorLogs");
    const systemStatusEl = document.getElementById("systemStatus");

    let allLogs = [];

    /**
     * Get badge class based on log level
     */
    function getLevelBadgeClass(level) {
        switch (level?.toUpperCase()) {
            case "INFO": return "badge-info";
            case "WARNING": return "badge-warning";
            case "ERROR": return "badge-danger";
            case "CRITICAL": return "badge-danger";
            default: return "badge-secondary";
        }
    }

    /**
     * Get row style based on log level
     */
    function getRowStyle(level) {
        const upperLevel = level?.toUpperCase();
        if (upperLevel === "ERROR" || upperLevel === "CRITICAL") {
            return { background: "rgba(239, 68, 68, 0.05)" };
        }
        if (upperLevel === "WARNING") {
            return { background: "rgba(245, 158, 11, 0.05)" };
        }
        return {};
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
     * Render logs table
     */
    function renderLogs(logs) {
        tableBody.innerHTML = "";

        if (!Array.isArray(logs) || logs.length === 0) {
            emptyState.style.display = "block";
            tableBody.style.display = "none";
            return;
        }

        emptyState.style.display = "none";
        tableBody.style.display = "";

        logs.forEach(log => {
            const row = document.createElement("tr");
            row.style.cssText = getRowStyle(log.level);

            const timeCell = document.createElement("td");
            timeCell.textContent = formatTimestamp(log.timestamp);
            timeCell.style.whiteSpace = "nowrap";

            const levelCell = document.createElement("td");
            const levelBadge = document.createElement("span");
            levelBadge.className = `badge ${getLevelBadgeClass(log.level)}`;
            levelBadge.textContent = log.level || "INFO";
            levelCell.appendChild(levelBadge);

            const sourceCell = document.createElement("td");
            sourceCell.textContent = log.source || "system";
            sourceCell.style.fontFamily = "var(--font-mono)";
            sourceCell.style.fontSize = "0.8125rem";

            const messageCell = document.createElement("td");
            messageCell.textContent = log.message || "";
            messageCell.style.maxWidth = "400px";
            messageCell.style.overflow = "hidden";
            messageCell.style.textOverflow = "ellipsis";
            messageCell.style.whiteSpace = "nowrap";

            row.appendChild(timeCell);
            row.appendChild(levelCell);
            row.appendChild(sourceCell);
            row.appendChild(messageCell);

            tableBody.appendChild(row);
        });
    }

    /**
     * Update stats
     */
    function updateStats(logs) {
        totalLogsEl.textContent = logs.length;
        
        const infoCount = logs.filter(l => l.level?.toUpperCase() === "INFO").length;
        const errorCount = logs.filter(l => 
            l.level?.toUpperCase() === "ERROR" || 
            l.level?.toUpperCase() === "CRITICAL"
        ).length;
        
        infoLogsEl.textContent = infoCount;
        errorLogsEl.textContent = errorCount;
        
        // Update system status
        if (errorCount > 0) {
            systemStatusEl.textContent = "Issues";
            systemStatusEl.style.color = "var(--danger)";
        } else if (infoCount > 0) {
            systemStatusEl.textContent = "OK";
            systemStatusEl.style.color = "var(--success)";
        } else {
            systemStatusEl.textContent = "Idle";
            systemStatusEl.style.color = "var(--text-tertiary)";
        }
    }

    /**
     * Filter logs based on selection
     */
    function filterLogs() {
        const filter = filterSelect?.value || "all";
        let filtered = allLogs;
        
        if (filter !== "all") {
            filtered = allLogs.filter(log => log.level?.toUpperCase() === filter);
        }
        
        renderLogs(filtered);
    }

    /**
     * Fetch logs from API
     */
    async function fetchLogs() {
        try {
            const response = await fetch("/api/logs?limit=100");
            if (!response.ok) {
                throw new Error("Failed to fetch logs");
            }

            allLogs = await response.json();
            
            updateStats(allLogs);
            filterLogs();
        } catch (err) {
            console.error(err);
            emptyState.style.display = "block";
            tableBody.style.display = "none";
        }
    }

    // Event listeners
    if (filterSelect) {
        filterSelect.addEventListener("change", filterLogs);
    }

    // Initial load and periodic refresh
    fetchLogs();
    setInterval(fetchLogs, 5000);
});
