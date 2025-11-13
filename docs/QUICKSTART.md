# Quick Start Guide - 5 Minutes to Running Dashboard

Get the Workforce Management Hub running in 5 minutes.

## Prerequisites Check

Do you have Python installed?
```bash
python --version
```

If you see "Python 3.8" or higher → Continue below
If you see an error → [Install Python first](https://python.org) then come back

## 3-Step Setup

### 1. Install Dependencies (2 minutes)

```bash
cd D:\1337\workforce-management-hub
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Start Application (30 seconds)

```bash
cd src
python app.py
```

### 3. Open Dashboard (30 seconds)

Open browser to: **http://localhost:5000**

Click **"Load Sample Data"** button in top-right corner

Done! You now have a working dashboard with 12 sample employees.

## Quick Tour (2 minutes)

### Try These Actions:

1. **Search for an employee**
   - Type "Sarah" in the search box
   - Click her name to see full profile

2. **Filter by project**
   - Select "Fly Project" from Project dropdown
   - See 7 employees working on Fly

3. **Find people on leave**
   - Select "Temp Leave" from Status dropdown
   - See 1 person on maternity leave

4. **Export data**
   - Keep "Fly Project" selected
   - Click "Export Current View"
   - CSV downloads to your Downloads folder

5. **View statistics**
   - Look at cards at top: 11 Active, 1 On Leave, 4 Projects, $27k spend

## Next Steps

**Start using with your real data:**
1. See `docs/IMPORTING_DATA.md` for CSV format examples
2. Place your CSV files in `data/imports/` folder
3. Run `python automation.py` from `src/` folder

**Customize the interface:**
1. Edit `static/style.css` to change colors
2. Edit `templates/dashboard.html` to add/remove fields
3. Restart application to see changes

**Share with team:**
1. See `docs/SETUP_GUIDE.md` "Network Deployment" section
2. Or copy entire folder to shared drive

## Common First-Time Issues

**Can't access localhost:5000**
→ Check terminal shows "Running on http://127.0.0.1:5000"
→ Try `http://127.0.0.1:5000` instead

**Sample data button doesn't work**
→ Open browser console (F12)
→ Check for errors in Console tab
→ Try refreshing page

**Page looks broken**
→ Clear browser cache (Ctrl+Shift+Delete)
→ Try different browser

**Need help?**
→ See full `docs/SETUP_GUIDE.md`
→ Or contact project admin

---

That's it! You're ready to use the Workforce Management Hub.
