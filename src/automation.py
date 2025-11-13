"""
Automation module for scheduled data imports
Supports both manual and automated modes
"""
import os
import json
import csv
import pandas as pd
from datetime import datetime
from pathlib import Path
from database import Database
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('../data/automation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DataImporter:
    def __init__(self, db_path='../data/workforce.db', import_folder='../data/imports'):
        self.db = Database(db_path)
        self.import_folder = Path(import_folder)
        self.import_folder.mkdir(parents=True, exist_ok=True)

    def import_employees_csv(self, csv_path):
        """Import employees from CSV file"""
        logger.info(f"Importing employees from {csv_path}")

        try:
            df = pd.read_csv(csv_path)
            conn = self.db.get_connection()
            cursor = conn.cursor()

            imported = 0
            errors = []

            for idx, row in df.iterrows():
                try:
                    cursor.execute("""
                        INSERT OR REPLACE INTO employees
                        (employee_id, first_name, last_name, email, position, cohort,
                         hire_date, employment_status, leave_reason, leave_start_date, leave_end_date, notes)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        row.get('employee_id'),
                        row.get('first_name'),
                        row.get('last_name'),
                        row.get('email'),
                        row.get('position', 'Agent'),
                        row.get('cohort'),
                        row.get('hire_date'),
                        row.get('employment_status', 'Active'),
                        row.get('leave_reason'),
                        row.get('leave_start_date'),
                        row.get('leave_end_date'),
                        row.get('notes')
                    ))
                    imported += 1
                except Exception as e:
                    errors.append(f"Row {idx}: {str(e)}")

            conn.commit()
            conn.close()

            logger.info(f"Successfully imported {imported} employees")
            if errors:
                logger.warning(f"Encountered {len(errors)} errors during import")

            return {
                'success': True,
                'imported': imported,
                'errors': errors
            }

        except Exception as e:
            logger.error(f"Error importing employees: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    def import_invoices_csv(self, csv_path):
        """Import invoices from CSV file"""
        logger.info(f"Importing invoices from {csv_path}")

        try:
            df = pd.read_csv(csv_path)
            conn = self.db.get_connection()
            cursor = conn.cursor()

            imported = 0
            errors = []

            for idx, row in df.iterrows():
                try:
                    # Get employee ID from database
                    cursor.execute("SELECT id FROM employees WHERE employee_id = ?", (row.get('employee_id'),))
                    emp_result = cursor.fetchone()
                    if not emp_result:
                        errors.append(f"Row {idx}: Employee {row.get('employee_id')} not found")
                        continue

                    # Get grant ID from database
                    cursor.execute("SELECT id FROM grants WHERE grant_id = ?", (row.get('grant_id'),))
                    grant_result = cursor.fetchone()
                    if not grant_result:
                        errors.append(f"Row {idx}: Grant {row.get('grant_id')} not found")
                        continue

                    cursor.execute("""
                        INSERT INTO invoices (invoice_date, employee_id, grant_id, amount, hours_worked)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        row.get('invoice_date'),
                        emp_result['id'],
                        grant_result['id'],
                        row.get('amount'),
                        row.get('hours_worked')
                    ))
                    imported += 1
                except Exception as e:
                    errors.append(f"Row {idx}: {str(e)}")

            conn.commit()
            conn.close()

            logger.info(f"Successfully imported {imported} invoices")
            if errors:
                logger.warning(f"Encountered {len(errors)} errors during import")

            return {
                'success': True,
                'imported': imported,
                'errors': errors
            }

        except Exception as e:
            logger.error(f"Error importing invoices: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    def import_grants_csv(self, csv_path):
        """Import grants from CSV file"""
        logger.info(f"Importing grants from {csv_path}")

        try:
            df = pd.read_csv(csv_path)
            conn = self.db.get_connection()
            cursor = conn.cursor()

            imported = 0
            errors = []

            for idx, row in df.iterrows():
                try:
                    cursor.execute("""
                        INSERT OR REPLACE INTO grants
                        (grant_id, grant_name, total_amount, amount_used, start_date, end_date, description)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        row.get('grant_id'),
                        row.get('grant_name'),
                        row.get('total_amount'),
                        row.get('amount_used', 0),
                        row.get('start_date'),
                        row.get('end_date'),
                        row.get('description')
                    ))
                    imported += 1
                except Exception as e:
                    errors.append(f"Row {idx}: {str(e)}")

            conn.commit()
            conn.close()

            logger.info(f"Successfully imported {imported} grants")
            if errors:
                logger.warning(f"Encountered {len(errors)} errors during import")

            return {
                'success': True,
                'imported': imported,
                'errors': errors
            }

        except Exception as e:
            logger.error(f"Error importing grants: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    def import_projects_csv(self, csv_path):
        """Import projects from CSV file"""
        logger.info(f"Importing projects from {csv_path}")

        try:
            df = pd.read_csv(csv_path)
            conn = self.db.get_connection()
            cursor = conn.cursor()

            imported = 0
            errors = []

            for idx, row in df.iterrows():
                try:
                    cursor.execute("""
                        INSERT OR REPLACE INTO projects
                        (project_id, project_name, description, priorities, future_ideas)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        row.get('project_id'),
                        row.get('project_name'),
                        row.get('description'),
                        row.get('priorities'),
                        row.get('future_ideas')
                    ))
                    imported += 1
                except Exception as e:
                    errors.append(f"Row {idx}: {str(e)}")

            conn.commit()
            conn.close()

            logger.info(f"Successfully imported {imported} projects")
            if errors:
                logger.warning(f"Encountered {len(errors)} errors during import")

            return {
                'success': True,
                'imported': imported,
                'errors': errors
            }

        except Exception as e:
            logger.error(f"Error importing projects: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    def scan_and_import_all(self):
        """Scan import folder and import all CSV files"""
        logger.info("Scanning for new import files...")

        results = {
            'employees': None,
            'invoices': None,
            'grants': None,
            'projects': None
        }

        # Look for specific file patterns
        patterns = {
            'employees': ['employees*.csv', 'employee_data*.csv'],
            'invoices': ['invoices*.csv', 'invoice_data*.csv'],
            'grants': ['grants*.csv', 'grant_data*.csv'],
            'projects': ['projects*.csv', 'project_data*.csv']
        }

        for data_type, patterns_list in patterns.items():
            for pattern in patterns_list:
                files = list(self.import_folder.glob(pattern))
                if files:
                    # Import the most recent file
                    latest_file = max(files, key=lambda f: f.stat().st_mtime)
                    logger.info(f"Found {data_type} file: {latest_file}")

                    if data_type == 'employees':
                        results['employees'] = self.import_employees_csv(latest_file)
                    elif data_type == 'invoices':
                        results['invoices'] = self.import_invoices_csv(latest_file)
                    elif data_type == 'grants':
                        results['grants'] = self.import_grants_csv(latest_file)
                    elif data_type == 'projects':
                        results['projects'] = self.import_projects_csv(latest_file)

                    # Move processed file to archive
                    archive_folder = self.import_folder / 'archive'
                    archive_folder.mkdir(exist_ok=True)
                    archive_path = archive_folder / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{latest_file.name}"
                    latest_file.rename(archive_path)
                    logger.info(f"Archived file to {archive_path}")

                    break

        return results

    def deduplicate_leave_forms(self, forms_folder):
        """
        Process multiple leave/resignation forms and deduplicate entries
        """
        logger.info("Processing leave and resignation forms...")

        all_forms = []

        # Scan for form files
        for form_file in Path(forms_folder).glob('*.csv'):
            try:
                df = pd.read_csv(form_file)
                all_forms.append(df)
                logger.info(f"Loaded {len(df)} entries from {form_file}")
            except Exception as e:
                logger.error(f"Error reading {form_file}: {str(e)}")

        if not all_forms:
            return {'success': False, 'error': 'No forms found'}

        # Combine all forms
        combined = pd.concat(all_forms, ignore_index=True)

        # Deduplicate based on employee_id and leave_start_date
        deduplicated = combined.drop_duplicates(subset=['employee_id', 'leave_start_date'], keep='last')

        logger.info(f"Combined {len(combined)} entries, deduplicated to {len(deduplicated)}")

        # Update database
        conn = self.db.get_connection()
        cursor = conn.cursor()

        updated = 0
        errors = []

        for idx, row in deduplicated.iterrows():
            try:
                cursor.execute("""
                    UPDATE employees
                    SET employment_status = ?,
                        leave_reason = ?,
                        leave_start_date = ?,
                        leave_end_date = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE employee_id = ?
                """, (
                    row.get('status', 'Temp Leave'),
                    row.get('reason'),
                    row.get('leave_start_date'),
                    row.get('leave_end_date'),
                    row.get('employee_id')
                ))
                updated += 1
            except Exception as e:
                errors.append(f"Row {idx}: {str(e)}")

        conn.commit()
        conn.close()

        logger.info(f"Updated {updated} employee records")

        return {
            'success': True,
            'processed': len(combined),
            'deduplicated': len(deduplicated),
            'updated': updated,
            'errors': errors
        }


def run_automated_import():
    """Main function for automated imports (called by scheduler)"""
    logger.info("=" * 50)
    logger.info("Starting automated import process")
    logger.info("=" * 50)

    importer = DataImporter()
    results = importer.scan_and_import_all()

    # Log summary
    logger.info("\n--- Import Summary ---")
    for data_type, result in results.items():
        if result:
            if result.get('success'):
                logger.info(f"{data_type.capitalize()}: {result.get('imported', 0)} records imported")
            else:
                logger.error(f"{data_type.capitalize()}: Import failed - {result.get('error')}")

    logger.info("=" * 50)
    logger.info("Automated import process completed")
    logger.info("=" * 50)

    return results


if __name__ == "__main__":
    # For manual testing
    print("Workforce Management Hub - Data Importer")
    print("=" * 50)

    importer = DataImporter()

    print("\nOptions:")
    print("1. Scan and import all files from import folder")
    print("2. Import specific employees CSV")
    print("3. Import specific invoices CSV")
    print("4. Run automated import (for testing scheduler)")

    choice = input("\nEnter choice (1-4): ")

    if choice == "1":
        results = importer.scan_and_import_all()
        print("\nImport Results:")
        print(json.dumps(results, indent=2))

    elif choice == "2":
        path = input("Enter path to employees CSV: ")
        result = importer.import_employees_csv(path)
        print("\nImport Result:")
        print(json.dumps(result, indent=2))

    elif choice == "3":
        path = input("Enter path to invoices CSV: ")
        result = importer.import_invoices_csv(path)
        print("\nImport Result:")
        print(json.dumps(result, indent=2))

    elif choice == "4":
        results = run_automated_import()
        print("\nAutomated Import Results:")
        print(json.dumps(results, indent=2))

    else:
        print("Invalid choice")
