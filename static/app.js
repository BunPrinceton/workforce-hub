// Workforce Management Hub - Frontend JavaScript

let allEmployees = [];
let filteredEmployees = [];
let currentSort = { field: null, ascending: true };

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadStats();
    loadProjects();
    loadGrants();
    loadEmployees();
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    // Search box
    document.getElementById('search-box').addEventListener('input', filterEmployees);

    // Filter dropdowns
    document.getElementById('filter-project').addEventListener('change', filterEmployees);
    document.getElementById('filter-grant').addEventListener('change', filterEmployees);
    document.getElementById('filter-status').addEventListener('change', filterEmployees);
    document.getElementById('filter-cohort').addEventListener('change', filterEmployees);
    document.getElementById('filter-position').addEventListener('change', filterEmployees);

    // Column toggles
    document.querySelectorAll('.column-toggle').forEach(toggle => {
        toggle.addEventListener('change', toggleColumn);
    });
}

// Load dashboard statistics
function loadStats() {
    fetch('/api/stats')
        .then(response => response.json())
        .then(data => {
            document.getElementById('stat-total-employees').textContent = data.total_employees;
            document.getElementById('stat-on-leave').textContent = data.on_leave;
            document.getElementById('stat-total-projects').textContent = data.total_projects;
            document.getElementById('stat-monthly-spend').textContent = '$' + formatNumber(data.monthly_spend);
        })
        .catch(error => console.error('Error loading stats:', error));
}

// Load projects for filter dropdown
function loadProjects() {
    fetch('/api/projects')
        .then(response => response.json())
        .then(projects => {
            const select = document.getElementById('filter-project');
            projects.forEach(project => {
                const option = document.createElement('option');
                option.value = project.project_id;
                option.textContent = project.project_name;
                select.appendChild(option);
            });
        })
        .catch(error => console.error('Error loading projects:', error));
}

// Load grants for filter dropdown
function loadGrants() {
    fetch('/api/grants')
        .then(response => response.json())
        .then(grants => {
            const select = document.getElementById('filter-grant');
            grants.forEach(grant => {
                const option = document.createElement('option');
                option.value = grant.grant_id;
                option.textContent = `${grant.grant_name} (${grant.grant_id})`;
                select.appendChild(option);
            });
        })
        .catch(error => console.error('Error loading grants:', error));
}

// Load employees with complex query
function loadEmployees() {
    const project = document.getElementById('filter-project').value;
    const grant = document.getElementById('filter-grant').value;
    const status = document.getElementById('filter-status').value;
    const cohort = document.getElementById('filter-cohort').value;
    const position = document.getElementById('filter-position').value;

    let url = '/api/complex-query?';
    const params = [];

    if (project) params.push(`project=${project}`);
    if (grant) params.push(`grant=${grant}`);
    if (status) params.push(`status=${status}`);
    if (cohort) params.push(`cohort=${cohort}`);
    if (position) params.push(`position=${position}`);

    url += params.join('&');

    fetch(url)
        .then(response => response.json())
        .then(data => {
            allEmployees = data;
            filterEmployees();
        })
        .catch(error => console.error('Error loading employees:', error));
}

// Filter employees based on search and filters
function filterEmployees() {
    const searchTerm = document.getElementById('search-box').value.toLowerCase();

    filteredEmployees = allEmployees.filter(emp => {
        const fullName = `${emp.first_name} ${emp.last_name}`.toLowerCase();
        const matchesSearch = fullName.includes(searchTerm) ||
                            emp.employee_id.toLowerCase().includes(searchTerm) ||
                            (emp.email && emp.email.toLowerCase().includes(searchTerm));

        return matchesSearch;
    });

    renderTable();
}

