# Data Import Guide

Complete guide to importing your existing employee, grant, project, and invoice data.

## Overview

The system supports importing data from CSV files. You can:
1. **Manual Import**: Run import script on-demand
2. **Automated Import**: Schedule imports to run daily/weekly/monthly
3. **Deduplicate Forms**: Combine multiple leave/resignation forms

## CSV File Formats

### Employees CSV

**Filename**: `employees.csv` or `employee_data*.csv`

**Required Columns**:
- `employee_id` - Unique identifier (e.g., EMP001, 12345)
- `first_name` - Employee first name
- `last_name` - Employee last name

**Optional Columns**:
- `email` - Email address
- `position` - OIC, TL, or Agent (defaults to Agent)
- `cohort` - Hiring cohort number (1, 2, 3, 4...)
- `hire_date` - Date hired (YYYY-MM-DD format)
- `employment_status` - Active, Temp Leave, or Resigned (defaults to Active)
- `leave_reason` - Reason for leave if applicable
- `leave_start_date` - Leave start date (YYYY-MM-DD)
- `leave_end_date` - Expected return date (YYYY-MM-DD)
- `notes` - Additional information

**Example**:
```csv
employee_id,first_name,last_name,email,position,cohort,hire_date,employment_status,leave_reason,leave_start_date,leave_end_date,notes
EMP001,Sarah,Johnson,sarah.j@example.com,OIC,1,2023-01-15,Active,,,,Operations manager
EMP002,Michael,Chen,michael.c@example.com,TL,1,2023-01-15,Active,,,,Team lead for Fly project
EMP003,Emily,Rodriguez,emily.r@example.com,Agent,2,2023-06-01,Active,,,,Data annotator
EMP004,David,Kim,david.k@example.com,Agent,2,2023-06-01,Temp Leave,Maternity,2024-10-01,2025-01-15,Expected return Jan 2025
EMP005,Jessica,Williams,jessica.w@example.com,TL,2,2023-06-01,Resigned,Career change,2024-05-20,,Left for industry position
```

**Tips**:
- Employee IDs must be unique
- Dates must be YYYY-MM-DD format (2024-11-12, not 11/12/2024)
- Leave columns can be empty for active employees
- Use `INSERT OR REPLACE` logic - safe to re-import to update records

### Grants CSV

**Filename**: `grants.csv` or `grant_data*.csv`

**Required Columns**:
- `grant_id` - Unique grant identifier (e.g., U24FLY001)
- `grant_name` - Descriptive name

**Optional Columns**:
- `total_amount` - Total grant budget (numeric, no $ or commas)
- `amount_used` - Amount spent so far (defaults to 0)
- `start_date` - Grant start date (YYYY-MM-DD)
- `end_date` - Grant end date (YYYY-MM-DD)
- `description` - Grant description

**Example**:
```csv
grant_id,grant_name,total_amount,amount_used,start_date,end_date,description
U24FLY001,Fly Project Grant,500000,125000,2024-01-01,2026-12-31,Primary funding for Fly project research
U24RET002,Retina Project Grant,750000,200000,2023-06-01,2026-05-31,Retina imaging and analysis
U24MEC003,MEC Project Grant,300000,75000,2024-03-01,2025-12-31,MEC data collection
```

**Tips**:
- Import grants before importing invoices (invoices reference grant IDs)
- Amount fields should be numeric only: `500000` not `$500,000`
- Safe to re-import to update budgets

### Projects CSV

**Filename**: `projects.csv` or `project_data*.csv`

**Required Columns**:
- `project_id` - Short project code (e.g., FLY, RET, MEC)
- `project_name` - Full project name

**Optional Columns**:
- `description` - Project description
- `priorities` - Current priorities
- `future_ideas` - Future enhancement ideas

**Example**:
```csv
project_id,project_name,description,priorities,future_ideas
FLY,Fly Project,Neural connectivity mapping in Drosophila,Complete dataset collection by Q2 2025,Expand to larval stages
RET,Retina Project,Retinal ganglion cell analysis,Improve segmentation accuracy,3D reconstruction pipeline
MEC,MEC Project,Mouse entorhinal cortex mapping,Validate manual annotations,Automated quality control
CA3,CA3 Project,Hippocampal CA3 region study,Complete tracing tasks,Cross-species comparison
```

**Tips**:
- Keep project_id short (2-5 characters) for easy filtering
- Use descriptive project_name for dashboard display

### Invoices CSV

**Filename**: `invoices.csv` or `invoice_data*.csv`

**Required Columns**:
- `invoice_date` - Date of invoice (YYYY-MM-DD)
- `employee_id` - Must match existing employee in database
- `grant_id` - Must match existing grant in database
- `amount` - Dollar amount (numeric, no $ or commas)
- `hours_worked` - Hours worked this period

