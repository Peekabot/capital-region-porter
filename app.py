import os
from datetime import datetime, timezone
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import select
import httpx
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///porter.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

XAI_API_KEY = os.getenv("XAI_API_KEY")
XAI_API_BASE = os.getenv("XAI_API_BASE", "https://api.x.ai/v1")
GROK_MODEL = os.getenv("GROK_MODEL", "grok-4")


class Resource(db.Model):
    __tablename__ = "resources"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    subcategory = db.Column(db.String(50))
    address = db.Column(db.String(300))
    city = db.Column(db.String(50), default="Albany")
    county = db.Column(db.String(50), default="Albany")
    phone = db.Column(db.String(50))
    hours = db.Column(db.Text)
    notes = db.Column(db.Text)
    eligibility = db.Column(db.Text)
    last_verified = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    capacity_notes = db.Column(db.Text)
    priority = db.Column(db.Integer, default=5)
    tags = db.Column(db.String(300))

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "subcategory": self.subcategory,
            "address": self.address,
            "city": self.city,
            "county": self.county,
            "phone": self.phone,
            "hours": self.hours,
            "notes": self.notes,
            "eligibility": self.eligibility,
            "last_verified": self.last_verified.isoformat() if self.last_verified else None,
            "is_active": self.is_active,
            "capacity_notes": self.capacity_notes,
            "priority": self.priority,
            "tags": self.tags,
        }


SEED_RESOURCES = [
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
        "tags": "211,referral,master,24/7",
    },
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
        "tags": "shelter,meals,code_blue,clothing,clinic,albany",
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
        "tags": "shelter,code_blue,drop-in,albany,iph",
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
        "tags": "hotline,intake,after-hours,albany,hatas",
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
        "tags": "shelter,food,albany,iph",
    },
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
        "tags": "shelter,code_blue,meals,showers,schenectady",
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
        "tags": "shelter,meals,code_blue,schenectady,families",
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
        "tags": "shelter,code_blue,schenectady,gender-specific",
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
        "tags": "shelter,code_blue,women,children,schenectady",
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
        "tags": "dss,intake,after-hours,schenectady",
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
        "tags": "shelter,youth,schenectady",
    },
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
        "tags": "food,pantry,referral,capital-region",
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
        "tags": "food,meals,pantry,albany",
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
        "tags": "food,pantry,albany",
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
        "tags": "food,pantry,albany,emergency",
    },
]


def seed_db():
    if Resource.query.first():
        return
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
        db.session.add(r)
    db.session.commit()
    print(f"Seeded {len(SEED_RESOURCES)} resources.")


