# ClubFuse – CSD052

**A Centralized Platform for Club Management and Event Registration at Banasthali Vidyapith**

ClubFuse is a full-stack web application designed to unify campus clubs, student engagement, event discovery, registrations, real-time notifications, and achievement tracking into a single role-based platform.

---

## Table of Contents

- [About the Project](#about-the-project)
- [Problem Statement](#problem-statement)
- [Solution & Unique Selling Points (USP)](#solution--unique-selling-points-usp)
- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [System Architecture](#system-architecture)
- [Application Workflow](#application-workflow)
- [Database Schema Overview](#database-schema-overview)
- [API Reference](#api-reference)
- [Project Structure](#project-structure)
- [Getting Started (Local Setup)](#getting-started-local-setup)
- [Team](#team)

---

## About the Project

Universities host dozens of active technical, entrepreneurship, literary, and social clubs. **ClubFuse** brings all official campus clubs and their events onto one unified digital portal tailored for **Banasthali Vidyapith** (`@banasthali.in`), enabling:

- **Students** to discover clubs by interest, follow clubs for personalized updates, browse upcoming/past events, register in a few clicks, receive real-time alerts, and view earned event certificates.
- **Club Coordinators** to manage their assigned club from a dedicated dashboard, publish new events with instant follower notifications, cancel events with automated alerts, and track event registrations.

---

## Problem Statement

- Club information and event updates are scattered across multiple messaging groups, posters, and platforms.
- Students frequently miss relevant workshops, hackathons, recruitments, and cultural activities.
- Club coordinators lack a unified system to publish events, notify interested students, and track event registrations efficiently.

---

## Solution & Unique Selling Points (USP)

- **Centralized Campus Hub:** One portal for all university clubs, events, and student milestones.
- **Interest-Based Club Following:** Students follow clubs matching their interests (Technical, Entrepreneurship, Arts & Literature, etc.) to receive tailored updates.
- **Seamless Event Creation & Registration:** Coordinators create events from their dashboard; students register with duplicate-registration protection.
- **Role-Based Access Control:** Separate authenticated workflows and dashboards for **Students** (`role_id = 1`) and **Coordinators** (`role_id = 2`).
- **Real-Time Updates & Notifications:** Powered by **Socket.IO** (`new-event` broadcasts) and database-backed notification polling with unread badges and toast alerts.
- **Clean, Responsive UI:** Built with React, TypeScript, and Tailwind CSS for intuitive campus navigation.

---

## Key Features

### Public & Discovery
- **Landing Page (`/`):** Campus hero banner, platform engagement stats, and featured upcoming events.
- **Explore Campus Clubs (`/clubs`):** Search clubs by name or description, filter by category (`All`, `Technical`, `Entrepreneurship`, `Arts & Literature`), and view member/event counts and next scheduled event.
- **Club Details (`/clubs/:id`):** View club description, member count, assigned coordinator/mentor, and upcoming events.
- **Browse Events (`/events`):** View upcoming and past campus events with date, time, venue, and organizing club branding.

### Student Workflow
- **University-Verified Sign Up (`/login`):** Enforces `@banasthali.in` email addresses, 10-digit phone numbers, department selection, and strong passwords (8+ characters with uppercase, lowercase, digit, and special character), hashed via `bcrypt`.
- **Student Dashboard (`/dashboard`):** Personalized overview showing followed clubs count, upcoming events, notification count, and quick navigation.
- **Follow / Unfollow Clubs:** Instant follow state updates and confirmation notifications.
- **Event Registration (`/event-register/:id`):** Protected registration flow that records participation in SQL Server and triggers a confirmation notification.
- **Achievements (`/achievements`):** Displays certificates earned from participated events with issue date and club metadata.

### Coordinator Workflow
- **Coordinator Sign Up & Club Assignment:** Coordinators select their club during registration and are linked in `ClubMembers` with `role_id = 2`.
- **Coordinator Dashboard (`/dashboard`):** Displays managed club details, event counts, registration totals, and a **Create Event** modal.
- **Event Management (`/events`):** Create new events (title, date, time, venue, description, type) or delete/cancel existing club events.
- **Automated Follower Fan-Out:** Creating or cancelling an event automatically inserts notifications in SQL Server for every follower of that club and emits a real-time `new-event` Socket.IO event.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS v4, React Router DOM v7, Framer Motion, Lucide React |
| **Real-Time Client** | `socket.io-client` (WebSocket transport) + polling hook (`useNotifications`) |
| **Backend** | Python, Flask, Flask-CORS, Flask-SocketIO (`eventlet`), Gunicorn |
| **Security & Config** | `bcrypt` (password hashing), `python-dotenv` (environment config), role checks |
| **Database** | Microsoft SQL Server (`ClubFuse` database) via `pyodbc` (`ODBC Driver 17 for SQL Server`) |

---

## System Architecture

```mermaid
flowchart LR
    U["Student / Coordinator Browser\n(React + TypeScript + Vite)"]
    WS["Socket.IO Client\n(Real-time new-event)"]
    API["Flask REST API\n(app.py)"]
    SIO["Flask-SocketIO + Eventlet"]
    DB[("Microsoft SQL Server\n(ClubFuse Database via pyodbc)")]

    U -- "HTTP/JSON (fetch)" --> API
    U -- "WebSocket" --> WS
    WS <--> SIO
    API <--> DB
    API -- "Broadcast new-event" --> SIO
```

---

## Application Workflow

### 1. Authentication & Role Routing
1. User navigates to `/login` and chooses **Login** or **Sign Up**.
2. On Sign Up, the frontend validates `@banasthali.in` email, 10-digit phone number, and strong password rules.
3. `POST /api/signup` checks for duplicate email/student ID, hashes the password using `bcrypt`, inserts into `Student` and `Auth`, and (if Coordinator) links the coordinator to their chosen club in `ClubMembers`.
4. `POST /api/login` verifies credentials with `bcrypt.checkpw`, returns `student_id`, `name`, `role_id`, and `role_name`, and `AuthContext` persists session state to `localStorage` so refreshes preserve login.

### 2. Student Engagement Flow
```text
Explore Clubs (/clubs)
   └──► Follow Club (POST /api/clubs/follow)
           └──► Stored in ClubFollowers + Confirmation in Notifications
                   └──► Browse Events (/events)
                           └──► Register (/event-register/:id -> POST /api/event-register)
                                   └──► Stored in Registrations + Confirmation Notification
                                           └──► Earn Certificates (/achievements -> GET /api/achievements/:id)
```

### 3. Coordinator Event Publishing & Real-Time Notification Flow
```text
Coordinator Dashboard (/dashboard)
   └──► Create Event Modal (title, date, time, venue, description)
           └──► POST /api/create-event
                   ├──► Verifies coordinator ownership (ClubMembers.role_id = 2)
                   ├──► Inserts event into Events table
                   ├──► Queries ClubFollowers for that club_id
                   ├──► Inserts unread notifications for each follower in Notifications
                   └──► Emits Socket.IO "new-event" broadcast to connected clients
```

---

## Database Schema Overview

The backend connects to the **Microsoft SQL Server** database `ClubFuse` (`dbo` schema) and interacts with the following tables and views:

| Object | Type | Purpose |
| :--- | :--- | :--- |
| `Department` | Table | University departments (`dept_id`, `dept_name`) |
| `Role` | Table | User roles (`1` = Student, `2` = Coordinator) |
| `Student` | Table | User profiles (`student_id`, `name`, `email`, `dept`, `phone_no`) |
| `Auth` | Table | Hashed credentials and role mapping (`student_id`, `password`, `role_id`) |
| `Clubs` | Table | Campus clubs (`club_id`, `name`, `category`, `description`) |
| `ClubMembers` | Table | Club coordinators/members (`club_id`, `student_id`, `role_id`, `membership_status`) |
| `ClubFollowers` | Table | Student-club follow relationships (`id`, `club_id`, `student_id`) |
| `Events` | Table | Club events (`event_id`, `club_id`, `title`, `date`, `venue`, `description`, `type`, `time`) |
| `Registrations` | Table | Student event registrations (`student_id`, `event_id`, `date`) |
| `Notifications` | Table | In-app notifications (`id`, `student_id`, `message`, `read_status`, `sent_time`) |
| `Certificates` | Table | Issued event certificates (`certificate_id`, `student_id`, `event_id`, `certificate_url`, `issued_date`) |
| `Coordinator_Dashboard_Data` | View | Aggregated coordinator club, event, and registration summary |

---

## API Reference

Base URL (local development): `http://127.0.0.1:5000`

### Health & Metadata
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Backend health check (`{"status": "Backend running"}`) |
| `GET` | `/api/departments` | List all departments |

### Authentication
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/signup` | Register a Student (`role_id: 1`) or Coordinator (`role_id: 2`) |
| `POST` | `/api/login` | Authenticate user and return `student_id`, `name`, `role_id`, `role_name` |

### Clubs & Following
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/clubs` | List all clubs with member counts, event counts, and next event |
| `GET` | `/api/clubs/<club_id>` | Get club details, coordinator/mentor, and upcoming events |
| `POST` | `/api/clubs/follow` | Follow a club and create a notification |
| `POST` | `/api/clubs/unfollow` | Unfollow a club |
| `GET` | `/api/clubs/following/<student_id>` | List `club_id`s followed by a student |

### Dashboards & Events
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/dashboard/student/<student_id>` | Student dashboard event summary |
| `GET` | `/api/dashboard/coordinator/<student_id>` | Coordinator dashboard data (`Coordinator_Dashboard_Data`) |
| `GET` | `/api/events/student/<student_id>` | List campus events for students/guests |
| `GET` | `/api/events/coordinator/<student_id>` | List events belonging to coordinator's club |
| `POST` | `/api/create-event` | Create a new event (coordinator-only) + notify followers + Socket.IO emit |
| `DELETE` | `/api/events/<event_id>?student_id=...` | Cancel/delete an event (coordinator-only) + notify followers |

### Registrations, Notifications & Achievements
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/event-register` | Register a student for an event (prevents duplicate registration) |
| `GET` | `/api/registrations/<student_id>` | List `event_id`s registered by a student |
| `GET` | `/api/notifications/<student_id>` | Fetch notifications ordered by `sent_time DESC` |
| `PUT` | `/api/notifications/<notif_id>/read` | Mark a single notification as `read` |
| `PUT` | `/api/notifications/read-all/<student_id>` | Mark all unread notifications for a student as `read` |
| `GET` | `/api/achievements/<student_id>` | Fetch certificates/achievements earned by a student |

### Real-Time Socket.IO Events
- `new-event`: Emitted by the server whenever a coordinator creates an event (`{ "title": ..., "clubName": ... }`).

---

## Project Structure

```text
ClubFuse/
├── README.md
├── .gitignore
├── ClubFuse-backend/
│   ├── app.py                     # Main Flask + SocketIO server & all API routes
│   ├── config.py                  # Config class
│   ├── db.py                      # Legacy/helper SQL Server connection snippet
│   ├── requirements.txt           # Python dependencies
│   ├── .env.example               # Environment variable template
│   ├── routes/                    # Modular Flask blueprint prototypes
│   ├── migrate.sql                # Certificates table identity migration
│   ├── fix_notif.sql              # Notifications table schema script
│   ├── patch_vm.sql               # Department seed & ClubFollowers table script
│   └── ...                        # DB verification & seed utility scripts
└── clubfuse-frontend/
    ├── index.html
    ├── package.json               # Frontend dependencies & Vite scripts
    ├── vite.config.ts             # Vite dev server configuration (port 5173)
    ├── tailwind.config.ts         # Tailwind CSS configuration
    ├── tsconfig.json
    └── src/
        ├── App.tsx                # Application routes (public & protected)
        ├── main.tsx               # React entry point with AuthProvider & SocketProvider
        ├── context/
        │   ├── AuthContext.tsx    # LocalStorage-backed authentication state
        │   └── SocketContext.tsx  # Socket.IO client connection provider
        ├── hooks/
        │   └── useNotifications.ts # Notification polling & read-state management
        ├── components/ui/
        │   ├── navigation.tsx     # Navbar with role-aware links & notification bell
        │   └── Toast.tsx          # Real-time toast alert component
        ├── pages/
        │   ├── Index.tsx          # Home / Landing page
        │   ├── Login.tsx          # Login & Sign Up (Student / Coordinator)
        │   ├── Clubs.tsx          # Club directory & category filtering
        │   ├── ClubDetails.tsx    # Individual club profile & upcoming events
        │   ├── Events.tsx         # Upcoming/past events & coordinator management
        │   ├── EventRegister.tsx  # Event registration form
        │   ├── Dashboard.tsx      # Student & Coordinator dashboards + Create Event
        │   └── Achievements.tsx   # Earned certificates & milestones
        ├── routes/
        │   └── ProtectedRoute.tsx # Auth guard for protected pages
        ├── utils/
        │   └── getClubLogo.ts     # Dynamic club logo resolver
        └── assets/                # Campus imagery & official club logos
```

---

## Getting Started (Local Setup)

### Prerequisites
- **Node.js** (v18+ recommended) and **npm**
- **Python** (3.10+ recommended) and **pip**
- **Microsoft SQL Server** (e.g., SQL Server Express) with **ODBC Driver 17 for SQL Server** installed

### 1. Clone the Repository
```bash
git clone https://github.com/Priyagarwal/ClubFuse.git
cd ClubFuse
```

### 2. Database Setup
1. Ensure Microsoft SQL Server is running and create or restore the `ClubFuse` database.
2. Run the SQL helper scripts in `ClubFuse-backend/` as needed (`patch_vm.sql` for departments & `ClubFollowers`, `fix_notif.sql` for `Notifications`, `migrate.sql` for `Certificates` identity).

### 3. Backend Setup (`ClubFuse-backend`)
```bash
cd ClubFuse-backend
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
pip install bcrypt
```
Create your `.env` file from `.env.example`:
```bash
cp .env.example .env
```
Edit `ClubFuse-backend/.env` with your SQL Server details (`DB_SERVER`, `DB_NAME`, `DB_DRIVER`, `DB_TRUSTED_CONNECTION`, and `DB_USER`/`DB_PASSWORD` if using SQL authentication), then start the backend:
```bash
python app.py
```
The Flask + Socket.IO server runs on `http://127.0.0.1:5000`.

### 4. Frontend Setup (`clubfuse-frontend`)
Open a new terminal from the repository root:
```bash
cd clubfuse-frontend
npm install
npm run dev
```
The frontend runs on `http://localhost:5173`.

---

## Team

**Team ClubFuse – CSD052** (Banasthali Vidyapith)

| Name | Roll No. | Student ID | Role |
| :--- | :--- | :--- | :--- |
| **Priya Agarwal** | 2316510 | BTBTC23275 | Team Leader |
| **Muskan Chhipa** | 2316474 | BTBTC23142 | Team Member |
| **Nandini Gupta** | 2316477 | BTBTC23304 | Team Member |
| **Priyanshi Kalra** | 2316515 | BTBTC23309 | Team Member |
