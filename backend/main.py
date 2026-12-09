import json
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import Cookie, Depends, FastAPI, File, HTTPException, Response, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from db import connect, init_db
from logic import (
    analyze_text,
    cover_letter,
    extract_text,
    jd_match,
    loads_skills,
    match_score,
    skill_list,
    valid_email,
    valid_password,
)
from security import hash_password, verify_password

UPLOADS = Path(__file__).resolve().parent / "uploads"
STATUSES = ["Applied", "Under Review", "Shortlisted", "Rejected"]
COOKIE = "careerai_session"
MAX_RESUME_BYTES = 5 * 1024 * 1024

app = FastAPI(title="CareerAI")


@app.exception_handler(HTTPException)
async def http_error(_request, exc: HTTPException):
    detail = exc.detail if isinstance(exc.detail, str) else "Request failed"
    return JSONResponse({"error": detail}, status_code=exc.status_code)


@app.exception_handler(RequestValidationError)
async def validation_error(_request, _exc: RequestValidationError):
    return JSONResponse({"error": "Check the form and try again."}, status_code=422)


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def today() -> str:
    return datetime.now().date().isoformat()


class RegisterIn(BaseModel):
    name: str
    email: str
    password: str
    confirm: str


class LoginIn(BaseModel):
    email: str
    password: str


class EmailIn(BaseModel):
    email: str


class ResetIn(BaseModel):
    token: str
    password: str


class ProfileIn(BaseModel):
    name: str
    email: str
    education: str = ""
    skills: str = ""
    experience: str = ""
    interests: str = ""
    headline: str | None = None


class PasswordIn(BaseModel):
    current: str
    next: str


class SettingsIn(BaseModel):
    alerts: bool | None = None
    status_email: bool | None = None
    digest: bool | None = None
    visible: bool | None = None
    ai_use: bool | None = None


class JobIn(BaseModel):
    job_id: int


class StatusIn(BaseModel):
    status: str


class GenerateIn(BaseModel):
    job_id: int
    tone: str = "Professional"


class OptimizeIn(BaseModel):
    job_description: str | None = None


def public_user(row) -> dict:
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "headline": row["headline"],
        "education": row["education"],
        "skills": row["skills"],
        "experience": row["experience"],
        "interests": row["interests"],
    }


def require_user(careerai_session: str | None = Cookie(default=None)) -> dict:
    if not careerai_session:
        raise HTTPException(401, "Log in to continue.")
    with connect() as db:
        row = db.execute(
            """SELECT users.* FROM sessions
               JOIN users ON users.id = sessions.user_id
               WHERE sessions.token = ?""",
            (careerai_session,),
        ).fetchone()
    if row is None:
        raise HTTPException(401, "Log in to continue.")
    return dict(row)


def start_session(response: Response, user_id: int) -> None:
    token = secrets.token_urlsafe(32)
    with connect() as db:
        db.execute(
            "INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, ?)",
            (token, user_id, now()),
        )
    response.set_cookie(COOKIE, token, httponly=True, samesite="lax", max_age=60 * 60 * 24 * 14, path="/")


def job_row(row, user_skills: list[str]) -> dict:
    skills = loads_skills(row["skills"])
    return {
        "id": row["id"],
        "company": row["company"],
        "title": row["title"],
        "salary": row["salary"],
        "min": row["min_lpa"],
        "location": row["location"],
        "type": row["type"],
        "level": row["level"],
        "skills": skills,
        "match": match_score(user_skills, skills),
    }


def all_jobs(user: dict) -> list[dict]:
    skills = skill_list(user["skills"])
    with connect() as db:
        rows = db.execute("SELECT * FROM jobs ORDER BY id").fetchall()
        applied_ids = {
            row["job_id"]
            for row in db.execute(
                "SELECT job_id FROM applications WHERE user_id = ?",
                (user["id"],),
            ).fetchall()
        }
    jobs = []
    for row in rows:
        job = job_row(row, skills)
        job["applied"] = row["id"] in applied_ids
        jobs.append(job)
    return jobs


def load_resume(user_id: int):
    with connect() as db:
        return db.execute("SELECT * FROM resumes WHERE user_id = ?", (user_id,)).fetchone()


def save_analysis(user_id: int, analysis: dict) -> None:
    with connect() as db:
        db.execute(
            "UPDATE resumes SET analysis = ?, updated_at = ? WHERE user_id = ?",
            (json.dumps(analysis), now(), user_id),
        )


@app.on_event("startup")
def startup():
    UPLOADS.mkdir(exist_ok=True)
    init_db()


