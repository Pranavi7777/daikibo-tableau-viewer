# Daikibo Tableau + Flask Viewer

An end-to-end demo that pairs a Tableau packaged workbook (`Book1.twbx`) with a lightweight Flask site so teammates can register, log in, and explore the visualisations plus supporting assets from any browser.

---

## ✨ Features

| Area | Details |
| --- | --- |
| Authentication | Register → login → logout flow backed by Flask sessions and hashed credentials in `instance/users.json` |
| Tableau assets | Embedded dashboard iframe (optional) + downloadable packaged workbook |
| Local gallery | Automatically displays every PNG/JPG in `images/` so screenshots are viewable without Tableau |
| Secure downloads | Workbook download endpoint restricted to authenticated users |
| Configurable embed | Point `TABLEAU_VIEW_URL` at Tableau Public/Server to surface the live viz inside the app |

---

## 🏗 Architecture

- **Frontend:** Jinja templates (`dashboard.html`, `login.html`, `register.html`) styled with `static/style.css`. The dashboard shows the signed-in user, flash alerts, Tableau iframe, and preview gallery.
- **Backend:** `app.py` hosts all routes: auth, workbook download, and preview image serving. Users are persisted as password hashes using Werkzeug helpers.
- **Data:** `daikibo-telemetry-data.json` (industrial IoT telemetry) is embedded inside `Book1.twbx`, keeping Tableau offline-friendly while still providing the raw JSON under `daikibo-telemetry-data.json/` for reference.

---

## 📊 Tableau Highlights

- **Sheet 1 – Unhealthy by Factory:** Seiko and Shenzhen record the highest unhealthy scores, while Berlin is healthiest.  
  ![Sheet 1](images/Unhealthy%20by%20Factory.jpg)
- **Sheet 2 – Unhealthy by Device Type:** LaserWelder and LaserCutter dominate the issue count, revealing maintenance priorities.  
  ![Sheet 2](images/Unhealthy%20by%20device.jpg)
- **Dashboard 1 – Combined View:** Stacked layout (factory overview on top, device breakdown below) used inside Tableau and in the Flask iframe.  
  ![Dashboard](images/dashboard.JPG)

---

## 📁 Project Layout

```
visualization/
├── app.py                     # Flask factory + auth routes
├── run.py                     # Entry point
├── requirements.txt
├── Book1.twbx                 # Tableau packaged workbook (data + viz)
├── daikibo-telemetry-data.json/
│   └── daikibo-telemetry-data.json
├── images/
│   ├── Unhealthy by Factory.jpg
│   ├── Unhealthy by device.jpg
│   └── dashboard.JPG
├── templates/
│   ├── dashboard.html
│   ├── login.html
│   └── register.html
├── static/style.css
└── instance/users.json        # Created after first registration
```

---

## 🚀 Getting Started

### 1. Install dependencies
```powershell
"C:/Users/My world/Documents/visualization/.venv/Scripts/python.exe" -m pip install -r requirements.txt
```

### 2. (Optional) Set environment variables
```powershell
$env:FLASK_SECRET_KEY="replace-with-strong-secret"
$env:TABLEAU_VIEW_URL="https://public.tableau.com/views/your-workbook/your-sheet?:showVizHome=no"
$env:PORT="5055"
```
If `TABLEAU_VIEW_URL` is blank, the dashboard still renders screenshots and the workbook download card.

### 3. Run locally
```powershell
"C:/Users/My world/Documents/visualization/.venv/Scripts/python.exe" run.py
```
Visit `http://127.0.0.1:5000` (or whichever port you set).

---

## 🔐 Auth Workflow

1. Navigate to `/register` and create a username + password (saved in `instance/users.json` as a hash).
2. Sign in at `/login`; successful logins redirect to `/`.
3. The dashboard lets you:
   - Download `Book1.twbx`
   - View preview images from `images/`
   - Interact with the embedded Tableau view (if `TABLEAU_VIEW_URL` is configured)
4. Click **Logout** in the header to clear your session.

> Tip: delete `instance/users.json` to reset all accounts, or pre-populate it with hashes generated via `werkzeug.security.generate_password_hash`.

---

## 🌐 Embedding a Live Tableau View

1. Publish the workbook to **Tableau Public** (free but publicly discoverable) or **Tableau Cloud/Server** (paid, supports private sharing).
2. Copy the share link in this format:
   ```
   https://public.tableau.com/views/<WORKBOOK>/<SHEET>?:showVizHome=no
   ```
3. Set `TABLEAU_VIEW_URL` before running Flask so the iframe loads the live viz.
4. Share your Flask URL:
   - Same network: `http://<your-local-ip>:5055`
   - Public internet: deploy this repo to Render/Railway/Azure/etc.

> Tableau Cloud/Server requires a paid subscription, while Tableau Public remains free but exposes your workbook to everyone.

---

## 📤 Push to GitHub
```powershell
git init
git add .
git commit -m "Add Tableau + Flask viewer"
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```
If the repo already exists, skip `git init` and only run the add/commit/push commands.

---

## ✅ Status
- [x] Tableau workbook embedded + downloadable
- [x] Register/login/logout implemented
- [x] Preview gallery wired to `images/`
- [x] README documents setup, auth, and deployment options
