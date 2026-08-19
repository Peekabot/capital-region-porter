from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_
from typing import List, Optional
from datetime import datetime, timezone

from models import Resource, ResourceCreate, ResourceOut, RouteRequest, RouteResponse
from database import get_db, init_db, seed_db
from grok_router import route_with_grok

app = FastAPI(
    title="Capital Region Porter Backend",
    description="Lightweight resource router for food, shelter, and basic needs. Grok-powered intelligent matching.",
    version="0.1.0",
)


@app.on_event("startup")
async def startup():
    await init_db()
    await seed_db()


@app.get("/health")
async def health():
    return {"status": "ok", "service": "porter-backend"}


@app.get("/resources", response_model=List[ResourceOut])
async def list_resources(
    category: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    active_only: bool = True,
    db: AsyncSession = Depends(get_db),
):
    q = select(Resource)
    if active_only:
        q = q.where(Resource.is_active == True)
    if category:
        q = q.where(Resource.category == category)
    if city:
        q = q.where(Resource.city.ilike(f"%{city}%"))
    q = q.order_by(Resource.priority, Resource.name)
    result = await db.execute(q)
    return result.scalars().all()


@app.get("/resources/{resource_id}", response_model=ResourceOut)
async def get_resource(resource_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Resource).where(Resource.id == resource_id))
    r = result.scalar_one_or_none()
    if not r:
        raise HTTPException(404, "Resource not found")
    return r


@app.post("/resources", response_model=ResourceOut)
async def create_resource(payload: ResourceCreate, db: AsyncSession = Depends(get_db)):
    r = Resource(
        **payload.model_dump(),
        last_verified=datetime.now(timezone.utc),
        is_active=True,
    )
    db.add(r)
    await db.commit()
    await db.refresh(r)
    return r


@app.patch("/resources/{resource_id}/verify")
async def verify_resource(resource_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Resource).where(Resource.id == resource_id))
    r = result.scalar_one_or_none()
    if not r:
        raise HTTPException(404, "Resource not found")
    r.last_verified = datetime.now(timezone.utc)
    await db.commit()
    return {"id": resource_id, "last_verified": r.last_verified}


@app.post("/route", response_model=RouteResponse)
async def route_need(request: RouteRequest, db: AsyncSession = Depends(get_db)):
    """Main intelligent routing endpoint. Pass natural language need; Grok selects + explains."""
    # Pull active candidates, optionally filtered by rough city
    q = select(Resource).where(Resource.is_active == True)
    if request.city and request.city.lower() not in ("capital region", "any", ""):
        q = q.where(
            or_(
                Resource.city.ilike(f"%{request.city}%"),
                Resource.city == "Capital Region",
                Resource.county.ilike(f"%{request.city}%"),
            )
        )
    # Prefer high priority
    q = q.order_by(Resource.priority)
    result = await db.execute(q)
    candidates = result.scalars().all()

    if not candidates:
        raise HTTPException(404, "No active resources found")

    # Convert to Pydantic
    candidate_outs = [ResourceOut.model_validate(c) for c in candidates]

    # Let Grok reason over them
    response = await route_with_grok(request, candidate_outs)
    return response


@app.get("/")
async def root():
    return {
        "service": "Capital Region Porter Backend",
        "endpoints": {
            "GET /resources": "List resources (filter by ?category=shelter|food|entry_point &city=)",
            "GET /resources/{id}": "Single resource",
            "POST /resources": "Add new resource",
            "PATCH /resources/{id}/verify": "Mark as just verified",
            "POST /route": "Intelligent routing — body: {need: str, city?: str, max_results?: int}",
            "GET /health": "Health check",
        },
        "docs": "/docs",
    }