@app.post("/api/register")
def register(body: RegisterIn, response: Response):
    name = body.name.strip()
    email = body.email.strip().lower()
    if len(name) < 2:
        raise HTTPException(400, "Enter your full name.")
    if not valid_email(email):
        raise HTTPException(400, "Enter a valid email address.")
    if not valid_password(body.password):
        raise HTTPException(400, "Use at least 8 characters, including a number.")
    if body.password != body.confirm:
        raise HTTPException(400, "Passwords do not match.")
    with connect() as db:
        taken = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if taken:
            raise HTTPException(400, "An account with this email already exists.")
        cursor = db.execute(
            """INSERT INTO users (name, email, password_hash, created_at)
               VALUES (?, ?, ?, ?)""",
            (name, email, hash_password(body.password), now()),
        )
        user_id = cursor.lastrowid
        db.execute("INSERT INTO settings (user_id) VALUES (?)", (user_id,))
        user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    start_session(response, user_id)
    return {"ok": True, "user": public_user(user)}


@app.post("/api/login")
def login(body: LoginIn, response: Response):
    email = body.email.strip().lower()
    if not email or not body.password:
        raise HTTPException(400, "Enter your email and password.")
    with connect() as db:
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if user is None or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(401, "Invalid email or password.")
    start_session(response, user["id"])
    return {"ok": True, "user": public_user(user)}


@app.post("/api/logout")
def logout(response: Response, careerai_session: str | None = Cookie(default=None)):
    if careerai_session:
        with connect() as db:
            db.execute("DELETE FROM sessions WHERE token = ?", (careerai_session,))
    response.delete_cookie(COOKIE, path="/")
    return {"ok": True}


@app.get("/api/me")
def me(user: dict = Depends(require_user)):
    return public_user(user)


@app.post("/api/forgot-password")
def forgot_password(body: EmailIn):
    email = body.email.strip().lower()
    if not valid_email(email):
        raise HTTPException(400, "Enter a valid email address.")
    with connect() as db:
        user = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if user is None:
            raise HTTPException(400, "No account uses that email.")
        token = secrets.token_urlsafe(32)
        expires = (datetime.now(timezone.utc) + timedelta(hours=1)).replace(microsecond=0).isoformat()
        db.execute("DELETE FROM password_resets WHERE user_id = ?", (user["id"],))
        db.execute(
            "INSERT INTO password_resets (token, user_id, expires_at) VALUES (?, ?, ?)",
            (token, user["id"], expires),
        )
    return {"ok": True, "reset_path": f"/reset-password?token={token}"}


@app.post("/api/reset-password")
def reset_password(body: ResetIn):
    if not valid_password(body.password):
        raise HTTPException(400, "Use at least 8 characters, including a number.")
    with connect() as db:
        row = db.execute(
            "SELECT user_id, expires_at FROM password_resets WHERE token = ?",
            (body.token,),
        ).fetchone()
        if row is None or row["expires_at"] < now():
            raise HTTPException(400, "This reset link is invalid or has expired.")
        db.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (hash_password(body.password), row["user_id"]),
        )
        db.execute("DELETE FROM password_resets WHERE user_id = ?", (row["user_id"],))
        db.execute("DELETE FROM sessions WHERE user_id = ?", (row["user_id"],))
    return {"ok": True}


@app.put("/api/profile")
def update_profile(body: ProfileIn, user: dict = Depends(require_user)):
    name = body.name.strip()
    email = body.email.strip().lower()
    if len(name) < 2:
        raise HTTPException(400, "Enter your full name.")
    if not valid_email(email):
        raise HTTPException(400, "Enter a valid email address.")
    headline = (body.headline or user["headline"] or "Job seeker").strip() or "Job seeker"
    with connect() as db:
        taken = db.execute(
            "SELECT id FROM users WHERE email = ? AND id != ?",
            (email, user["id"]),
        ).fetchone()
        if taken:
            raise HTTPException(400, "An account with this email already exists.")
        db.execute(
            """UPDATE users
               SET name = ?, email = ?, education = ?, skills = ?, experience = ?, interests = ?, headline = ?
               WHERE id = ?""",
            (name, email, body.education.strip(), body.skills.strip(), body.experience.strip(), body.interests.strip(), headline, user["id"]),
        )
        updated = db.execute("SELECT * FROM users WHERE id = ?", (user["id"],)).fetchone()
    return public_user(updated)


@app.post("/api/change-password")
def change_password(body: PasswordIn, user: dict = Depends(require_user)):
    if not body.current:
        raise HTTPException(400, "Enter your current password.")
    if not verify_password(body.current, user["password_hash"]):
        raise HTTPException(400, "Current password is incorrect.")
    if not valid_password(body.next):
        raise HTTPException(400, "New password needs 8+ characters and a number.")
    with connect() as db:
        db.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(body.next), user["id"]))
    return {"ok": True}


