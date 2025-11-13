# Workforce Management Hub - Master Plan

## Executive Summary

This system consolidates employee data, invoice tracking, grant management, and project assignments into a unified dashboard. It eliminates redundant data entry, provides real-time insights, and enables granular filtering across multiple dimensions (employee, grant, project, cohort, status).

## Core Requirements

### Data Integration Sources
1. **Monthly Invoices** - Cost data per employee/grant/project
2. **Employee Database** - Names, IDs, emails, positions, cohorts, hire dates
3. **Submittable Forms** (2 types) - Leave requests, resignations (deduplicated)
4. **Grant Information** - Grant IDs (e.g., U24*******), project mappings, budgets
5. **Project Data** - Project names, team assignments, production dates

### Key Distinctions
- **Grant vs Project**: Employees can work on Project A but be paid by Grant B
- **Position Hierarchy**: OIC > Team Lead (TL) > Agent
- **Employment Status**: Active / Temp Leave (with reason) / Resigned
- **Cohort System**: Batch hiring groups that train together

## System Architecture Options

### Option 1: Python Flask + SQLite + Bootstrap (RECOMMENDED)
**Pros:**
- Fastest to prototype and deploy
- Single-file database (SQLite) - easy to share
- Minimal dependencies
- Can run locally or on shared drive
- Bootstrap provides professional UI out of the box

**Cons:**
- SQLite has limitations for concurrent writes (not an issue for <20 users)
- Requires Python runtime on each user's machine

**Best For:** Quick deployment, small team, easy maintenance

### Option 2: Django + PostgreSQL + React
**Pros:**
- Enterprise-grade scalability
- Built-in admin panel
- Robust authentication/permissions
- Modern React UI with real-time updates

**Cons:**
- Higher complexity
- Requires server infrastructure
- Steeper learning curve for modifications

**Best For:** Long-term enterprise solution, large teams

### Option 3: Google Sheets + Apps Script + Web Interface
**Pros:**
- Zero installation - browser-based
- Real-time collaboration built-in
- Free hosting via Google
- Familiar spreadsheet interface for data entry

**Cons:**
- Limited customization
- Performance degrades with large datasets (>10k rows)
- Requires Google Workspace

**Best For:** Non-technical users, collaborative data entry

## Recommended Implementation: Python Flask Prototype

### Technology Stack
- **Backend**: Python 3.8+ with Flask
- **Database**: SQLite (upgrade path to PostgreSQL)
- **Frontend**: HTML5 + CSS3 + Vanilla JavaScript
- **UI Framework**: Bootstrap 5 (minimalist theme)
- **Data Processing**: Pandas (for CSV/Excel imports)
- **Export**: openpyxl (Excel), CSV modules

### Database Schema

#### Employees Table
```sql
CREATE TABLE employees (
    id INTEGER PRIMARY KEY,
    employee_id TEXT UNIQUE NOT NULL,
    first_name TEXT,
    last_name TEXT,
    email TEXT,
    position TEXT, -- OIC, TL, Agent
    cohort INTEGER,
    hire_date DATE,
    employment_status TEXT, -- Active, Temp Leave, Resigned
    leave_reason TEXT,
    leave_start_date DATE,
    leave_end_date DATE,
    notes TEXT
);
```

#### Grants Table
```sql
CREATE TABLE grants (
    id INTEGER PRIMARY KEY,
    grant_id TEXT UNIQUE NOT NULL, -- e.g., U24ABC123
    grant_name TEXT, -- e.g., "Fly Project Grant"
    total_amount REAL,
    amount_used REAL,
    start_date DATE,
    end_date DATE,
    description TEXT
);
```

#### Projects Table
```sql
CREATE TABLE projects (
    id INTEGER PRIMARY KEY,
    project_id TEXT UNIQUE NOT NULL,
    project_name TEXT, -- e.g., "Fly Project", "Retina Project"
    description TEXT,
    priorities TEXT,
    future_ideas TEXT
);
```

#### Assignments Table (Many-to-Many)
```sql
CREATE TABLE assignments (
    id INTEGER PRIMARY KEY,
    employee_id INTEGER,
    project_id INTEGER,
    grant_id INTEGER,
    production_date DATE, -- Date admitted to production dataset
    start_date DATE,
    end_date DATE,
    is_active BOOLEAN,
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    FOREIGN KEY (project_id) REFERENCES projects(id),
    FOREIGN KEY (grant_id) REFERENCES grants(id)
);
```

