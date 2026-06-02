from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware

from app.database import engine, Base
from app.routes.auth_routes import router as auth_router
from app.routes.protected import router as protected_router
from app.config import settings

# Create all DB tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Auth System",
    description="JWT + bcrypt + Google OAuth authentication API",
    version="1.0.0",
)

# Required for OAuth session handling
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)

# Register routers
app.include_router(auth_router)
app.include_router(protected_router)

@app.get("/")
def root():
    return {"message": "Auth System API is running", "docs": "/docs"}