def settings_payload(row) -> dict:
    return {
        "alerts": bool(row["alerts"]),
        "status_email": bool(row["status_email"]),
        "digest": bool(row["digest"]),
        "visible": bool(row["visible"]),
        "ai_use": bool(row["ai_use"]),
    }


@app.get("/api/settings")
def get_settings(user: dict = Depends(require_user)):
    with connect() as db:
        row = db.execute("SELECT * FROM settings WHERE user_id = ?", (user["id"],)).fetchone()
    return settings_payload(row)


@app.put("/api/settings")
def put_settings(body: SettingsIn, user: dict = Depends(require_user)):
    updates = {key: int(value) for key, value in body.model_dump().items() if value is not None}
    if not updates:
        raise HTTPException(400, "Nothing to update.")
    assignments = ", ".join(f"{key} = ?" for key in updates)
    with connect() as db:
        db.execute(
            f"UPDATE settings SET {assignments} WHERE user_id = ?",
            (*updates.values(), user["id"]),
        )
        row = db.execute("SELECT * FROM settings WHERE user_id = ?", (user["id"],)).fetchone()
    return settings_payload(row)


@app.get("/api/jobs")
def jobs(user: dict = Depends(require_user)):
    return all_jobs(user)


@app.get("/api/recommendations")
def recommendations(user: dict = Depends(require_user)):
    return sorted(all_jobs(user), key=lambda job: job["match"], reverse=True)


@app.get("/api/saved")
def saved(user: dict = Depends(require_user)):
    with connect() as db:
        rows = db.execute("SELECT job_id FROM saved_jobs WHERE user_id = ? ORDER BY job_id", (user["id"],)).fetchall()
    return [row["job_id"] for row in rows]


@app.post("/api/saved")
def toggle_saved(body: JobIn, user: dict = Depends(require_user)):
    with connect() as db:
        job = db.execute("SELECT id FROM jobs WHERE id = ?", (body.job_id,)).fetchone()
        if job is None:
            raise HTTPException(404, "Job not found.")
        existing = db.execute(
            "SELECT 1 FROM saved_jobs WHERE user_id = ? AND job_id = ?",
            (user["id"], body.job_id),
        ).fetchone()
        if existing:
            db.execute("DELETE FROM saved_jobs WHERE user_id = ? AND job_id = ?", (user["id"], body.job_id))
            return {"saved": False}
        db.execute("INSERT INTO saved_jobs (user_id, job_id) VALUES (?, ?)", (user["id"], body.job_id))
    return {"saved": True}


def application_payload(row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "company": row["company"],
        "date": row["applied_on"],
        "status": row["status"],
    }


@app.get("/api/applications")
def list_applications(user: dict = Depends(require_user)):
    with connect() as db:
        rows = db.execute(
            """SELECT applications.id, applications.status, applications.applied_on, jobs.title, jobs.company
               FROM applications JOIN jobs ON jobs.id = applications.job_id
               WHERE applications.user_id = ?
               ORDER BY applications.applied_on DESC, applications.id DESC""",
            (user["id"],),
        ).fetchall()
    return [application_payload(row) for row in rows]


@app.post("/api/applications")
def apply(body: JobIn, user: dict = Depends(require_user)):
    with connect() as db:
        job = db.execute("SELECT id FROM jobs WHERE id = ?", (body.job_id,)).fetchone()
        if job is None:
            raise HTTPException(404, "Job not found.")
        existing = db.execute(
            "SELECT id FROM applications WHERE user_id = ? AND job_id = ?",
            (user["id"], body.job_id),
        ).fetchone()
        if existing:
            return {"ok": True, "already": True}
        db.execute(
            "INSERT INTO applications (user_id, job_id, status, applied_on) VALUES (?, ?, 'Applied', ?)",
            (user["id"], body.job_id, today()),
        )
    return {"ok": True, "already": False}


@app.put("/api/applications/{application_id}")
def update_application(application_id: int, body: StatusIn, user: dict = Depends(require_user)):
    if body.status not in STATUSES:
        raise HTTPException(400, "Choose a valid status.")
    with connect() as db:
        owned = db.execute(
            "SELECT id FROM applications WHERE id = ? AND user_id = ?",
            (application_id, user["id"]),
        ).fetchone()
        if owned is None:
            raise HTTPException(404, "Application not found.")
        db.execute("UPDATE applications SET status = ? WHERE id = ?", (body.status, application_id))
    return {"ok": True, "status": body.status}