#### Invoices Table
```sql
CREATE TABLE invoices (
    id INTEGER PRIMARY KEY,
    invoice_date DATE,
    employee_id INTEGER,
    grant_id INTEGER,
    amount REAL,
    hours_worked REAL,
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    FOREIGN KEY (grant_id) REFERENCES grants(id)
);
```

## Three UI Template Designs

### Template 1: Single-Page Dashboard (RECOMMENDED FOR PROTOTYPE)
**Layout**: Sidebar filters + Main data table + Summary cards at top

**User Flow:**
1. Summary cards show: Total Employees, Active Projects, Monthly Spend, Employees on Leave
2. Left sidebar contains all filters (Grant, Project, Cohort, Status, Position)
3. Main table displays filtered results with sortable columns
4. Click any row to open detail modal
5. Export button generates CSV/Excel of current view

**Pros:**
- Intuitive single-screen interface
- No navigation learning curve
- Fast filtering and searching
- Mobile-responsive

**Cons:**
- Can feel cluttered with many columns
- Less suitable for complex multi-step workflows

**Best For:** Quick lookups, reporting, day-to-day operations

### Template 2: Multi-Tab Dashboard
**Layout**: Horizontal tabs (Employees | Grants | Projects | Invoices) + Detail panels

**User Flow:**
1. Start on "Employees" tab with full employee list
2. Click employee to see right-side detail panel
3. Switch to "Grants" tab to see grant budgets
4. Cross-filtering: Select grant, see which employees are paid by it

**Pros:**
- Clear separation of concerns
- Reduces visual clutter
- Better for focused tasks

**Cons:**
- Requires more clicks to see relationships
- Users might miss data in other tabs

**Best For:** Users who focus on one data type at a time

### Template 3: Hierarchical Drill-Down
**Layout**: Top-level cards → Detail pages → Individual profiles

**User Flow:**
1. Landing page shows large cards: "Fly Project (23 people, $45k/month)"
2. Click card to see project detail page
3. Employee list on project page
4. Click employee to see full profile

**Pros:**
- Story-driven exploration
- Beautiful visual design
- Easy to understand hierarchy
- Great for presentations

**Cons:**
- More clicks to reach specific data
- Harder to compare across categories

**Best For:** Executive reviews, onboarding new users

## Implementation Phases

### Phase 1: Data Model + Basic CRUD (Week 1)
- Set up database schema
- Create Python models using SQLAlchemy
- Build CSV import scripts for existing data
- Basic Flask routes for viewing data

**Deliverable:** Working backend with sample data

### Phase 2: Template 1 Dashboard (Week 2)
- HTML/CSS/JS frontend
- Summary statistics calculations
- Filter UI implementation
- Sortable table with search
- Export to CSV functionality

**Deliverable:** Functional prototype for testing

### Phase 3: Detail Pages (Week 3)
- Employee profile pages with stats
- Grant detail pages with spending charts
- Project detail pages with team roster
- Modal popups for quick views

**Deliverable:** Complete information architecture

### Phase 4: Advanced Features (Week 4)
- Multi-select filtering
- Custom column visibility toggles
- Date range filtering
- Automated invoice import
- Leave request form integration

**Deliverable:** Production-ready v1.0

### Phase 5: Automation & Integration (Ongoing)
- Scheduled imports from existing systems
- Email notifications for leave approvals
- Budget alerts when grants exceed thresholds
- Historical trend analysis

**Deliverable:** Fully automated system

## Data Import Strategy

### Step 1: Consolidate Existing Data
1. Export current employee database to CSV
2. Collect last 6 months of invoices
3. Gather leave/resignation forms
4. Document grant-to-project mappings

### Step 2: Create Import Scripts
```python
# Example: import_employees.py
import pandas as pd
import sqlite3

df = pd.read_csv('employees.csv')
conn = sqlite3.connect('workforce.db')
df.to_sql('employees', conn, if_exists='replace', index=False)
```

### Step 3: Deduplicate & Validate
- Use `bun_utils` for image/file deduplication if needed
- Cross-reference employee IDs across sources
- Flag missing data for manual review

### Step 4: Initial Load
- Run import scripts
- Verify record counts
- Spot-check 10 random employees for accuracy

## Automation Toggle Design

