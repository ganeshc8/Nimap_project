# Django REST APIs for Client & Project Management 

A Django REST Framework project implementing the company’s machine test:

* Register / list / update / delete **Clients**
* Create **Projects** under a **Client** and assign existing **Users** (many–to–many)
* List **Projects** assigned to the **logged‑in user**
* Uses **JWT** authentication
* **PostgreSQL / MySQL only** (SQLite is not used for final submission)

---

## ✅ What this README covers (per email)

1. **How to run machine** (end‑to‑end setup)
2. **How to run DB design** (schema + DB setup)
3. **How to run the code** (commands + URLs)

---

## 1) Prereqs

* Python **3.10+**
* PostgreSQL **13+** (or MySQL; examples below use Postgres)
* `pip` + `venv`
* Git (to pull/push repo)

---

## 2) Database design (schema) & setup

### 2.1 Entities & relations

* **User** (Django `auth_user`) — many users in system
* **Client** — `id`, `client_name`, optional `email`, `company`, `created_at`, `updated_at`, `created_by (FK → User)`
* **Project** — `id`, `project_name`, `description`, `client (FK → Client)`, `users (M2M → User)`, `created_at`, `updated_at`, `created_by (FK → User)`

Relationships:

* One **Client** → many **Projects**
* One **Project** ↔ many **Users** (M2M)

### 2.2 Create the PostgreSQL database & user

Use **pgAdmin** or run in **psql**:

```sql
CREATE DATABASE nimap_db;
CREATE USER nimap_user WITH PASSWORD 'nimap_pass';
GRANT ALL PRIVILEGES ON DATABASE nimap_db TO nimap_user;
```

> On Windows with pgAdmin: Create DB `nimap_db`, user `nimap_user` (password `nimap_pass`), then grant privileges.

### 2.3 Configure Django DB (PostgreSQL)

Edit `Django_NIMAPs/settings.py`:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "nimap_db",
        "USER": "nimap_user",
        "PASSWORD": "nimap_pass",
        "HOST": "localhost",
        "PORT": "5432",
    }
}
```

Ensure apps are installed:

```python
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "core",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
}
```

> **Note:** Final submission should run on **PostgreSQL or MySQL** (not SQLite).

---

## 3) How to run the machine (project setup end‑to‑end)

From the repo root:

```powershell
# Create & activate venv
py -m venv .venv
.venv\Scripts\activate

# Install deps
pip install -U pip
pip install django djangorestframework djangorestframework-simplejwt psycopg2-binary

# Migrate & create admin
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser

# Run server
python manage.py runserver
```

You should see: `Starting development server at http://127.0.0.1:8000/`

---

## 4) Authentication (JWT)

### 4.1 Get an access token

**POST** `http://127.0.0.1:8000/api/token/`

Body:

```json
{
  "username": "your_admin_username",
  "password": "your_password"
}
```

Copy the `access` token from response. To refresh later:

**POST** `/api/token/refresh/`

```json
{ "refresh": "<your_refresh_token>" }
```

### 4.2 Use the token in all protected requests

```
Authorization: Bearer <your_access_token>
Content-Type: application/json
```

---

## 5) API Endpoints (spec + examples)

### A) Create a Client

**POST** `http://127.0.0.1:8000/api/clients/`

Body:

```json
{
  "client_name": "Nimap",
  "email": "contact@nimap.com",
  "company": "Nimap Infotech"
}
```

**Expected (example):**

```json
{
  "id": 1,
  "client_name": "Nimap",
  "email": "contact@nimap.com",
  "company": "Nimap Infotech",
  "created_at": "2025-08-20T19:35:33.856255Z",
  "created_by": "Ganesh",
  "updated_at": "2025-08-20T19:35:33.856292Z"
}
```

### B) List Clients

**GET** `http://127.0.0.1:8000/api/clients/`

**Expected (example):**

```json
[
  {
    "id": 1,
    "client_name": "Nimap",
    "email": "contact@nimap.com",
    "company": "Nimap Infotech",
    "created_at": "2025-08-20T19:35:33.856255Z",
    "created_by": "Ganesh",
    "updated_at": "2025-08-20T19:35:33.856292Z"
  }
]
```

### C) Client Detail (with projects)

**GET** `http://127.0.0.1:8000/api/clients/1/`

**Expected (example):**

```json
{
  "id": 1,
  "client_name": "Nimap",
  "email": "contact@nimap.com",
  "company": "Nimap Infotech",
  "created_at": "2025-08-20T19:35:33.856255Z",
  "created_by": "Ganesh",
  "updated_at": "2025-08-20T19:35:33.856292Z",
  "projects": [
    { "id": 1, "name": "Project A" }
  ]
}
```

