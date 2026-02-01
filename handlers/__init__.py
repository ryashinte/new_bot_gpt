from aiogram import Router

from .start import router as start_router
from .chat import router as chat_router
from .subscription import router as subscription_router
from .profile import router as profile_router
from .capabilities import router as capabilities_router
from .ideas import router as ideas_router
from .admin import router as admin_router

def get_root_router() -> Router:
    root = Router()
    root.include_router(start_router)
    root.include_router(chat_router)
    root.include_router(subscription_router)
    root.include_router(profile_router)
    root.include_router(capabilities_router)
    root.include_router(ideas_router)
    root.include_router(admin_router)
    return root
