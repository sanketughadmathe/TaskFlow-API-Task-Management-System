"""
TaskFlow API - Versioned Router Registry
"""
from fastapi import APIRouter

# TODO: Import feature routers as they are implemented
# from features.auth.routers import router as auth_router
# from features.tasks.v1.routers import router as tasks_v1_router
# from features.projects.v1.routers import router as projects_v1_router
# from features.users.v1.routers import router as users_v1_router

api_router = APIRouter()

# Authentication routes (no versioning needed)
# api_router.include_router(auth_router, prefix="/auth", tags=["authentication"])

# Version 1 routes
v1_router = APIRouter(prefix="/v1", tags=["v1"])
# v1_router.include_router(tasks_v1_router, prefix="/tasks")
# v1_router.include_router(projects_v1_router, prefix="/projects")
# v1_router.include_router(users_v1_router, prefix="/users")

# Mount versioned routers
api_router.include_router(v1_router)

# TODO: Add v2 routes when needed for API evolution
