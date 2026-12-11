# JD Candidate Matcher AI
Mobile-friendly Flask prototype that takes a job title and JD and generates public search links scoped to Naukri, Indeed, and Foundit.

## Limitations
- Does not scrape candidate records, bypass logins, or automate access to these sites.
- Search results may not show candidate profiles; review results manually and comply with platform terms and privacy requirements.
- Keyword extraction is frequency-based, not semantic AI matching.
- Salary/pay terms are omitted from search phrases.

## Render settings
Runtime: Python 3
Build command: `pip install -r requirements.txt`
Start command: `gunicorn app:app`
Free instance is suitable for a demo.

## Run locally
`pip install -r requirements.txt`
`python app.py`
