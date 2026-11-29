# VGU Smart Campus Navigation System
**Vivekananda Global University (VGU), Jaipur, Rajasthan, India**

A modern, responsive, and full-featured smart campus navigation web application built for students, parents, visiting faculty, and campus guests to discover campus blocks, classrooms, laboratories, libraries, amenities, and student hostels with shortest route calculation and multilingual voice assistance.

---

## 🌟 Key Features

1. **Interactive Campus Map:**
   - Vector-based schematic campus map with interactive pins and popups.
   - 100% self-contained (Leaflet `L.CRS.Simple`) — operates reliably offline without depending on missing external map tiles.
   - Highlights the three main blocks, six hostels, three gates, and all facilities.
   - Clearly marked with **SAMPLE CAMPUS MAP DATA**.

2. **Exact Campus Structure:**
   - **Three Main Campus Blocks:**
     - **Admin Block:** 4 Floors (Ground, 1st, 2nd, 3rd) with exactly 32 rooms (001–008, 101–108, 201–208, 301–308), Computer Laboratories, Staff Room, and Seminar Hall.
     - **Academic Block:** Core departments, science laboratories, lecture halls, Seminar Hall, and Staff Room.
     - **Tech Block:** Computer science & AI departments, robotics lab, Cloud lab, Tech Block Library, Seminar Hall, and Staff Room.
   - **Campus Libraries:**
     - **Central Library:** Comprehensive university resource center located near Academic Block.
     - **Tech Block Library:** Independent specialized technology reference library inside Tech Block.
   - **Food Court:** University dining and cafeteria plaza located adjacent to Academic Block.
   - **All Six Residential Hostels:**
     - **Girls Hostels:** Gargie 1 Hostel, Gargie 2 Hostel, Soni Devi Hostel.
     - **Boys Hostels:** Singar 1 Hostel, Singar 2 Hostel, Narayna Hostel.
   - **Three Campus Gates:** Gate 1, Gate 2, and Main Gate 3 (primary entrance).

3. **Shortest Route Algorithm (Dijkstra):**
   - Weighted graph connections representing sample walking distances.
   - Calculates shortest route, walking distance in meters, and estimated walking time.
   - Returns step-by-step turn instructions.
   - Handles identical locations, invalid queries, and disconnected nodes gracefully.

4. **Multilingual Voice Guidance:**
   - Browser SpeechSynthesis engine supporting:
     - **Hinglish (Default):** Natural Hindi-English mixed guidance (e.g., *"Aap Main Gate 3 se start kar rahe hain..."*).
     - **English:** Clear directions with `en-IN` voice preference (`en-US` fallback).
     - **हिंदी (Hindi):** Native Hindi directions (`hi-IN`).
   - Dedicated **Play Voice** and immediate **Stop Voice** controls.

5. **Smart Location Search:**
   - Case-insensitive, partial query matching.
   - Search by room number (`101` returns Admin Room 101).
   - Search by category (`Library` returns Central & Tech libraries; `Hostel` returns all 6 hostels).
   - Recent search query history.

6. **Location QR Codes:**
   - On-the-fly PNG QR codes generated using Python `qrcode` and `Pillow`.
   - Encodes deep links to location detail pages (`/location/<id>`).
   - Configurable `BASE_URL` environment variable for local and production deployment.

7. **Design & UX:**
   - University color palette: Deep Navy `#101C3A`, Royal Blue `#3157A4`, White `#FFFFFF`, Ice Blue `#DCE8F8`.
   - Glassmorphism cards, soft shadows, rounded corners, Lucide icons.
   - Mobile-responsive navigation drawer.

---

## 📁 Project Structure

