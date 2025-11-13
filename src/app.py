"""
Flask application for Workforce Management Hub
"""
from flask import Flask, render_template, jsonify, request, send_file
from database import Database
import csv
import io
from datetime import datetime

app = Flask(__name__, template_folder='../templates', static_folder='../static')
db = Database("../data/workforce.db")

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/stats')
def get_stats():
    """Get dashboard statistics"""
    stats = db.get_dashboard_stats()
    return jsonify(stats)

@app.route('/api/employees')
def get_employees():
    """Get employees with optional filters"""
    filters = {}

    if request.args.get('status'):
        filters['status'] = request.args.get('status')
    if request.args.get('cohort'):
        filters['cohort'] = int(request.args.get('cohort'))
    if request.args.get('position'):
        filters['position'] = request.args.get('position')

    employees = db.get_all_employees(filters)
    return jsonify(employees)

@app.route('/api/employees/<employee_id>')
def get_employee(employee_id):
    """Get single employee details"""
    employee = db.get_employee_by_id(employee_id)
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    stats = db.get_employee_stats(employee_id)
    return jsonify({
        'employee': employee,
        'stats': stats
    })

@app.route('/api/grants')
def get_grants():
    """Get all grants"""
    grants = db.get_all_grants()
    return jsonify(grants)

@app.route('/api/grants/<grant_id>/employees')
def get_grant_employees(grant_id):
    """Get employees paid by specific grant"""
    employees = db.get_employees_by_grant(grant_id)
    return jsonify(employees)

@app.route('/api/projects')
def get_projects():
    """Get all projects"""
    projects = db.get_all_projects()
    return jsonify(projects)

@app.route('/api/projects/<project_id>/employees')
def get_project_employees(project_id):
    """Get employees working on specific project"""
    employees = db.get_employees_by_project(project_id)
    return jsonify(employees)

@app.route('/api/export/csv')
def export_csv():
    """Export filtered employees to CSV"""
    filters = {}

    if request.args.get('status'):
        filters['status'] = request.args.get('status')
    if request.args.get('cohort'):
        filters['cohort'] = int(request.args.get('cohort'))
    if request.args.get('position'):
        filters['position'] = request.args.get('position')

    employees = db.get_all_employees(filters)

    # Create CSV in memory
    output = io.StringIO()
    if employees:
        fieldnames = list(employees[0].keys())
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(employees)

    # Convert to bytes
    output.seek(0)
    bytes_output = io.BytesIO()
    bytes_output.write(output.getvalue().encode('utf-8'))
    bytes_output.seek(0)

    filename = f"employees_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    return send_file(
        bytes_output,
        mimetype='text/csv',
        as_attachment=True,
        download_name=filename
    )

@app.route('/api/complex-query')
def complex_query():
    """
    Handle complex cross-dimensional queries
    Examples:
    - /api/complex-query?project=FLY&grant=U24FLY001
    - /api/complex-query?project=FLY&status=Active&cohort=3
    """
    conn = db.get_connection()
    cursor = conn.cursor()

    query = """
        SELECT DISTINCT e.*,
               p.project_name,
               p.project_id,
               g.grant_name,
               g.grant_id,
               a.production_date,
               a.start_date
        FROM employees e
        LEFT JOIN assignments a ON e.id = a.employee_id AND a.is_active = 1
        LEFT JOIN projects p ON a.project_id = p.id
        LEFT JOIN grants g ON a.grant_id = g.id
        WHERE 1=1
    """
    params = []

    if request.args.get('project'):
        query += " AND p.project_id = ?"
        params.append(request.args.get('project'))

    if request.args.get('grant'):
        query += " AND g.grant_id = ?"
        params.append(request.args.get('grant'))

    if request.args.get('status'):
        query += " AND e.employment_status = ?"
        params.append(request.args.get('status'))

    if request.args.get('cohort'):
        query += " AND e.cohort = ?"
        params.append(int(request.args.get('cohort')))

    if request.args.get('position'):
        query += " AND e.position = ?"
        params.append(request.args.get('position'))

    query += " ORDER BY e.last_name, e.first_name"

    cursor.execute(query, params)
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify(results)

@app.route('/api/initialize-sample-data', methods=['POST'])
def initialize_sample_data():
    """Initialize database with sample data (for testing)"""
    try:
        db.add_sample_data()
        return jsonify({'success': True, 'message': 'Sample data added successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    # Initialize database on startup
    print("Initializing database...")
    db.init_database()

    print("=" * 50)
    print("Workforce Management Hub")
    print("=" * 50)
    print("\nServer starting at: http://localhost:5001")
    print("\nEndpoints:")
    print("  - Dashboard:     http://localhost:5001")
    print("  - API Stats:     http://localhost:5001/api/stats")
    print("  - API Employees: http://localhost:5001/api/employees")
    print("  - Export CSV:    http://localhost:5001/api/export/csv")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 50)

    app.run(debug=True, host='0.0.0.0', port=5001)
