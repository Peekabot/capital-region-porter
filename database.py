from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
from models import Base, Resource
from datetime import datetime, timezone
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./porter.db")

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


# Seed data from the mapped entries
SEED_RESOURCES = [
    # Entry point
    {
        "name": "211 NENY (United Way)",
        "category": "entry_point",
        "subcategory": "master_directory",
        "address": None,
        "city": "Capital Region",
        "county": "Multiple",
        "phone": "211",
        "hours": "24/7",
        "notes": "Call 211 or text ZIP to 898-211. Master directory for food, shelter, all human services.",
        "eligibility": "Anyone",
        "capacity_notes": None,
        "priority": 1,
        "tags": "211,referral,master,24/7"
    },
    # Albany Shelters
    {
        "name": "Capital City Rescue Mission",
        "category": "shelter",
        "subcategory": "code_blue",
        "address": "259 South Pearl Street",
        "city": "Albany",
        "county": "Albany",
        "phone": "(518) 462-0459",
        "hours": "Daily; meals and shelter available",
        "notes": "Core shelter. Provides meals (~800/day), shelter (~256 beds), clothing, free health clinic, learning center. Code Blue location.",
        "eligibility": "Adults experiencing homelessness",
        "capacity_notes": "Check current availability; high demand in winter",
        "priority": 1,
        "tags": "shelter,meals,code_blue,clothing,clinic,albany"
    },
    {
        "name": "Safe Haven Drop-In / IPH",
        "category": "shelter",
        "subcategory": "code_blue",
        "address": "26 South Swan Street",
        "city": "Albany",
        "county": "Albany",
        "phone": "(518) 694-8899",
        "hours": "Seasonal Code Blue: typically Nov 15–Mar 31, evening to morning",
        "notes": "Interfaith Partnership for the Homeless Safe Haven. Drop-in style. Code Blue location.",
        "eligibility": "Adults",
        "capacity_notes": "Seasonal; verify hours",
        "priority": 2,
        "tags": "shelter,code_blue,drop-in,albany,iph"
    },
    {
        "name": "HATAS Homeless Hotline",
        "category": "shelter",
        "subcategory": "intake",
        "address": "138 Central Ave (admin)",
        "city": "Albany",
        "county": "Albany",
        "phone": "(518) 463-2124",
        "hours": "After-hours emergency placement (typically 4PM–12AM+)",
        "notes": "Homeless & Travelers Aid Society. Central intake for after-hours shelter placement. Partners with shelters, police, hospitals, CDTA.",
        "eligibility": "Anyone needing emergency shelter",
        "capacity_notes": "Call for current placement options",
        "priority": 1,
        "tags": "hotline,intake,after-hours,albany,hatas"
    },
    {
        "name": "Interfaith Partnership for the Homeless (IPH)",
        "category": "shelter",
        "subcategory": "emergency",
        "address": "176 Sheridan Ave",
        "city": "Albany",
        "county": "Albany",
        "phone": "(518) 434-8021",
        "hours": "Emergency shelter services",
        "notes": "Emergency overnight shelter and food. Also drop-in center.",
        "eligibility": "Homeless individuals",
        "capacity_notes": None,
        "priority": 2,
        "tags": "shelter,food,albany,iph"
    },
    # Schenectady Shelters
    {
        "name": "Bethesda House",
        "category": "shelter",
        "subcategory": "code_blue",
        "address": "834 State Street (State & Catherine)",
        "city": "Schenectady",
        "county": "Schenectady",
        "phone": "(518) 374-7873 / (518) 557-9906",
        "hours": "Overnight shelter typically 6PM–7AM; community meal daily",
        "notes": "All adults, no restrictions. Beds, showers, supper & breakfast. Housing-first model. Code Blue primary.",
        "eligibility": "All adults",
        "capacity_notes": "High demand; Code Blue expands access",
        "priority": 1,
        "tags": "shelter,code_blue,meals,showers,schenectady"
    },
    {
        "name": "City Mission of Schenectady",
        "category": "shelter",
        "subcategory": "code_blue",
        "address": "425 Hamilton Street",
        "city": "Schenectady",
        "county": "Schenectady",
        "phone": "(518) 579-9339 / (518) 346-2275",
        "hours": "Shelter + take-out meals M-Sat ~4:30–5:30PM",
        "notes": "Core shelter for men, women, children. Meals, transitional housing, jobs training, thrift shop.",
        "eligibility": "Adults and families",
        "capacity_notes": "Over 100 beds capacity historically",
        "priority": 1,
        "tags": "shelter,meals,code_blue,schenectady,families"
    },
    {
        "name": "Bridges of NY",
        "category": "shelter",
        "subcategory": "code_blue",
        "address": "428 Duane Ave",
        "city": "Schenectady",
        "county": "Schenectady",
        "phone": "Men: (518) 775-9277 / Women: (518) 775-8087",
        "hours": "Code Blue / emergency",
        "notes": "Gender-specific lines. Code Blue partner.",
        "eligibility": "Adults by gender",
        "capacity_notes": None,
        "priority": 2,
        "tags": "shelter,code_blue,schenectady,gender-specific"
    },
    {
        "name": "Salvation Army Evangeline Booth Miracle Home",
        "category": "shelter",
        "subcategory": "code_blue",
        "address": "168 Lafayette Street",
        "city": "Schenectady",
        "county": "Schenectady",
        "phone": "(518) 370-0276",
        "hours": "Temporary shelter",
        "notes": "Women and women with children only. 18-bed crisis shelter. DSS referrals preferred.",
        "eligibility": "Women and women with children",
        "capacity_notes": "Limited beds",
        "priority": 2,
        "tags": "shelter,code_blue,women,children,schenectady"
    },
    {
        "name": "Schenectady DSS On-Call",
        "category": "shelter",
        "subcategory": "intake",
        "address": "797 Broadway",
        "city": "Schenectady",
        "county": "Schenectady",
        "phone": "(518) 382-0383 (after 4:30 PM)",
        "hours": "After-hours emergency",
        "notes": "Department of Social Services on-call for emergency placement after business hours.",
        "eligibility": "Anyone needing emergency assistance",
        "capacity_notes": None,
        "priority": 1,
        "tags": "dss,intake,after-hours,schenectady"
    },
    {
        "name": "Safe Inc. Youth Shelter",
        "category": "shelter",
        "subcategory": "youth",
        "address": "1344 Albany Street",
        "city": "Schenectady",
        "county": "Schenectady",
        "phone": "(518) 374-5178",
        "hours": "24/7 crisis",
        "notes": "Certified youth shelter ages 16-20.",
        "eligibility": "Youth ages 16-20",
        "capacity_notes": None,
        "priority": 1,
        "tags": "shelter,youth,schenectady"
    },
    # Food
    {
        "name": "Food Pantries for the Capital District Referral Line",
        "category": "food",
        "subcategory": "referral",
        "address": None,
        "city": "Capital Region",
        "county": "Multiple",
        "phone": "(518) 458-1167",
        "hours": "Business hours; leaves message for callback",
        "notes": "Best first call to locate open pantries near the person. Covers Albany, Rensselaer, Saratoga, Schenectady.",
        "eligibility": "Anyone food-insecure",
        "capacity_notes": None,
        "priority": 1,
        "tags": "food,pantry,referral,capital-region"
    },
    {
        "name": "Focus Churches of Albany",
        "category": "food",
        "subcategory": "pantry_meals",
        "address": "275 State Street / 85 Chestnut St (breakfast)",
        "city": "Albany",
        "county": "Albany",
        "phone": "(518) 443-0460",
        "hours": "Varies by site; breakfast and pantry access",
        "notes": "Interfaith network. Meals and pantry.",
        "eligibility": "Open",
        "capacity_notes": None,
        "priority": 3,
        "tags": "food,meals,pantry,albany"
    },
    {
        "name": "Sister Maureen Joyce Center",
        "category": "food",
        "subcategory": "pantry",
        "address": "315 Sheridan Ave",
        "city": "Albany",
        "county": "Albany",
        "phone": "(518) 314-0859",
        "hours": "Check current",
        "notes": "Pantry with fresh food and groceries.",
        "eligibility": "Open to those in need",
        "capacity_notes": None,
        "priority": 3,
        "tags": "food,pantry,albany"
    },
    {
        "name": "Trinity Alliance",
        "category": "food",
        "subcategory": "pantry",
        "address": "15 Trinity Place / 47 Lark St",
        "city": "Albany",
        "county": "Albany",
        "phone": None,
        "hours": "Same-day emergency possible",
        "notes": "Emergency food requests; ID and proof of address often required; typically twice monthly limit.",
        "eligibility": "With documentation",
        "capacity_notes": "Limited frequency",
        "priority": 3,
        "tags": "food,pantry,albany,emergency"
    },
]


async def seed_db():
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Resource).limit(1))
        if result.scalar_one_or_none():
            return  # already seeded

        now = datetime.now(timezone.utc)
        for item in SEED_RESOURCES:
            r = Resource(
                name=item["name"],
                category=item["category"],
                subcategory=item.get("subcategory"),
                address=item.get("address"),
                city=item["city"],
                county=item["county"],
                phone=item.get("phone"),
                hours=item.get("hours"),
                notes=item.get("notes"),
                eligibility=item.get("eligibility"),
                last_verified=now,
                is_active=True,
                capacity_notes=item.get("capacity_notes"),
                priority=item.get("priority", 5),
                tags=item.get("tags"),
            )
            session.add(r)
        await session.commit()
        print(f"Seeded {len(SEED_RESOURCES)} resources.")
