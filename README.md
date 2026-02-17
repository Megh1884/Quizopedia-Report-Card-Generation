# Quizopedia – Report Card Generation

**Internship Project** – A full-stack system for integrating college exam modules to identify candidate talents, with admin and student panels, quizzes, attendance, reviews, and report card generation.

## Abstract

The greatest hurdle for any firm is selecting the ideal applicant for the job. Organizations prefer a variety of tests (aptitude, reasoning, literacy, personality & behavior) to find the most qualified candidates. This system integrates colleges into the exam modules so employers can use student data: results, reviews, and attendance for punctuality and behavior. Built with **Python**, **Django**, **Django REST Framework**, and a responsive **HTML/CSS/JavaScript** frontend.

## Keywords

Quiz, Grade System, Report, Student, Education, Assessment, Performance

## Project Structure

```
microweb/
├── backend/          # Django backend
│   ├── quizopedia/   # Project settings & URLs
│   ├── core/         # App: models, API, admin
│   ├── manage.py
│   └── requirements.txt
├── frontend/         # UI (HTML, CSS, JS)
│   ├── static/      # CSS, JS
│   ├── student/     # Student panel pages
│   ├── admin/       # Admin panel pages
│   └── index.html   # Login
└── README.md
```

## Technology Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.x, Django, Django REST Framework, SQLite |
| Frontend | HTML5, CSS3, JavaScript, Tailwind CSS |
| Auth | JWT (Simple JWT) |
| Database | SQLite (development & testing) |

## Setup & Run

### 1. Backend (Django)

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
python manage.py migrate
python manage.py setup_sample    # Creates admin (admin/admin123) and student (student1/student123)
python manage.py runserver
```

- **Django Admin:** http://127.0.0.1:8000/admin/  
- **API base:** http://127.0.0.1:8000/api/

### 2. Frontend – open in Chrome (not in Cursor browser)

**Important:** Open the app in **Chrome** (or your system browser), not in Cursor’s built-in browser. Auth uses `localStorage`, which works correctly in Chrome.

**Option A – run script (recommended):**
```powershell
.\run-in-chrome.ps1
```
This starts the server in a new window and opens http://127.0.0.1:8000/ in Chrome.

**Option B – manual:** Start the server (`python manage.py runserver` in `backend`), then in **Chrome** go to:
- **Home (landing):** http://127.0.0.1:8000/
- **Login:** http://127.0.0.1:8000/login/
- **Student dashboard (after login as student):** http://127.0.0.1:8000/student/
- **Admin panel (after login as admin):** http://127.0.0.1:8000/app/admin/

**Logout** redirects to the **home page** (not the login page). The app supports **dark mode** and **light mode**; use the theme toggle in the header to switch (preference is saved).

### 3. Create Users & Data

1. In **Django Admin** (http://127.0.0.1:8000/admin/):
   - Create a **student** user: go to **Users**, add user, set **Role** to **Student**, set **College**, **Roll number** if needed.
   - Create **Quizzes** and add **Questions** (correct answer A/B/C/D, marks).
   - Add **Attendance** and **Reviews** for students.
2. Log in on the **login page** with that user (student or staff) to use the student or admin panel.

## Features

### Student Panel

- **Dashboard:** Overview of available quizzes, attempts, report cards; quick “Generate Report Card”.
- **Quizzes:** List of available quizzes (by category); start quiz, timer, submit answers.
- **My Attempts:** History of quiz attempts with scores.
- **Report Cards:** View and generate report cards (aggregate of quiz %, attendance %, review average, overall grade).

### Admin Panel

- **Dashboard:** Counts of students, quizzes, report cards; quick links.
- **Students:** List of registered students.
- **Quizzes:** List of quizzes (create/edit in Django Admin).
- **Attendance:** List of attendance records (add in Django Admin).
- **Reviews:** List of student reviews (add in Django Admin).
- **Report Cards:** View all generated report cards.

### Django Admin

- Full CRUD for **Users**, **Quizzes**, **Questions**, **Quiz Attempts**, **Attendance**, **Reviews**, **Report Cards**.

## API Endpoints (summary)

| Method | Endpoint | Description |
|-------|----------|-------------|
| POST | `/api/auth/login/` | Login (returns JWT + user) |
| GET | `/api/auth/me/` | Current user |
| GET | `/api/quizzes/` | List quizzes (student: available only) |
| GET | `/api/quizzes/<id>/` | Quiz detail with questions |
| POST | `/api/attempts/` | Start quiz attempt |
| POST | `/api/attempts/<id>/submit/` | Submit answers |
| GET | `/api/attempts/my/` | My attempts |
| GET | `/api/report-cards/my/` | My report cards |
| POST | `/api/report-cards/generate/` | Generate report card |
| GET | `/api/admin/students/` | List students (admin) |
| GET | `/api/admin/quizzes/` | List quizzes (admin) |
| GET | `/api/admin/attendance/` | List attendance (admin) |
| GET | `/api/admin/reviews/` | List reviews (admin) |
| GET | `/api/admin/report-cards/` | List report cards (admin) |

## Development Tools

- **VS Code** – Code editor  
- **Git & GitHub** – Version control  

## License

For internship/educational use.
