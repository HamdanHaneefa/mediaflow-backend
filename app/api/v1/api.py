from fastapi import APIRouter
from app.api.v1.endpoints import contacts, projects, tasks, transactions, settings, account_groups, assets, asset_reviews, leads, auth, bookings, locations

api_router = APIRouter()

# Register sub-routers
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(contacts.router, prefix="/contacts", tags=["Contacts"])
api_router.include_router(locations.router, prefix="/locations", tags=["Locations"])
api_router.include_router(projects.router, prefix="/projects", tags=["Projects"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])
api_router.include_router(transactions.router, prefix="/transactions", tags=["Transactions"])
api_router.include_router(account_groups.router, prefix="/account-groups", tags=["Account Groups"])
api_router.include_router(settings.router, prefix="/settings", tags=["Settings"])
api_router.include_router(assets.router, prefix="/assets", tags=["Assets"])
api_router.include_router(asset_reviews.router, prefix="/asset-reviews", tags=["Asset Reviews"])
api_router.include_router(leads.router, prefix="/leads", tags=["Leads"])
api_router.include_router(bookings.router, prefix="/bookings", tags=["Bookings"])
