from fastapi import FastAPI
from app.database import Base,engine
from app.routers.listings import router as listing_router

Base.metadata.create_all(bind=engine)


app = FastAPI(title='ZameenIQ API',description='ZameenIQ Listings Service')
app.include_router(listing_router)

@app.get('/health')
def health():
    return {"status": "ok"}