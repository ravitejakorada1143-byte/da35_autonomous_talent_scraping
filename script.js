
const jobsTable = document.getElementById("jobsTable");
const totalJobs = document.getElementById("totalJobs");
const totalCompanies = document.getElementById("totalCompanies");
const totalLocations = document.getElementById("totalLocations");
const message = document.getElementById("message");

let jobData = null;

// Load existing job vacancy data
async function loadJobs() {
    try {
        const response = await fetch("job_vacancies.json");

        if (!response.ok) {
            throw new Error("Unable to load job data.");
        }

        jobData = await response.json();

        displayJobs(jobData.jobs);
        updateStatistics(jobData.jobs);

        message.textContent = "Job vacancy data loaded successfully.";
        message.style.color = "green";

    } catch (error) {
        console.error(error);

        message.textContent =
            "Unable to load job data. Please start the Python web server.";

        message.style.color = "red";
    }
}

// Display jobs in the table
function displayJobs(jobs) {
    jobsTable.innerHTML = "";

    if (!jobs || jobs.length === 0) {
        jobsTable.innerHTML = `
            <tr>
                <td colspan="5" class="empty">
                    No job vacancies found.
                </td>
            </tr>
        `;
        return;
    }

    jobs.forEach(job => {
        const row = document.createElement("tr");

        const values = [
            job.job_title || "Not specified",
            job.company || "Not specified",
            job.location || "Not specified",
            Array.isArray(job.skills)
                ? job.skills.join(", ")
                : "Not specified",
            job.experience || "Not specified"
        ];

        values.forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });

        jobsTable.appendChild(row);
    });
}

// Update dashboard statistics
function updateStatistics(jobs) {
    totalJobs.textContent = jobs.length;

    const companies = new Set(
        jobs.map(job => job.company).filter(Boolean)
    );

    const locations = new Set(
        jobs.map(job => job.location).filter(Boolean)
    );

    totalCompanies.textContent = companies.size;
    totalLocations.textContent = locations.size;
}

// Download job data as JSON
document.getElementById("downloadBtn").addEventListener("click", () => {
    if (!jobData) {
        alert("No job data available to download.");
        return;
    }

    const blob = new Blob(
        [JSON.stringify(jobData, null, 4)],
        { type: "application/json" }
    );

    const downloadUrl = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = downloadUrl;
    link.download = "job_vacancies.json";

    link.click();

    URL.revokeObjectURL(downloadUrl);
});

// Start scraping button
document.getElementById("scrapeBtn").addEventListener("click", () => {
    const websiteUrl = document.getElementById("websiteUrl").value.trim();

    if (!websiteUrl) {
        message.textContent = "Please enter a website URL.";
        message.style.color = "red";
        return;
    }

    message.textContent =
        "Scraping integration with the Python backend is the next step.";

    message.style.color = "#2563eb";
});

// Load data when the page opens
loadJobs();