// Render employee table
function renderTable() {
    const tbody = document.getElementById('employee-table-body');
    tbody.innerHTML = '';

    if (filteredEmployees.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="9" class="text-center py-4">
                    <div class="empty-state">
                        <i class="bi bi-inbox"></i>
                        <p>No employees found matching your filters</p>
                    </div>
                </td>
            </tr>
        `;
        document.getElementById('result-count').textContent = '0 results';
        return;
    }

    filteredEmployees.forEach(emp => {
        const row = document.createElement('tr');
        row.onclick = () => showEmployeeDetail(emp.employee_id);

        row.innerHTML = `
            <td class="col-employee_id">${emp.employee_id}</td>
            <td class="col-name">${emp.first_name} ${emp.last_name}</td>
            <td class="col-email">${emp.email || '-'}</td>
            <td class="col-position">
                <span class="badge position-${emp.position.toLowerCase()}">${emp.position}</span>
            </td>
            <td class="col-cohort">Cohort ${emp.cohort || '-'}</td>
            <td class="col-status">
                <span class="badge status-${emp.employment_status.toLowerCase().replace(' ', '-')}">${emp.employment_status}</span>
            </td>
            <td class="col-project">${emp.project_name || '-'}</td>
            <td class="col-grant">${emp.grant_name ? emp.grant_name.substring(0, 20) + '...' : '-'}</td>
            <td>
                <button class="btn btn-sm btn-primary" onclick="event.stopPropagation(); showEmployeeDetail('${emp.employee_id}')">
                    <i class="bi bi-eye"></i>
                </button>
            </td>
        `;

        tbody.appendChild(row);
    });

    document.getElementById('result-count').textContent = `${filteredEmployees.length} result${filteredEmployees.length !== 1 ? 's' : ''}`;

    // Apply column visibility
    applyColumnVisibility();
}

// Show employee detail modal
function showEmployeeDetail(employeeId) {
    fetch(`/api/employees/${employeeId}`)
        .then(response => response.json())
        .then(data => {
            const emp = data.employee;
            const stats = data.stats;

            const modalBody = document.getElementById('employeeModalBody');
            modalBody.innerHTML = `
                <div class="detail-section">
                    <h6><i class="bi bi-person-badge"></i> Basic Information</h6>
                    <div class="detail-row">
                        <div class="detail-label">Employee ID:</div>
                        <div class="detail-value"><strong>${emp.employee_id}</strong></div>
                    </div>
                    <div class="detail-row">
                        <div class="detail-label">Full Name:</div>
                        <div class="detail-value">${emp.first_name} ${emp.last_name}</div>
                    </div>
                    <div class="detail-row">
                        <div class="detail-label">Email:</div>
                        <div class="detail-value">${emp.email || 'Not provided'}</div>
                    </div>
                    <div class="detail-row">
                        <div class="detail-label">Position:</div>
                        <div class="detail-value">
                            <span class="badge position-${emp.position.toLowerCase()}">${emp.position}</span>
                        </div>
                    </div>
                    <div class="detail-row">
                        <div class="detail-label">Cohort:</div>
                        <div class="detail-value">Cohort ${emp.cohort}</div>
                    </div>
                    <div class="detail-row">
                        <div class="detail-label">Hire Date:</div>
                        <div class="detail-value">${formatDate(emp.hire_date)}</div>
                    </div>
                </div>

                <div class="detail-section">
                    <h6><i class="bi bi-activity"></i> Employment Status</h6>
                    <div class="detail-row">
                        <div class="detail-label">Current Status:</div>
                        <div class="detail-value">
                            <span class="badge status-${emp.employment_status.toLowerCase().replace(' ', '-')}">${emp.employment_status}</span>
                        </div>
                    </div>
                    ${emp.leave_reason ? `
                    <div class="detail-row">
                        <div class="detail-label">Leave Reason:</div>
                        <div class="detail-value">${emp.leave_reason}</div>
                    </div>
                    <div class="detail-row">
                        <div class="detail-label">Leave Period:</div>
                        <div class="detail-value">${formatDate(emp.leave_start_date)} - ${formatDate(emp.leave_end_date)}</div>
                    </div>
                    ` : ''}
                    ${emp.notes ? `
                    <div class="detail-row">
                        <div class="detail-label">Notes:</div>
                        <div class="detail-value">${emp.notes}</div>
                    </div>
                    ` : ''}
                </div>

                <div class="detail-section">
                    <h6><i class="bi bi-bar-chart"></i> Work Statistics</h6>
                    <div class="detail-row">
                        <div class="detail-label">Total Hours Worked:</div>
                        <div class="detail-value"><strong>${formatNumber(stats.total_hours)}</strong> hours</div>
                    </div>
                    <div class="detail-row">
                        <div class="detail-label">Total Compensation:</div>
                        <div class="detail-value"><strong>$${formatNumber(stats.total_earned)}</strong></div>
                    </div>
                </div>

                <div class="detail-section">
                    <h6><i class="bi bi-folder2-open"></i> Project History</h6>
                    ${stats.project_history.length > 0 ? `
                        <div class="table-responsive">
                            <table class="table table-sm">
                                <thead>
                                    <tr>
                                        <th>Project</th>
                                        <th>Production Date</th>
                                        <th>Start Date</th>
                                        <th>End Date</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    ${stats.project_history.map(proj => `
                                        <tr>
                                            <td>${proj.project_name}</td>
                                            <td>${formatDate(proj.production_date)}</td>
                                            <td>${formatDate(proj.start_date)}</td>
                                            <td>${proj.end_date ? formatDate(proj.end_date) : '<span class="badge bg-success">Current</span>'}</td>
                                        </tr>
                                    `).join('')}
                                </tbody>
                            </table>
                        </div>
                    ` : '<p class="text-muted">No project history available</p>'}
                </div>
            `;

            const modal = new bootstrap.Modal(document.getElementById('employeeModal'));
            modal.show();
        })
        .catch(error => {
            console.error('Error loading employee details:', error);
            showAlert('Error loading employee details', 'danger');
        });
}

// Sort table
function sortTable(field) {
    if (currentSort.field === field) {
        currentSort.ascending = !currentSort.ascending;
    } else {
        currentSort.field = field;
        currentSort.ascending = true;
    }

    filteredEmployees.sort((a, b) => {
        let aVal = a[field];
        let bVal = b[field];

        // Handle name field specially
        if (field === 'name') {
            aVal = `${a.last_name} ${a.first_name}`;
            bVal = `${b.last_name} ${b.first_name}`;
        }

        // Handle nulls
        if (aVal === null || aVal === undefined) return 1;
        if (bVal === null || bVal === undefined) return -1;

        // Compare
        if (typeof aVal === 'string') {
            aVal = aVal.toLowerCase();
            bVal = bVal.toLowerCase();
        }

        if (aVal < bVal) return currentSort.ascending ? -1 : 1;
        if (aVal > bVal) return currentSort.ascending ? 1 : -1;
        return 0;
    });

    renderTable();
}

// Toggle column visibility
function toggleColumn() {
    applyColumnVisibility();
}

function applyColumnVisibility() {
    document.querySelectorAll('.column-toggle').forEach(toggle => {
        const columnClass = 'col-' + toggle.value;
        const elements = document.querySelectorAll('.' + columnClass);

        elements.forEach(el => {
            if (toggle.checked) {
                el.classList.remove('hidden');
            } else {
                el.classList.add('hidden');
            }
        });
    });
}

// Clear all filters
function clearFilters() {
    document.getElementById('search-box').value = '';
    document.getElementById('filter-project').value = '';
    document.getElementById('filter-grant').value = '';
    document.getElementById('filter-status').value = '';
    document.getElementById('filter-cohort').value = '';
    document.getElementById('filter-position').value = '';

    loadEmployees();
}

// Export current view to CSV
function exportData() {
    const status = document.getElementById('filter-status').value;
    const cohort = document.getElementById('filter-cohort').value;
    const position = document.getElementById('filter-position').value;

    let url = '/api/export/csv?';
    const params = [];

    if (status) params.push(`status=${status}`);
    if (cohort) params.push(`cohort=${cohort}`);
    if (position) params.push(`position=${position}`);

    url += params.join('&');

    window.location.href = url;
    showAlert('Export started! Check your downloads folder.', 'success');
}

// Initialize sample data
function initializeSampleData() {
    if (confirm('This will add sample data to the database. Continue?')) {
        fetch('/api/initialize-sample-data', { method: 'POST' })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    showAlert('Sample data loaded successfully!', 'success');
                    loadStats();
                    loadEmployees();
                } else {
                    showAlert('Error loading sample data: ' + data.error, 'danger');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showAlert('Error loading sample data', 'danger');
            });
    }
}

// Utility functions
function formatNumber(num) {
    if (!num) return '0';
    return num.toLocaleString('en-US', { maximumFractionDigits: 2 });
}

function formatDate(dateStr) {
    if (!dateStr) return '-';
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
}

function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    document.body.appendChild(alertDiv);

    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}