**Example**:
```csv
invoice_date,employee_id,grant_id,amount,hours_worked
2024-11-30,EMP001,U24FLY001,8500,160
2024-11-30,EMP002,U24FLY001,5200,160
2024-11-30,EMP003,U24RET002,5400,160
2024-10-31,EMP001,U24FLY001,8500,160
2024-10-31,EMP002,U24FLY001,5200,160
```

**Tips**:
- Import employees and grants BEFORE invoices
- One row per employee per month per grant
- Employee and grant IDs must already exist in database
- Amount should match: `8500` not `$8,500.00`

### Assignments CSV (Advanced)

**Filename**: `assignments.csv`

Links employees to projects and grants (many-to-many relationships).

**Required Columns**:
- `employee_id` - Must exist in employees table
- `project_id` - Must exist in projects table
- `grant_id` - Must exist in grants table

**Optional Columns**:
- `production_date` - Date admitted to production dataset (YYYY-MM-DD)
- `start_date` - Assignment start date
- `end_date` - Assignment end date (empty if current)
- `is_active` - 1 for active, 0 for ended (defaults to 1)

**Example**:
```csv
employee_id,project_id,grant_id,production_date,start_date,end_date,is_active
EMP001,FLY,U24FLY001,2023-02-01,2023-02-01,,1
EMP002,FLY,U24FLY001,2023-07-01,2023-06-15,,1
EMP003,MEC,U24FLY001,2024-03-01,2024-03-01,,1
EMP004,RET,U24RET002,2023-07-15,2023-06-15,2024-10-01,0
```

**Note**: This is typically auto-generated from invoice data, but can be imported manually for historical project assignments.

## Import Order

**Always import in this order:**
1. Grants (referenced by invoices and assignments)
2. Projects (referenced by assignments)
3. Employees (referenced by invoices and assignments)
4. Assignments (optional - links employees to projects/grants)
5. Invoices (requires employees and grants to exist)

## Manual Import Process

### Step 1: Prepare Your CSV Files

1. Export data from your current systems
2. Rename files to match patterns above
3. Verify column names match exactly (case-sensitive)
4. Check date formats (YYYY-MM-DD required)
5. Remove $ symbols and commas from numeric fields
6. Save as CSV (UTF-8 encoding)

### Step 2: Place Files in Import Folder

```bash
copy employees.csv D:\1337\workforce-management-hub\data\imports\
copy grants.csv D:\1337\workforce-management-hub\data\imports\
copy projects.csv D:\1337\workforce-management-hub\data\imports\
copy invoices.csv D:\1337\workforce-management-hub\data\imports\
```

### Step 3: Run Import Script

```bash
cd D:\1337\workforce-management-hub\src
python automation.py
```

### Step 4: Select Option

```
Workforce Management Hub - Data Importer
==================================================

Options:
1. Scan and import all files from import folder
2. Import specific employees CSV
3. Import specific invoices CSV
4. Run automated import (for testing scheduler)

Enter choice (1-4): 1
```

### Step 5: Review Results

The script will show:
```
Import Results:
{
  "employees": {
    "success": true,
    "imported": 50,
    "errors": []
  },
  "grants": {
    "success": true,
    "imported": 4,
    "errors": []
  },
  "projects": {
    "success": true,
    "imported": 4,
    "errors": []
  },
  "invoices": {
    "success": true,
    "imported": 150,
    "errors": []
  }
}
```

**Files are automatically moved to** `data/imports/archive/` with timestamp.

### Step 6: Verify in Dashboard

1. Open `http://localhost:5000`
2. Check summary statistics at top
3. Search for specific employees to verify data
4. Check invoices are showing correct amounts

## Automated Import Setup

Enable scheduled imports to automatically process new files.

### Step 1: Edit App Configuration

Open `src/app.py` and add at the bottom (before `if __name__ == '__main__':`):

```python
from apscheduler.schedulers.background import BackgroundScheduler
from automation import run_automated_import

# Create scheduler
scheduler = BackgroundScheduler()

# Schedule import job
scheduler.add_job(
    run_automated_import,
    'cron',
    hour=2,
    minute=0
)

# Start scheduler
scheduler.start()
```

### Step 2: Choose Schedule

**Daily at 2 AM:**
```python
scheduler.add_job(run_automated_import, 'cron', hour=2, minute=0)
```

**Weekly on Monday at 2 AM:**
```python
scheduler.add_job(run_automated_import, 'cron', day_of_week='mon', hour=2, minute=0)
```

**Monthly on 1st at 2 AM:**
```python
scheduler.add_job(run_automated_import, 'cron', day=1, hour=2, minute=0)
```

**Every 6 hours:**
```python
scheduler.add_job(run_automated_import, 'interval', hours=6)
```

### Step 3: Restart Application

```bash
cd src
python app.py
```

Application now checks `data/imports/` folder on schedule and automatically imports new files.

