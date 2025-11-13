"""
Database models and initialization for Workforce Management Hub
"""
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Any

class Database:
    def __init__(self, db_path: str = "data/workforce.db"):
        self.db_path = db_path
        self.init_database()

    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        return conn

    def init_database(self):
        """Initialize database with schema"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Employees table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT UNIQUE NOT NULL,
                first_name TEXT,
                last_name TEXT,
                email TEXT,
                position TEXT,
                cohort INTEGER,
                hire_date DATE,
                employment_status TEXT DEFAULT 'Active',
                leave_reason TEXT,
                leave_start_date DATE,
                leave_end_date DATE,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Grants table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS grants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                grant_id TEXT UNIQUE NOT NULL,
                grant_name TEXT,
                total_amount REAL,
                amount_used REAL DEFAULT 0,
                start_date DATE,
                end_date DATE,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Projects table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT UNIQUE NOT NULL,
                project_name TEXT,
                description TEXT,
                priorities TEXT,
                future_ideas TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Assignments table (many-to-many relationship)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id INTEGER,
                project_id INTEGER,
                grant_id INTEGER,
                production_date DATE,
                start_date DATE,
                end_date DATE,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
                FOREIGN KEY (grant_id) REFERENCES grants(id) ON DELETE CASCADE
            )
        """)

        # Invoices table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_date DATE,
                employee_id INTEGER,
                grant_id INTEGER,
                amount REAL,
                hours_worked REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
                FOREIGN KEY (grant_id) REFERENCES grants(id) ON DELETE CASCADE
            )
        """)

        # Create indexes for performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_employee_status ON employees(employment_status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_employee_cohort ON employees(cohort)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_assignments_active ON assignments(is_active)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_invoices_date ON invoices(invoice_date)")

        conn.commit()
        conn.close()

    def add_sample_data(self):
        """Add sample data for testing"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Sample grants
        grants = [
            ("U24FLY001", "Fly Project Grant", 500000, 125000, "2024-01-01", "2026-12-31", "Primary funding for Fly project research"),
            ("U24RET002", "Retina Project Grant", 750000, 200000, "2023-06-01", "2026-05-31", "Retina imaging and analysis"),
            ("U24MEC003", "MEC Project Grant", 300000, 75000, "2024-03-01", "2025-12-31", "MEC data collection"),
            ("U24CA3004", "CA3 Project Grant", 400000, 150000, "2023-09-01", "2026-08-31", "CA3 neural mapping")
        ]

        for grant in grants:
            cursor.execute("""
                INSERT OR IGNORE INTO grants (grant_id, grant_name, total_amount, amount_used, start_date, end_date, description)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, grant)

        # Sample projects
        projects = [
            ("FLY", "Fly Project", "Neural connectivity mapping in Drosophila", "Complete dataset collection by Q2 2025", "Expand to larval stages"),
            ("RET", "Retina Project", "Retinal ganglion cell analysis", "Improve segmentation accuracy", "3D reconstruction pipeline"),
            ("MEC", "MEC Project", "Mouse entorhinal cortex mapping", "Validate manual annotations", "Automated quality control"),
            ("CA3", "CA3 Project", "Hippocampal CA3 region study", "Complete tracing tasks", "Cross-species comparison")
        ]

        for project in projects:
            cursor.execute("""
                INSERT OR IGNORE INTO projects (project_id, project_name, description, priorities, future_ideas)
                VALUES (?, ?, ?, ?, ?)
            """, project)

        # Sample employees
        employees = [
            ("EMP001", "Sarah", "Johnson", "sarah.j@example.com", "OIC", 1, "2023-01-15", "Active", None, None, None, "Operations manager"),
            ("EMP002", "Michael", "Chen", "michael.c@example.com", "TL", 1, "2023-01-15", "Active", None, None, None, "Team lead for Fly project"),
            ("EMP003", "Emily", "Rodriguez", "emily.r@example.com", "Agent", 2, "2023-06-01", "Active", None, None, None, "Data annotator"),
            ("EMP004", "David", "Kim", "david.k@example.com", "Agent", 2, "2023-06-01", "Temp Leave", "Maternity", "2024-10-01", "2025-01-15", "Expected return Jan 2025"),
            ("EMP005", "Jessica", "Williams", "jessica.w@example.com", "TL", 2, "2023-06-01", "Active", None, None, None, "Team lead for Retina project"),
            ("EMP006", "James", "Brown", "james.b@example.com", "Agent", 3, "2023-09-15", "Resigned", "Career change", "2024-05-20", None, "Left for industry position"),
            ("EMP007", "Maria", "Garcia", "maria.g@example.com", "Agent", 3, "2023-09-15", "Active", None, None, None, "Senior annotator"),
            ("EMP008", "Robert", "Taylor", "robert.t@example.com", "Agent", 3, "2023-09-15", "Active", None, None, None, "Quality control specialist"),
            ("EMP009", "Lisa", "Anderson", "lisa.a@example.com", "Agent", 4, "2024-01-10", "Active", None, None, None, "New hire - training phase"),
            ("EMP010", "Daniel", "Martinez", "daniel.m@example.com", "Agent", 4, "2024-01-10", "Active", None, None, None, "New hire - training phase"),
            ("EMP011", "Jennifer", "Lee", "jennifer.l@example.com", "TL", 3, "2023-09-15", "Active", None, None, None, "Team lead for MEC project"),
            ("EMP012", "Christopher", "White", "chris.w@example.com", "Agent", 4, "2024-01-10", "Active", None, None, None, "Data annotator"),
        ]

        for emp in employees:
            cursor.execute("""
                INSERT OR IGNORE INTO employees
                (employee_id, first_name, last_name, email, position, cohort, hire_date,
                 employment_status, leave_reason, leave_start_date, leave_end_date, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, emp)

        # Sample assignments (employee -> project + grant)
        # Get IDs first
        cursor.execute("SELECT id, employee_id FROM employees")
        emp_map = {row['employee_id']: row['id'] for row in cursor.fetchall()}

        cursor.execute("SELECT id, project_id FROM projects")
        proj_map = {row['project_id']: row['id'] for row in cursor.fetchall()}

        cursor.execute("SELECT id, grant_id FROM grants")
        grant_map = {row['grant_id']: row['id'] for row in cursor.fetchall()}

        assignments = [
            # Fly Project (paid by Fly Grant)
            (emp_map["EMP002"], proj_map["FLY"], grant_map["U24FLY001"], "2023-02-01", "2023-02-01", None, 1),
            (emp_map["EMP003"], proj_map["FLY"], grant_map["U24FLY001"], "2023-07-01", "2023-06-15", None, 1),
            (emp_map["EMP007"], proj_map["FLY"], grant_map["U24FLY001"], "2023-10-15", "2023-10-01", None, 1),
            (emp_map["EMP008"], proj_map["FLY"], grant_map["U24FLY001"], "2023-10-20", "2023-10-01", None, 1),
            (emp_map["EMP009"], proj_map["FLY"], grant_map["U24FLY001"], "2024-02-01", "2024-01-15", None, 1),
            (emp_map["EMP010"], proj_map["FLY"], grant_map["U24FLY001"], "2024-02-01", "2024-01-15", None, 1),
            (emp_map["EMP012"], proj_map["FLY"], grant_map["U24FLY001"], "2024-02-15", "2024-01-15", None, 1),

            # Retina Project (paid by Retina Grant)
            (emp_map["EMP005"], proj_map["RET"], grant_map["U24RET002"], "2023-07-01", "2023-06-15", None, 1),
            (emp_map["EMP004"], proj_map["RET"], grant_map["U24RET002"], "2023-07-15", "2023-06-15", "2024-10-01", 0),  # On leave

            # MEC Project (paid by Fly Grant - cross-funding)
            (emp_map["EMP011"], proj_map["MEC"], grant_map["U24FLY001"], "2023-10-01", "2023-09-20", None, 1),
            (emp_map["EMP001"], proj_map["MEC"], grant_map["U24FLY001"], "2024-03-01", "2024-03-01", None, 1),

            # CA3 Project (paid by CA3 Grant)
            (emp_map["EMP006"], proj_map["CA3"], grant_map["U24CA3004"], "2023-10-01", "2023-09-20", "2024-05-20", 0),  # Resigned
        ]

        for assign in assignments:
            cursor.execute("""
                INSERT INTO assignments
                (employee_id, project_id, grant_id, production_date, start_date, end_date, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, assign)

        # Sample invoices (last 3 months)
        invoices = [
            ("2024-09-30", emp_map["EMP002"], grant_map["U24FLY001"], 8500, 160),
            ("2024-09-30", emp_map["EMP003"], grant_map["U24FLY001"], 5200, 160),
            ("2024-09-30", emp_map["EMP007"], grant_map["U24FLY001"], 5400, 160),
            ("2024-09-30", emp_map["EMP005"], grant_map["U24RET002"], 7500, 160),
            ("2024-10-31", emp_map["EMP002"], grant_map["U24FLY001"], 8500, 160),
            ("2024-10-31", emp_map["EMP009"], grant_map["U24FLY001"], 5000, 160),
            ("2024-10-31", emp_map["EMP010"], grant_map["U24FLY001"], 5000, 160),
            ("2024-11-30", emp_map["EMP002"], grant_map["U24FLY001"], 8500, 160),
            ("2024-11-30", emp_map["EMP012"], grant_map["U24FLY001"], 5100, 160),
        ]

        for inv in invoices:
            cursor.execute("""
                INSERT INTO invoices (invoice_date, employee_id, grant_id, amount, hours_worked)
                VALUES (?, ?, ?, ?, ?)
            """, inv)

        conn.commit()
        conn.close()

    # Query methods
    def get_all_employees(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict]:
        """Get all employees with optional filters"""
        conn = self.get_connection()
        cursor = conn.cursor()

        query = "SELECT * FROM employees WHERE 1=1"
        params = []

        if filters:
            if filters.get('status'):
                query += " AND employment_status = ?"
                params.append(filters['status'])
            if filters.get('cohort'):
                query += " AND cohort = ?"
                params.append(filters['cohort'])
            if filters.get('position'):
                query += " AND position = ?"
                params.append(filters['position'])

        query += " ORDER BY last_name, first_name"

        cursor.execute(query, params)
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return results

    def get_employee_by_id(self, employee_id: str) -> Optional[Dict]:
        """Get single employee by employee_id"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM employees WHERE employee_id = ?", (employee_id,))
        result = cursor.fetchone()
        conn.close()
        return dict(result) if result else None

    def get_all_grants(self) -> List[Dict]:
        """Get all grants"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM grants ORDER BY grant_name")
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return results

    def get_all_projects(self) -> List[Dict]:
        """Get all projects"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM projects ORDER BY project_name")
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return results

    def get_employees_by_project(self, project_id: str) -> List[Dict]:
        """Get all active employees on a specific project"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.*, a.production_date, a.start_date, p.project_name, g.grant_name
            FROM employees e
            JOIN assignments a ON e.id = a.employee_id
            JOIN projects p ON a.project_id = p.id
            JOIN grants g ON a.grant_id = g.id
            WHERE p.project_id = ? AND a.is_active = 1
            ORDER BY e.last_name, e.first_name
        """, (project_id,))
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return results

    def get_employees_by_grant(self, grant_id: str) -> List[Dict]:
        """Get all active employees paid by a specific grant"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.*, a.production_date, a.start_date, p.project_name, g.grant_name
            FROM employees e
            JOIN assignments a ON e.id = a.employee_id
            JOIN projects p ON a.project_id = p.id
            JOIN grants g ON a.grant_id = g.id
            WHERE g.grant_id = ? AND a.is_active = 1
            ORDER BY e.last_name, e.first_name
        """, (grant_id,))
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return results

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Get summary statistics for dashboard"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Total employees
        cursor.execute("SELECT COUNT(*) as count FROM employees WHERE employment_status = 'Active'")
        total_employees = cursor.fetchone()['count']

        # Employees on leave
        cursor.execute("SELECT COUNT(*) as count FROM employees WHERE employment_status = 'Temp Leave'")
        on_leave = cursor.fetchone()['count']

        # Total projects
        cursor.execute("SELECT COUNT(*) as count FROM projects")
        total_projects = cursor.fetchone()['count']

        # Current month spend
        cursor.execute("""
            SELECT SUM(amount) as total
            FROM invoices
            WHERE strftime('%Y-%m', invoice_date) = strftime('%Y-%m', 'now')
        """)
        result = cursor.fetchone()
        monthly_spend = result['total'] if result['total'] else 0

        conn.close()

        return {
            'total_employees': total_employees,
            'on_leave': on_leave,
            'total_projects': total_projects,
            'monthly_spend': monthly_spend
        }

    def get_employee_stats(self, employee_id: str) -> Dict[str, Any]:
        """Get detailed stats for a single employee"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Get employee
        cursor.execute("SELECT id FROM employees WHERE employee_id = ?", (employee_id,))
        result = cursor.fetchone()
        if not result:
            conn.close()
            return {}

        emp_id = result['id']

        # Total hours worked
        cursor.execute("SELECT SUM(hours_worked) as total FROM invoices WHERE employee_id = ?", (emp_id,))
        result = cursor.fetchone()
        total_hours = result['total'] if result['total'] else 0

        # Total earned
        cursor.execute("SELECT SUM(amount) as total FROM invoices WHERE employee_id = ?", (emp_id,))
        result = cursor.fetchone()
        total_earned = result['total'] if result['total'] else 0

        # Project history
        cursor.execute("""
            SELECT p.project_name, a.start_date, a.end_date, a.production_date
            FROM assignments a
            JOIN projects p ON a.project_id = p.id
            WHERE a.employee_id = ?
            ORDER BY a.start_date DESC
        """, (emp_id,))
        project_history = [dict(row) for row in cursor.fetchall()]

        conn.close()

        return {
            'total_hours': total_hours,
            'total_earned': total_earned,
            'project_history': project_history
        }
