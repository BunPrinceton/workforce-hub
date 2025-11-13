# Workforce Management Hub - Setup Guide

This guide walks you through setting up the Workforce Management Hub from scratch.

## System Requirements

- **Operating System**: Windows 10/11, macOS 10.14+, or Linux
- **Python**: 3.8 or higher (3.13.5 recommended)
- **RAM**: 4GB minimum, 8GB recommended
- **Disk Space**: 500MB for application + database
- **Browser**: Chrome, Firefox, Safari, or Edge (latest versions)

## Installation Steps

### Step 1: Install Python

**Windows:**
1. Download Python from [python.org](https://python.org)
2. Run installer
3. Check "Add Python to PATH"
4. Click "Install Now"
5. Verify: Open Command Prompt and run `python --version`

**macOS:**
```bash
brew install python3
python3 --version
```

**Linux:**
```bash
sudo apt update
sudo apt install python3 python3-pip
python3 --version
```

### Step 2: Download/Clone the Project

**Option A: Clone from repository (if using version control)**
```bash
cd D:\1337
git clone <repository-url> workforce-management-hub
```

**Option B: Copy from shared drive**
- Copy the entire `workforce-management-hub` folder to your local machine
- Recommended location: `D:\1337\workforce-management-hub`

### Step 3: Create Virtual Environment

Navigate to project folder:
```bash
cd D:\1337\workforce-management-hub
```

Create virtual environment:
```bash
# Windows
python -m venv venv

# macOS/Linux
python3 -m venv venv
```

Activate virtual environment:
```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

You should see `(venv)` at the start of your command prompt.

### Step 4: Install Dependencies

With virtual environment activated:
```bash
pip install -r requirements.txt
```

This installs:
- Flask (web framework)
- Pandas (data processing)
- openpyxl (Excel export)
- APScheduler (automation)
- Other dependencies

### Step 5: Initialize Database

```bash
cd src
python database.py
```

This creates `data/workforce.db` with the required schema.

### Step 6: Load Sample Data (Optional)

**Option A: Via Web Interface**
1. Start the application (see Step 7)
2. Click "Load Sample Data" button in dashboard
3. Refresh page to see data

**Option B: Via Python**
```bash
cd src
python
>>> from database import Database
>>> db = Database("../data/workforce.db")
>>> db.add_sample_data()
>>> exit()
```

### Step 7: Start the Application

```bash
cd src
python app.py
```

You should see:
```
==================================================
Workforce Management Hub
==================================================

Server starting at: http://localhost:5000

Endpoints:
  - Dashboard:     http://localhost:5000
  - API Stats:     http://localhost:5000/api/stats
  - API Employees: http://localhost:5000/api/employees
  - Export CSV:    http://localhost:5000/api/export/csv

Press Ctrl+C to stop the server
==================================================
```

### Step 8: Access Dashboard

Open your browser and navigate to:
```
http://localhost:5000
```

You should see the Workforce Management Hub dashboard.

## First-Time Setup Checklist

- [ ] Python installed and in PATH
- [ ] Project folder downloaded/copied
- [ ] Virtual environment created and activated
- [ ] Dependencies installed via pip
- [ ] Database initialized
- [ ] Sample data loaded (optional)
- [ ] Application starts without errors
- [ ] Dashboard loads in browser
- [ ] Filters and search work
- [ ] Employee detail modal opens
- [ ] Export button downloads CSV

## Post-Setup Configuration

### Configure Data Import Folder

Create the import folder structure:
```bash
cd D:\1337\workforce-management-hub
mkdir data\imports
mkdir data\imports\archive
```

Place your CSV files in `data/imports/` for automatic processing.

### Configure Automation (Optional)

Edit `src/app.py` to enable scheduled imports:

1. Uncomment the scheduler section at the bottom
2. Adjust schedule (daily, weekly, monthly)
3. Restart application

### Set Up Logging

Logs are automatically created at `data/automation.log` when imports run.

To change log level, edit `src/automation.py`:
```python
logging.basicConfig(
    level=logging.DEBUG,  # Change to DEBUG for more detail
    ...
)
```

## Network Deployment (Multi-User)

To allow other users on your network to access the dashboard:

### Step 1: Find Your IP Address

**Windows:**
```bash
ipconfig
```
Look for "IPv4 Address" (e.g., 192.168.1.100)

**macOS/Linux:**
```bash
ifconfig
```

### Step 2: Start Server with Network Access

Edit `src/app.py`, change the last line to:
```python
app.run(debug=True, host='0.0.0.0', port=5000)
```

### Step 3: Configure Firewall

**Windows Firewall:**
1. Open Windows Defender Firewall
2. Click "Advanced settings"
3. Click "Inbound Rules" → "New Rule"
4. Select "Port" → Next
5. TCP, Specific port: 5000 → Next
6. Allow the connection → Next
7. Check all profiles → Next
8. Name: "Workforce Hub" → Finish

**macOS:**
System Preferences → Security & Privacy → Firewall → Firewall Options → Add Python

### Step 4: Share URL with Users

Other users can now access via:
```
http://YOUR-IP-ADDRESS:5000
```

Example: `http://192.168.1.100:5000`

## Troubleshooting Setup Issues

### Python Not Found
**Error**: `python is not recognized as an internal or external command`
**Solution**:
1. Reinstall Python with "Add to PATH" checked
2. Or manually add Python to PATH in System Environment Variables
3. Restart Command Prompt

### Permission Denied
**Error**: `Permission denied when creating database`
**Solution**:
1. Run Command Prompt as Administrator
2. Or choose a different folder with write permissions
3. Check antivirus isn't blocking file creation

### Module Not Found
**Error**: `ModuleNotFoundError: No module named 'flask'`
**Solution**:
1. Ensure virtual environment is activated (look for `(venv)`)
2. Run `pip install -r requirements.txt` again
3. If still fails: `pip install flask pandas openpyxl`

### Port Already in Use
**Error**: `Address already in use: Port 5000`
**Solution**:
1. Change port in `src/app.py`: `app.run(..., port=5001)`
2. Or find and kill process using port 5000:
   - Windows: `netstat -ano | findstr :5000` then `taskkill /PID <pid> /F`
   - Mac/Linux: `lsof -ti:5000 | xargs kill`

### Database Locked
**Error**: `database is locked`
**Solution**:
1. Close all other instances of the application
2. Delete `data/workforce.db-journal` if it exists
3. Restart application

### Browser Shows "Cannot Connect"
**Solution**:
1. Verify Flask server is running (check terminal)
2. Check URL is exactly `http://localhost:5000`
3. Try different browser
4. Check firewall/antivirus isn't blocking localhost connections

### Sample Data Not Loading
**Solution**:
1. Check browser console (F12) for errors
2. Verify `POST /api/initialize-sample-data` returns success
3. Try manual Python method (see Step 6 Option B)
4. Check database file exists and has write permissions

## Updating the Application

When you receive updates:

1. **Backup your database:**
   ```bash
   copy data\workforce.db data\workforce_backup.db
   ```

2. **Deactivate virtual environment:**
   ```bash
   deactivate
   ```

3. **Update files:**
   - Copy new files over existing ones
   - Or run `git pull` if using version control

4. **Reactivate and update dependencies:**
   ```bash
   venv\Scripts\activate
   pip install -r requirements.txt --upgrade
   ```

5. **Restart application:**
   ```bash
   cd src
   python app.py
   ```

## Uninstalling

To completely remove the application:

1. **Deactivate virtual environment:**
   ```bash
   deactivate
   ```

2. **Delete project folder:**
   ```bash
   rmdir /s D:\1337\workforce-management-hub
   ```

3. **Optional: Uninstall Python** (if not used for other projects)

## Getting Help

**Check logs:**
- Application errors: Terminal/Command Prompt output
- Import errors: `data/automation.log`
- Browser errors: Browser console (F12)

**Common issues:**
- See TROUBLESHOOTING section above
- See `README.md` for feature-specific help
- See `MASTER_PLAN.md` for architecture details

**Contact:**
- Project administrator for access/permission issues
- IT support for network/firewall issues

---

**Last Updated**: 2025-11-12
**Version**: 1.0.0
