# resume-matcher-ai

Seeded synthetic data for a resume/job matcher. Runs on a laptop CPU, no API keys. Needs Python 3.10+.

## Setup (3 steps)

1. Create and activate a virtual environment
   - macOS/Linux: `python3 -m venv .venv && source .venv/bin/activate`
   - Windows (PowerShell): `python -m venv .venv; .venv\Scripts\Activate.ps1`
2. Install: `pip install -r requirements.txt`
3. Generate and test: `python -m matcher.data_gen` then `pytest`

## Sample output (seed 42)

    candidates: 300
    jobs: 60
    outcomes: 1200
    shortlisted: 429

Files are written to `data/synthetic/*.jsonl` (git-ignored; regenerate any time).

## Schema

| File | Fields |
|---|---|
| candidates | candidate_id, city, years_exp, raw_skills, resume_text |
| jobs | job_id, title, required_skills, preferred_skills, created_at |
| outcomes | candidate_id, job_id, applied_at, shortlisted (0/1) |

Timestamps fall between 2026-01-01 and 2026-07-01. Skill strings are deliberately messy
(casing, stray spaces, aliases), and some fresh-grad profiles are sparse.
`shortlisted` is simulated from skill overlap plus randomness; it is not real hiring data.
