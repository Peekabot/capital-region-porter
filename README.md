# Capital Region Porter Backend

Lightweight FastAPI backend that turns the "quartermaster / online porter" idea into a working service for routing people to free food, shelter, and basic needs in the Albany–Schenectady area.

## Features

- SQLite resource database seeded with the high-utility entries we mapped
- CRUD-ish endpoints for resources + verification timestamp
- **Grok-powered `/route` endpoint**: natural language need → ranked resources + concrete instructions
- Falls back cleanly if no `XAI_API_KEY` is set

## Quick start

```bash
git clone https://github.com/Peekabot/capital-region-porter.git
cd capital-region-porter
python -m venv .venv
source .venv/bin/activate   # or Windows equivalent
pip install -r requirements.txt
cp .env.example .env
# edit .env and add your XAI_API_KEY
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Open http://localhost:8000/docs for the interactive API.

## Example routing call

```bash
curl -X POST http://localhost:8000/route \
  -H "Content-Type: application/json" \
  -d '{
    "need": "I am in downtown Albany, it is 28 degrees, I need a place to sleep tonight and maybe food",
    "city": "Albany",
    "include_code_blue": true,
    "max_results": 3
  }'
```

## Design notes

- Priority field (1 = crisis critical) drives sorting before Grok sees the list.
- Grok only ever sees the current candidate set; it cannot invent new places.
- Keep the human in the loop for the final hand-off. This is facilitation, not case management.
