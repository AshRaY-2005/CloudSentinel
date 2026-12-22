
const API = "http://127.0.0.1:8000/api";
let activeIncidentId = null;
let allIncidents = [];
async function loadDashboard() {
    const refreshBtn = document.getElementById("refreshBtn");

    try {
        refreshBtn.disabled = true;

        const [statsResponse, incidentsResponse] = await Promise.all([
            fetch(`${API}/stats`),
            fetch(`${API}/incidents?limit=100`)
        ]);

        if (!statsResponse.ok || !incidentsResponse.ok) {
            throw new Error("API request failed");
        }

        const stats = await statsResponse.json();
        const data = await incidentsResponse.json();

        document.getElementById("totalIncidents").textContent =
            stats.total_incidents;

        document.getElementById("openIncidents").textContent =
            stats.open_incidents;

        document.getElementById("highIncidents").textContent =
            stats.severity_counts.HIGH;

        document.getElementById("totalEvents").textContent =
            stats.total_events_in_incident_groups.toLocaleString();

        const counts = stats.severity_counts;
        const total = Object.values(counts).reduce((a, b) => a + b, 0);

        ["HIGH", "MEDIUM", "LOW"].forEach(severity => {
            const count = counts[severity];
            const percentage = total ? count / total * 100 : 0;

            document.getElementById(
                severity.toLowerCase() + "Count"
            ).textContent = count;

            document.getElementById(
                severity.toLowerCase() + "Bar"
            ).style.width = percentage + "%";
        });

        document.getElementById("incidentCount").textContent =
            `${data.count} incidents`;
            allIncidents = data.incidents;
renderIncidents(allIncidents);
        

        document.getElementById("systemStatus").textContent =
            "Connected · Operational";

        document.getElementById("lastUpdated").textContent =
            "Last updated: " + new Date().toLocaleString();

    } catch (error) {
        console.error(error);

        document.getElementById("systemStatus").textContent =
            "Connection failed";

        document.getElementById("incidentTable").innerHTML =
            `<tr><td colspan="6" class="empty">
                Unable to load incidents. Check the backend.
            </td></tr>`;
    } finally {
        refreshBtn.disabled = false;
    }
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

function renderIncidents(incidents) {
    const table = document.getElementById("incidentTable");

    if (!incidents.length) {
        table.innerHTML =
            `<tr><td colspan="6" class="empty">No incidents found.</td></tr>`;
        return;
    }

    table.innerHTML = incidents.map(incident => `
        <tr class="incident-row"
            data-id="${escapeHTML(incident.incident_id)}">
            <td>${escapeHTML(incident.incident_id)}</td>
            <td>${escapeHTML(incident.source_ip)}</td>
            <td>${Number(incident.risk_score).toFixed(1)}</td>
            <td>${Number(incident.anomaly_score).toFixed(4)}</td>
            <td>
                <span class="severity ${escapeHTML(incident.severity)}">
                    ${escapeHTML(incident.severity)}
                </span>
            </td>
            <td>${escapeHTML(incident.status)}</td>
        </tr>
    `).join("");
}

async function openIncident(incidentId) {
    try {
        const response = await fetch(
            `${API}/incidents/${encodeURIComponent(incidentId)}`
        );

        if (!response.ok) {
            throw new Error("Unable to retrieve incident");
        }

        const incident = await response.json();
        activeIncidentId = incident.incident_id;

        document.getElementById("detailIncidentId").textContent =
            incident.incident_id;

        document.getElementById("detailIP").textContent =
            incident.source_ip;

        document.getElementById("detailRisk").textContent =
            incident.risk_score;

        document.getElementById("detailAnomaly").textContent =
            Number(incident.anomaly_score).toFixed(4);

        document.getElementById("detailSeverity").textContent =
            incident.severity;

        document.getElementById("detailDetectedAt").textContent =
            incident.detected_at;

        document.getElementById("statusSelect").value =
            incident.status;

        document.getElementById("statusMessage").textContent = "";

        const featureList = document.getElementById("featureList");

        featureList.innerHTML = Object.entries(incident.features || {})
            .map(([key, value]) => `
                <div class="feature-item">
                    <span>${escapeHTML(key.replaceAll("_", " "))}</span>
                    <strong>${escapeHTML(value)}</strong>
                </div>
            `).join("");

        document.getElementById("incidentModal")
            .classList.add("visible");

    } catch (error) {
        alert(error.message);
    }
}

async function saveIncidentStatus() {
    if (!activeIncidentId) return;

    const status = document.getElementById("statusSelect").value;
    const message = document.getElementById("statusMessage");
    const button = document.getElementById("saveStatus");

    try {
        button.disabled = true;
        message.textContent = "Saving...";

        const response = await fetch(
            `${API}/incidents/${encodeURIComponent(activeIncidentId)}/status`,
            {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ status })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Status update failed");
        }

        message.textContent = "Status updated successfully.";
        await loadDashboard();

    } catch (error) {
        message.textContent = error.message;
    } finally {
        button.disabled = false;
    }
}

document.getElementById("incidentTable")
    .addEventListener("click", event => {
        const row = event.target.closest(".incident-row");
        if (row) openIncident(row.dataset.id);
    });

document.getElementById("closeModal")
    .addEventListener("click", () => {
        document.getElementById("incidentModal")
            .classList.remove("visible");
    });

document.getElementById("incidentModal")
    .addEventListener("click", event => {
        if (event.target.id === "incidentModal") {
            event.currentTarget.classList.remove("visible");
        }
    });

document.getElementById("saveStatus")
    .addEventListener("click", saveIncidentStatus);

document.getElementById("refreshBtn")
    .addEventListener("click", loadDashboard);

loadDashboard();

function filterIncidents() {
    const search = document.getElementById("searchIncident")
        .value.toLowerCase();

    const severity = document.getElementById("severityFilter").value;
    const status = document.getElementById("statusFilter").value;

    const filtered = allIncidents.filter(incident => {
        const matchesSearch =
            incident.incident_id.toLowerCase().includes(search) ||
            incident.source_ip.toLowerCase().includes(search);

        const matchesSeverity =
            severity === "ALL" || incident.severity === severity;

        const matchesStatus =
            status === "ALL" || incident.status === status;

        return matchesSearch && matchesSeverity && matchesStatus;
    });

    renderIncidents(filtered);

    document.getElementById("incidentCount").textContent =
        `${filtered.length} incidents`;
}

document.getElementById("searchIncident")
    .addEventListener("input", filterIncidents);

document.getElementById("severityFilter")
    .addEventListener("change", filterIncidents);

document.getElementById("statusFilter")
    .addEventListener("change", filterIncidents);