```text
smartsystem/
├── app.py                  # Main Flask application & REST API routes
├── database.py             # SQLite database manager & seed data
├── router.py               # Dijkstra shortest path routing engine
├── campus.db               # SQLite database file (auto-generated)
├── requirements.txt        # Python production dependencies
├── Procfile                # Gunicorn process definition for Render
├── render.yaml             # Render deployment configuration blueprint
├── test_system.py          # Automated test suite (30 test cases)
├── templates/              # HTML5 Jinja2 Templates
│   ├── base.html           # Core layout with sidebar & topbar
│   ├── home.html           # Landing page with hero & shortcuts
│   ├── dashboard.html      # Student dashboard & recent queries
│   ├── map.html            # Interactive campus map & floor selector
│   ├── search.html         # Smart search with instant suggestions
│   ├── routes.html         # Route calculator & voice guidance
│   ├── location_detail.html# Location profile & QR code download
│   ├── hostels.html        # 6 Hostels directory & navigation
│   ├── about.html          # About Us & university purpose
│   ├── contact.html        # Help guidelines & campus contacts
│   ├── 404.html            # Not found error page
│   └── 500.html            # Server error page
└── static/
    ├── css/
    │   └── style.css       # Design system & responsive layout styling
    └── js/
        ├── main.js         # Mobile drawer & UI helpers
        ├── campus_map.js   # Leaflet interactive map engine
        └── voice_navigation.js # Route calculation & Web Speech API
```

---

## 🚀 Running the Application Locally

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize Database & Run Server
```bash
python app.py
```

### 3. Open in Browser
Visit:
```text
http://127.0.0.1:5000/
```

---

## 🧪 Running Automated Tests

Run the full 30-requirement test suite:
```bash
python -m unittest test_system.py -v
```

---

## 🌐 Deployment to Render

### Step 1: Push Project to GitHub
Initialize git and push this repository to GitHub:
```bash
git init
git add .
git commit -m "VGU Smart Campus Navigation System"
git remote add origin https://github.com/<your-username>/vgu-campus-navigator.git
git push -u origin main
```

### Step 2: Create a Web Service on Render
1. Log in to [Render.com](https://render.com/).
2. Click **New +** -> **Web Service**.
3. Connect your GitHub repository.
4. Configure service settings:
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. Under **Environment Variables**, add:
   - `FLASK_ENV` = `production`
   - `BASE_URL` = `https://<your-service-name>.onrender.com`
   - `SECRET_KEY` = `<random-secret-key>`
6. Click **Deploy Web Service**.

### ⚠️ SQLite Persistence on Hosting Platforms
- **Ephemeral Filesystems:** Free tier web instances on cloud platforms like Render or Heroku use an ephemeral filesystem, meaning any local database changes made during runtime reset when the instance restarts or redeploys.
- **Persistent Disk on Render:** If you need persistent search history or user notes across restarts on Render, attach a **Persistent Disk** (under *Disks* in the service settings) mounted to `/data` and configure `DB_PATH = '/data/campus.db'`.
- **Alternative:** For large production deployments, SQLite can be replaced with hosted PostgreSQL (`psycopg2-binary` + Render PostgreSQL) by updating the database connection helper in `database.py`.

---

## 📡 REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/locations` | List all campus locations (supports `?category=` or `?block=`) |
| `GET` | `/api/locations/search?q={query}` | Search locations by room number, name, or keywords |
| `GET` | `/api/locations/{id}` | Retrieve single location details |
| `GET` | `/api/routes?start={start_id}&end={end_id}` | Calculate Dijkstra shortest route, distance, & steps |
| `GET` | `/api/hostels` | Retrieve all 6 campus hostels |
| `GET` | `/api/blocks` | Retrieve the 3 main campus blocks |
| `GET` | `/api/stats` | Retrieve campus metrics summary |
| `GET` | `/api/qr/{id}` | Generate and stream PNG QR code |
| `GET` | `/api/recent-searches` | Retrieve recent query history |
| `POST`| `/api/recent-searches` | Record a search query |

---

## 🎓 Academic Demonstration Notes
- **University:** Vivekananda Global University (VGU), Sector 36 NRI Road, Jagatpura, Jaipur, Rajasthan 303012.
- **Labeling:** In compliance with project guidelines, all coordinates and room placements are explicitly tagged with `SAMPLE CAMPUS MAP DATA` to ensure clear distinction between schematic model positions and physical surveyed blueprints.