### Step 4: Monitor Logs

Check `data/automation.log` for import results:

```
2025-11-12 02:00:15 - INFO - ==================================================
2025-11-12 02:00:15 - INFO - Starting automated import process
2025-11-12 02:00:15 - INFO - ==================================================
2025-11-12 02:00:15 - INFO - Scanning for new import files...
2025-11-12 02:00:16 - INFO - Found employees file: employees_20251112.csv
2025-11-12 02:00:16 - INFO - Successfully imported 52 employees
2025-11-12 02:00:17 - INFO - ==================================================
```

## Deduplicating Leave/Resignation Forms

If you have multiple redundant forms tracking leave and resignations:

### Step 1: Prepare Form CSVs

Each form CSV should have:
```csv
employee_id,status,reason,leave_start_date,leave_end_date
EMP001,Temp Leave,Maternity,2024-10-01,2025-01-15
EMP002,Resigned,Career change,2024-05-20,
```

**Columns**:
- `employee_id` - Must match employees in database
- `status` - "Temp Leave" or "Resigned"
- `reason` - Reason for leave/resignation
- `leave_start_date` - Start date
- `leave_end_date` - End date (empty for resignations)

### Step 2: Place All Forms in Folder

```bash
mkdir D:\1337\workforce-management-hub\data\forms
copy form1.csv D:\1337\workforce-management-hub\data\forms\
copy form2.csv D:\1337\workforce-management-hub\data\forms\
copy form3.csv D:\1337\workforce-management-hub\data\forms\
```

### Step 3: Run Deduplication

Edit `src/automation.py` and add at bottom:

```python
if __name__ == "__main__":
    importer = DataImporter()
    result = importer.deduplicate_leave_forms('../data/forms')
    print(json.dumps(result, indent=2))
```

Run:
```bash
cd src
python automation.py
```

Script combines all forms, removes duplicates (keeping latest entry per employee), and updates database.

## Troubleshooting Import Issues

### Error: "Employee EMP123 not found"
**Cause**: Invoice references employee that doesn't exist in database
**Solution**:
1. Import employees CSV first
2. Verify employee_id matches exactly in both files
3. Check for extra spaces or different case

### Error: "Grant U24ABC not found"
**Cause**: Invoice references grant that doesn't exist
**Solution**:
1. Import grants CSV first
2. Verify grant_id matches exactly
3. Check spelling and case

### Error: "Could not convert string to float"
**Cause**: Amount field contains non-numeric characters
**Solution**:
1. Remove $ symbols: `$8,500` → `8500`
2. Remove commas: `8,500` → `8500`
3. Use decimal point for cents: `8500.50`

### Error: "time data does not match format"
**Cause**: Date not in YYYY-MM-DD format
**Solution**:
1. Convert dates: `11/12/2024` → `2024-11-12`
2. Excel formula: `=TEXT(A1,"YYYY-MM-DD")`
3. Ensure no times included: `2024-11-12 10:30:00` → `2024-11-12`

### Import Succeeds but No Data Shows
**Check**:
1. Refresh browser
2. Clear filters in dashboard
3. Check row count: `SELECT COUNT(*) FROM employees`
4. Verify CSV wasn't empty

### Duplicate Employees
**Cause**: Different employee_id values for same person
**Solution**:
1. Standardize IDs before import: always use EMP001, never Emp001 or emp001
2. Or manually update database to merge duplicates

### Some Records Imported, Others Failed
**Check**: `data/automation.log` for specific errors per row
**Common issues**:
- Missing required fields
- Invalid foreign keys
- Date format issues on specific rows

## Best Practices

1. **Always backup database before large imports**
   ```bash
   copy data\workforce.db data\workforce_backup_20251112.db
   ```

2. **Test with small sample first**
   - Import 5-10 records
   - Verify they look correct in dashboard
   - Then import full dataset

3. **Use consistent formats**
   - Standardize employee ID format (EMP001 vs 1234)
   - Always use YYYY-MM-DD for dates
   - Use same position names (TL not "Team Lead")

4. **Keep source files**
   - Don't delete original exports
   - Archive in `data/imports/archive/YYYYMMDD/`
   - Helps debug issues later

5. **Document transformations**
   - If you modify exports, note what changed
   - Keep a README in imports folder
   - Helps next person who imports

6. **Schedule during off-hours**
   - Run imports at 2 AM when no one is using system
   - Avoid imports during business hours if possible

7. **Monitor logs regularly**
   - Check `data/automation.log` weekly
   - Set up alerts if errors occur
   - Review import counts for anomalies

## Next Steps

- See `docs/SETUP_GUIDE.md` for configuration help
- See `docs/QUICKSTART.md` for basic usage
- See `MASTER_PLAN.md` for system architecture

---

**Last Updated**: 2025-11-12
**Version**: 1.0.0