@app.get("/api/dashboard")
def dashboard(user: dict = Depends(require_user)):
    skills = skill_list(user["skills"])
    filled = [
        bool(user["name"]),
        bool(user["email"]),
        bool(user["education"]),
        bool(user["skills"]),
        bool(user["experience"]),
        bool(user["interests"]),
    ]
    with connect() as db:
        total = db.execute("SELECT COUNT(*) AS n FROM jobs").fetchone()["n"]
        applied = db.execute("SELECT COUNT(*) AS n FROM applications WHERE user_id = ?", (user["id"],)).fetchone()["n"]
        saved_count = db.execute("SELECT COUNT(*) AS n FROM saved_jobs WHERE user_id = ?", (user["id"],)).fetchone()["n"]
        status_rows = db.execute(
            "SELECT status, COUNT(*) AS n FROM applications WHERE user_id = ? GROUP BY status",
            (user["id"],),
        ).fetchall()
        resume = db.execute("SELECT analysis FROM resumes WHERE user_id = ?", (user["id"],)).fetchone()
    status = {name: 0 for name in STATUSES}
    for row in status_rows:
        if row["status"] in status:
            status[row["status"]] = row["n"]
    score = 0
    if resume:
        filled.append(True)
        score = json.loads(resume["analysis"]).get("score", 0)
    else:
        filled.append(False)
    completion = round(100 * sum(filled) / len(filled))
    missing = []
    if not user["education"]:
        missing.append("education")
    if not user["skills"]:
        missing.append("skills")
    if not user["experience"]:
        missing.append("experience")
    if not user["interests"]:
        missing.append("interests")
    if not resume:
        missing.append("a resume")
    if not missing:
        hint = "100% complete. Your profile is ready."
    else:
        hint = f"{completion}% complete. Add {', '.join(missing)} to reach 100%."
    first = user["name"].split()[0] if user["name"] else "there"
    return {
        "name": first,
        "completion": completion,
        "hint": hint,
        "total": total,
        "applied": applied,
        "saved": saved_count,
        "score": score,
        "status": status,
        "skills": skills,
    }


@app.post("/api/upload-resume")
async def upload_resume(resume: UploadFile = File(...), user: dict = Depends(require_user)):
    filename = resume.filename or ""
    if not filename.lower().endswith((".pdf", ".docx")):
        raise HTTPException(400, "Only PDF and DOCX files are supported.")
    data = await resume.read()
    if len(data) > MAX_RESUME_BYTES:
        raise HTTPException(400, "File is larger than 5 MB.")
    try:
        text = extract_text(filename, data)
    except Exception:
        raise HTTPException(400, "Could not read that file. Upload a text-based PDF or DOCX.")
    if len(text) < 20:
        raise HTTPException(400, "No readable text was found in that file.")
    jobs = all_jobs(user)
    pool = []
    for job in jobs:
        pool.extend(job["skills"])
    analysis = analyze_text(text, pool)
    folder = UPLOADS / str(user["id"])
    folder.mkdir(parents=True, exist_ok=True)
    safe_name = Path(filename).name
    (folder / safe_name).write_bytes(data)
    with connect() as db:
        db.execute(
            """INSERT INTO resumes (user_id, filename, text, analysis, updated_at)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(user_id) DO UPDATE SET
                 filename = excluded.filename,
                 text = excluded.text,
                 analysis = excluded.analysis,
                 updated_at = excluded.updated_at""",
            (user["id"], safe_name, text, json.dumps(analysis), now()),
        )
        if not user["skills"] and analysis["skills"]:
            db.execute("UPDATE users SET skills = ? WHERE id = ?", (", ".join(analysis["skills"]), user["id"]))
        if not user["education"] and analysis["education"] != "Education section not detected":
            db.execute("UPDATE users SET education = ? WHERE id = ?", (analysis["education"], user["id"]))
    return {"ok": True}


def stored_analysis(user: dict) -> tuple[str, dict]:
    row = load_resume(user["id"])
    if row is None:
        raise HTTPException(400, "Upload a resume first.")
    return row["text"], json.loads(row["analysis"])


@app.post("/api/analyze-resume")
def analyze_resume(user: dict = Depends(require_user)):
    _text, analysis = stored_analysis(user)
    return analysis


@app.post("/api/optimize-resume")
def optimize_resume(body: OptimizeIn | None = None, user: dict = Depends(require_user)):
    text, analysis = stored_analysis(user)
    if body and body.job_description and body.job_description.strip():
        analysis = jd_match(text, body.job_description.strip(), analysis)
        save_analysis(user["id"], analysis)
    return analysis


@app.post("/api/generate-cover-letter")
def generate(body: GenerateIn, user: dict = Depends(require_user)):
    skills = skill_list(user["skills"])
    with connect() as db:
        row = db.execute("SELECT * FROM jobs WHERE id = ?", (body.job_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Job not found.")
    job = job_row(row, skills)
    return cover_letter(user["name"], body.tone, job, skills or job["skills"])


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=5000)
