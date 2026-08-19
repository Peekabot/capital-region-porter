# Capital Region Porter (Flask)

WSGI-friendly Flask version for free-tier PythonAnywhere + Pythonista client.

## Deploy on PythonAnywhere (free tier)

1. Open a Bash console on PythonAnywhere.
2. Clone / switch to flask branch:
   ```bash
   git clone https://github.com/Peekabot/capital-region-porter.git
   cd capital-region-porter
   git checkout flask
   ```
3. Create virtualenv:
   ```bash
   mkvirtualenv porter --python=python3.10
   pip install -r requirements.txt
   ```
4. Copy env and add your key:
   ```bash
   cp .env.example .env
   # edit .env → put real XAI_API_KEY
   ```
5. Web tab → Add a new web app → Manual configuration → Python 3.10
6. Edit the WSGI file (link on the Web tab) so it looks like this (replace YOURUSERNAME):

   ```python
   import sys
   path = '/home/YOURUSERNAME/capital-region-porter'
   if path not in sys.path:
       sys.path.append(path)

   from app import app as application
   ```

7. Reload the web app.

Your API is now at `https://YOURUSERNAME.pythonanywhere.com`

## Pythonista client

```python
import requests

BASE = "https://YOURUSERNAME.pythonanywhere.com"

def route(need, city="Albany", max_results=3):
    r = requests.post(f"{BASE}/route", json={
        "need": need,
        "city": city,
        "max_results": max_results
    }, timeout=30)
    r.raise_for_status()
    return r.json()

need = input("Need? > ").strip()
city = input("City (Albany): ").strip() or "Albany"
result = route(need, city)

print("\nReasoning:", result.get("reasoning"))
print("\nInstructions:", result.get("instructions"))
if result.get("follow_up"):
    print("\nFollow-up:", result["follow_up"])
print("\nRecommended:")
for res in result.get("recommended", []):
    print(f"• {res['name']}  {res.get('phone') or ''}")
    if res.get("address"):
        print(f"  {res['address']}, {res['city']}")
```
