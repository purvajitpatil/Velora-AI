from fastapi import APIRouter

from app.api.v1 import auth, users, workspaces, documents, reports, dashboard, search, audit, admin

router = APIRouter(prefix="/api/v1")

router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
router.include_router(users.router, prefix="/users", tags=["Users"])
router.include_router(workspaces.router, prefix="/workspaces", tags=["Workspaces"])
router.include_router(documents.router, prefix="/workspaces", tags=["Documents"])
router.include_router(reports.router, prefix="/workspaces", tags=["Reports"])
router.include_router(dashboard.router, prefix="/workspaces", tags=["Dashboard"])
router.include_router(search.router, prefix="/workspaces", tags=["Search"])
router.include_router(audit.router, prefix="/workspaces", tags=["Audit"])
router.include_router(admin.router, prefix="/admin", tags=["Admin"])