### Manual Mode (Default)
- User clicks "Import Data" button
- System prompts for file selection
- Progress bar shows import status
- Success/error messages displayed

### Automated Mode (Optional)
- Toggle switch in settings: "Enable Auto-Import"
- Configure schedule: Daily at 2 AM / Weekly on Monday / Monthly
- System checks designated folder for new files
- Automatic import with email summary sent to admins

**Implementation:**
```python
# Use APScheduler for Python-based scheduling
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()
scheduler.add_job(import_invoices, 'cron', hour=2, minute=0)
scheduler.start()
```

## Key Features Summary

### Filtering & Search
- **Granular Filters**: Grant, Project, Cohort, Status, Position, Date Range
- **Quick Search**: Type name or employee ID for instant results
- **Saved Filters**: Bookmark common queries (e.g., "Fly Project Active Employees")

### Macro Views
- Total employees per project
- Total spend per grant
- Employees on leave by reason
- Cohort distribution

### Micro Views
- Individual employee profiles with full history
- Grant budget utilization charts
- Project timelines with milestones

### Cross-Dimensional Queries
Examples:
- "Show all Cohort 3 employees paid by Fly Grant who are on leave"
- "List Team Leads working on Retina Project between Jan-Mar 2024"
- "Calculate total cost of MEC project for Q4 invoice"

### Export Capabilities
- Export current view (filtered results)
- Custom column selection
- Formats: CSV, Excel, PDF (future)
- Scheduled reports (future)

## Security & Access Control

### Phase 1 (Prototype): Basic Auth
- Single shared password for all admins
- No individual user accounts

### Phase 2 (Production): Role-Based Access
- Admin: Full read/write access
- Manager: Read-only for their projects
- Viewer: Dashboard-only access
- Implement using Flask-Login

## Sharing & Collaboration

### Option A: Shared Network Drive
- SQLite database file on shared drive (e.g., `Z:\workforce\workforce.db`)
- Each user runs Flask app locally
- Pros: Simple, no server needed
- Cons: Concurrent write conflicts possible

### Option B: Central Server
- Deploy Flask app on internal server
- Users access via browser (`http://workforce-hub.local`)
- Pros: True multi-user support
- Cons: Requires IT setup

### Option C: Portable Executable
- Use PyInstaller to create `.exe`
- Include SQLite database in distribution folder
- Pros: No Python installation needed
- Cons: Database not automatically synced

**Recommendation:** Start with Option A, migrate to Option B after pilot testing.

## Success Metrics

### Quantitative
- Time to answer common questions reduced by 70%
- Invoice processing time reduced by 50%
- Data entry errors reduced by 80%

### Qualitative
- Managers report increased confidence in budget data
- Admins spend less time on manual data reconciliation
- New hires onboard faster with clear employee history

## Future Enhancements (Post-MVP)

1. **Integration with Edit Tracking Script** - Link employee productivity metrics
2. **Predictive Budgeting** - ML model forecasts grant spend
3. **Mobile App** - iOS/Android for on-the-go access
4. **Slack/Teams Bot** - Query data via chat ("How many people on Fly?")
5. **Audit Logging** - Track all changes to employee/grant data
6. **Custom Reports** - Drag-and-drop report builder

## Risks & Mitigations

| Risk | Mitigation |
|------|-----------|
| Data migration errors | Dry-run imports, manual verification checklist |
| User adoption resistance | Extensive training, run parallel to old system for 1 month |
| Scope creep | Strict MVP feature list, future backlog for enhancements |
| Data security breach | Encrypt SQLite database, restrict file permissions |
| Performance with large datasets | Pagination, indexing, eventual PostgreSQL migration |

## Next Steps (For Today)

1. Review this master plan
2. Choose UI template (recommend Template 1 for prototype)
3. Test prototype with sample data
4. Gather 2-3 example CSV files from current systems
5. Provide feedback on data model accuracy
6. Schedule 30-min demo with key stakeholders

## Estimated Timeline

- **Today**: Prototype with sample data (3 hours)
- **This Week**: Import real data, test filtering (5 hours)
- **Next Week**: Detail pages, export functionality (8 hours)
- **Week 3-4**: Automation toggle, production deployment (10 hours)

**Total Effort**: ~26 hours of development + 4 hours of testing/training

---

**Document Version**: 1.0
**Last Updated**: 2025-11-12
**Author**: Workforce Management Hub Project Team
