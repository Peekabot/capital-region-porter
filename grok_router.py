import os
import httpx
from typing import List
from models import ResourceOut, RouteRequest, RouteResponse
from dotenv import load_dotenv

load_dotenv()

XAI_API_KEY = os.getenv("XAI_API_KEY")
XAI_API_BASE = os.getenv("XAI_API_BASE", "https://api.x.ai/v1")
GROK_MODEL = os.getenv("GROK_MODEL", "grok-4")


async def route_with_grok(request: RouteRequest, candidates: List[ResourceOut]) -> RouteResponse:
    """Use Grok to select and explain the best routing from candidate resources."""
    if not XAI_API_KEY:
        # Fallback without Grok
        top = sorted(candidates, key=lambda r: r.priority)[: request.max_results]
        return RouteResponse(
            recommended=top,
            reasoning="XAI_API_KEY not set — returning priority-sorted candidates without LLM reasoning.",
            instructions="Call 211 or the highest-priority number above. Verify current capacity yourself.",
            follow_up="Set XAI_API_KEY in .env for intelligent routing.",
        )

    # Build compact resource summary for the prompt
    resource_lines = []
    for r in candidates:
        line = f"- ID {r.id}: {r.name} | {r.category}/{r.subcategory or ''} | {r.city} | Phone: {r.phone or 'N/A'} | Hours: {r.hours or 'N/A'} | Notes: {(r.notes or '')[:180]} | Priority: {r.priority}"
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
{request.need}

Location preference: {request.city or 'Capital Region'}
Code Blue context relevant: {request.include_code_blue}

Available resources:
{resources_block}

Select the best 1-{request.max_results} options and give precise routing instructions."""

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

    async with httpx.AsyncClient(timeout=45.0) as client:
        resp = await client.post(f"{XAI_API_BASE}/chat/completions", headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"]

    # Parse the structured response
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

    # Fallback if parsing fails
    if not recommended_ids:
        recommended_ids = [r.id for r in sorted(candidates, key=lambda x: x.priority)[: request.max_results]]
        if not reasoning:
            reasoning = content[:400]
        if not instructions:
            instructions = "See recommended resources below. Call the primary phone number and confirm capacity."

    id_to_resource = {r.id: r for r in candidates}
    recommended = [id_to_resource[i] for i in recommended_ids if i in id_to_resource]

    if not recommended:
        recommended = sorted(candidates, key=lambda r: r.priority)[: request.max_results]

    return RouteResponse(
        recommended=recommended,
        reasoning=reasoning or "Matched on category, priority, and location.",
        instructions=instructions or "Contact the top recommended resource and verify current availability.",
        follow_up=follow_up,
    )
