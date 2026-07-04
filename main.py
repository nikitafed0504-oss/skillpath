from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.routers import auth as auth_router
from app.routers import ai as ai_router
from app.routers import tests as tests_router

app = FastAPI(title="SkillPath API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(ai_router.router)
app.include_router(tests_router.router)

# Отдаём фронтенд как статику
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", include_in_schema=False)
def index():
    return FileResponse("static/index.html")

@app.get("/auth", include_in_schema=False)
def auth():
    return FileResponse("static/auth.html")

@app.get("/dashboard", include_in_schema=False)
def dashboard():
    return FileResponse("static/dashboard.html")

@app.get("/interview", include_in_schema=False)
def interview():
    return FileResponse("static/interview.html")

@app.get("/health", tags=["System"])
def health():
    return {"status": "ok"}

@app.get("/tests", include_in_schema=False)
def tests_page():
    return FileResponse("static/tests.html")