### D) Update Client (PUT/PATCH)

**PATCH** `http://127.0.0.1:8000/api/clients/1/`

Body:

```json
{ "client_name": "Nimap Updated" }
```

**Expected (example):**

```json
{
  "id": 1,
  "client_name": "Nimap Updated",
  "email": "contact@nimap.com",
  "company": "Nimap Infotech",
  "created_at": "2025-08-20T19:35:33.856255Z",
  "created_by": "Ganesh",
  "updated_at": "2025-08-20T20:40:12.000000Z"
}
```

### E) Delete Client

**DELETE** `http://127.0.0.1:8000/api/clients/1/` → **204 No Content**

### F) Create a Project under a Client & assign users

Use the **real** user IDs (e.g., admin `Ganesh` has ID `3`).

**POST** `http://127.0.0.1:8000/api/clients/1/projects/`

Body:

```json
{
  "project_name": "Project B",
  "description": "Assigned to user 3",
  "user_ids": [3]
}
```

**Expected (example):**

```json
{
  "id": 2,
  "project_name": "Project B",
  "description": "Assigned to user 3",
  "client": "Nimap",
  "users": [ { "id": 3, "username": "Ganesh" } ],
  "created_at": "2025-08-20T20:47:07.904271Z",
  "created_by": "Ganesh",
  "updated_at": "2025-08-20T20:47:07.904313Z"
}
```

### G) Projects assigned to the logged‑in user

**GET** `http://127.0.0.1:8000/api/projects/`

**Expected (example):**

```json
[
  {
    "id": 2,
    "project_name": "Project B",
    "description": "Assigned to user 3",
    "client": "Nimap",
    "users": [ { "id": 3, "username": "Ganesh" } ],
    "created_at": "2025-08-20T20:47:07.904271Z",
    "created_by": "Ganesh",
    "updated_at": "2025-08-20T20:47:07.904313Z"
  }
]
```

---

## 6) Curl quick tests (optional)

> Replace `TOKEN` with your access token.

**Create client**

```bash
curl -X POST http://127.0.0.1:8000/api/clients/ \
  -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" \
  -d '{"client_name":"Nimap","email":"contact@nimap.com","company":"Nimap Infotech"}'
```

**List clients**

```bash
curl -H "Authorization: Bearer TOKEN" http://127.0.0.1:8000/api/clients/
```

**Client detail**

```bash
curl -H "Authorization: Bearer TOKEN" http://127.0.0.1:8000/api/clients/1/
```

**Create project under client 1**

```bash
curl -X POST http://127.0.0.1:8000/api/clients/1/projects/ \
  -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" \
  -d '{"project_name":"Project B","description":"Assigned to user 3","user_ids":[3]}'
```

**Projects for logged‑in user**

```bash
curl -H "Authorization: Bearer TOKEN" http://127.0.0.1:8000/api/projects/
```

---

## 7) Common pitfalls & fixes

* **401/403 or "Authentication credentials were not provided."** → Add header `Authorization: Bearer <access_token>`
* **"Given token not valid / Token is expired"** → Get a new access token via `/api/token/` or refresh via `/api/token/refresh/`
* **`GET /api/projects/` returns `[]`** → The token’s user isn’t assigned to any project. Assign using `user_ids` on project create or via Admin → Projects → Users.
* **DB errors after switching from SQLite** → Check `DATABASES` config, run `migrate`, ensure PostgreSQL is running and the user has privileges.

---

## 8) Admin checks

* Admin panel: `http://127.0.0.1:8000/admin/`
* Users: `/admin/auth/user/` (see ID in URL when you open a user)
* Projects: `/admin/core/project/` (verify assigned users)

---

## 9) Submission checklist

* [ ] Source code pushed to **GitHub/GitLab** (public or share access)
* [ ] This **README.md** present with full run instructions
* [ ] **PostgreSQL/MySQL** configured (no SQLite for final run)
* [ ] Endpoints tested (token auth, CRUD for clients, project assignment, projects for logged‑in user)

---

## 10) Notes

* Replace demo IDs (like `3`) with the **actual** user IDs from your admin.
* If you prefer MySQL, swap the DB engine and connector, then run migrations.

✅ Code pushed to GitHub
✅ README with setup + usage
✅ DB schema handled via Django ORM
✅ Authentication tested
✅ API endpoints working
