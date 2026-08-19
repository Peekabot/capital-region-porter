from datetime import datetime
from typing import Optional, List
from sqlalchemy import String, Text, DateTime, Boolean, Float, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from pydantic import BaseModel, Field


class Base(DeclarativeBase):
    pass


class Resource(Base):
    __tablename__ = "resources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # shelter, food, hygiene, entry_point, other
    subcategory: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # e.g. code_blue, youth, pantry
    address: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    city: Mapped[str] = mapped_column(String(50), default="Albany")
    county: Mapped[str] = mapped_column(String(50), default="Albany")
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    hours: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    eligibility: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    last_verified: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    capacity_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    priority: Mapped[int] = mapped_column(Integer, default=5)  # 1=highest for crisis
    tags: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)  # comma-separated


# Pydantic schemas
class ResourceCreate(BaseModel):
    name: str
    category: str
    subcategory: Optional[str] = None
    address: Optional[str] = None
    city: str = "Albany"
    county: str = "Albany"
    phone: Optional[str] = None
    hours: Optional[str] = None
    notes: Optional[str] = None
    eligibility: Optional[str] = None
    capacity_notes: Optional[str] = None
    priority: int = 5
    tags: Optional[str] = None


class ResourceOut(BaseModel):
    id: int
    name: str
    category: str
    subcategory: Optional[str]
    address: Optional[str]
    city: str
    county: str
    phone: Optional[str]
    hours: Optional[str]
    notes: Optional[str]
    eligibility: Optional[str]
    last_verified: Optional[datetime]
    is_active: bool
    capacity_notes: Optional[str]
    priority: int
    tags: Optional[str]

    class Config:
        from_attributes = True


class RouteRequest(BaseModel):
    need: str = Field(..., description="Natural language description of the person's need, location, constraints")
    city: Optional[str] = "Albany"
    include_code_blue: bool = True
    max_results: int = 5


class RouteResponse(BaseModel):
    recommended: List[ResourceOut]
    reasoning: str
    instructions: str
    follow_up: Optional[str] = None