def route_with_grok(need: str, city: str, max_results: int, candidates: list) -> dict:
    if not XAI_API_KEY:
        top = sorted(candidates, key=lambda r: r.priority)[:max_results]
        return {
            "recommended": [r.to_dict() for r in top],
            "reasoning": "XAI_API_KEY not set — returning priority-sorted candidates.",
            "instructions": "Call 211 or the highest-priority number above. Verify current capacity yourself.",
            "follow_up": "Set XAI_API_KEY in .env for intelligent routing.",
        }

    resource_lines = []
    for r in candidates:
        line = (
            f"- ID {r.id}: {r.name} | {r.category}/{r.subcategory or ''} | {r.city} | "
            f"Phone: {r.phone or 'N/A'} | Hours: {r.hours or 'N/A'} | "
            f"Notes: {(r.notes or '')[:180]} | Priority: {r.priority}"
        )
        resource_lines.append(line)
    resources_block = "\n".join(resource_lines)

    system_prompt = """You are a crisis resource router for the Capital Region of New York (Albany, Schenectady, Troy area).
Your job is to recommend the best currently relevant resources for a person in need of food, shelter, or basic hygiene.
Be concrete, calm, and actionable. Prefer verified high-priority options. Always mention calling 211 if the situation is complex.
Never invent resources. Only use the provided list.
Output format (strict):
REASONING: <2-4 sentences explaining the match>
INSTRUCTIONS: <clear step-by-step what the person should do right now, including addresses and phone numbers>
FOLLOW_UP: <optional one-liner next step or verification tip>
RECOMMENDED_IDS: <comma-separated list of resource IDs you selected, highest priority first>
"""

    user_prompt = f"""Person's stated need:
{need}

Location preference: {city or 'Capital Region'}

Available resources:
{resources_block}

Select the best 1-{max_results} options and give precise routing instructions."""

    headers = {
        "Authorization": f"Bearer {XAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROK_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.2,
        "max_tokens": 800,
    }

    with httpx.Client(timeout=45.0) as client:
        resp = client.post(f"{XAI_API_BASE}/chat/completions", headers=headers, json=payload)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]

    reasoning = ""
    instructions = ""
    follow_up = None
    recommended_ids = []

    for line in content.splitlines():
        line = line.strip()
        if line.upper().startswith("REASONING:"):
            reasoning = line.split(":", 1)[1].strip()
        elif line.upper().startswith("INSTRUCTIONS:"):
            instructions = line.split(":", 1)[1].strip()
        elif line.upper().startswith("FOLLOW_UP:"):
            follow_up = line.split(":", 1)[1].strip()
        elif line.upper().startswith("RECOMMENDED_IDS:"):
            ids_str = line.split(":", 1)[1].strip()
            recommended_ids = [int(x.strip()) for x in ids_str.split(",") if x.strip().isdigit()]

    if not recommended_ids:
        recommended_ids = [r.id for r in sorted(candidates, key=lambda x: x.priority)[:max_results]]
        if not reasoning:
            reasoning = content[:400]
        if not instructions:
            instructions = "See recommended resources below. Call the primary phone number and confirm capacity."

    id_map = {r.id: r for r in candidates}
    recommended = [id_map[i] for i in recommended_ids if i in id_map]
    if not recommended:
        recommended = sorted(candidates, key=lambda r: r.priority)[:max_results]

    return {
        "recommended": [r.to_dict() for r in recommended],
        "reasoning": reasoning or "Matched on category, priority, and location.",
        "instructions": instructions or "Contact the top recommended resource and verify current availability.",
        "follow_up": follow_up,
    }


@app.route("/")
def root():
    return jsonify({
        "service": "Capital Region Porter (Flask)",
        "endpoints": {
            "GET /health": "Health check",
            "GET /resources": "List resources (?category= &city=)",
            "POST /route": "Intelligent routing {need, city?, max_results?}",
        },
    })


@app.route("/health")
def health():
    return jsonify({"status": "ok", "service": "porter-flask"})


@app.route("/resources")
def list_resources():
    category = request.args.get("category")
    city = request.args.get("city")
    q = Resource.query.filter_by(is_active=True)
    if category:
        q = q.filter_by(category=category)
    if city:
        q = q.filter(Resource.city.ilike(f"%{city}%"))
    q = q.order_by(Resource.priority, Resource.name)
    return jsonify([r.to_dict() for r in q.all()])


@app.route("/route", methods=["POST"])
def route():
    data = request.get_json(force=True) or {}
    need = data.get("need", "").strip()
    if not need:
        return jsonify({"error": "need is required"}), 400

    city = data.get("city", "Albany")
    max_results = int(data.get("max_results", 3))

    q = Resource.query.filter_by(is_active=True)
    if city and city.lower() not in ("capital region", "any", ""):
        q = q.filter(
            db.or_(
                Resource.city.ilike(f"%{city}%"),
                Resource.city == "Capital Region",
                Resource.county.ilike(f"%{city}%"),
            )
        )
    candidates = q.order_by(Resource.priority).all()
    if not candidates:
        return jsonify({"error": "No active resources found"}), 404

    result = route_with_grok(need, city, max_results, candidates)
    return jsonify(result)


with app.app_context():
    db.create_all()
    seed_db()


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8000)
