"""Seeded synthetic candidates, jobs and application outcomes (stdlib only)."""
import argparse
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

N_CANDIDATES, N_JOBS, N_OUTCOMES = 300, 60, 1200
# Fixed window: using "now" would break reproducibility.
START = datetime(2026, 1, 1)
END = datetime(2026, 7, 1)

SKILLS = {
    "python": ["Python", "python ", "PYTHON", "py"],
    "nodejs": ["Node.js", "NodeJS", "node js"],
    "javascript": ["JavaScript", "javascript", "JS"],
    "react": ["React", "ReactJS", "react.js"],
    "sql": ["SQL", "sql ", "Sql"],
    "postgresql": ["PostgreSQL", "Postgres", "postgres"],
    "docker": ["Docker", "docker"],
    "aws": ["AWS", "Amazon Web Services", "aws "],
    "git": ["Git", "git", "GIT"],
    "fastapi": ["FastAPI", "fastapi", "Fast API"],
    "machine learning": ["Machine Learning", "ML", "machine-learning"],
    "kubernetes": ["Kubernetes", "k8s"],
    "java": ["Java", " java"],
    "excel": ["Excel", "MS Excel"],
}
TITLES = {
    "Backend Developer": ["python", "nodejs", "sql", "postgresql", "docker", "fastapi"],
    "Frontend Developer": ["javascript", "react", "git", "nodejs"],
    "Data Analyst": ["sql", "excel", "python", "postgresql"],
    "ML Engineer": ["python", "machine learning", "docker", "aws", "sql"],
    "DevOps Engineer": ["docker", "kubernetes", "aws", "git", "python"],
    "Software Engineer": ["java", "python", "git", "sql", "javascript"],
}
CITIES = ["Manila", "Pasig", "Quezon City", "Makati", "Taguig", "Cebu City", "Davao City"]


def _timestamp(rng, start, end):
    seconds = int((end - start).total_seconds())
    return start + timedelta(seconds=rng.randrange(seconds))


def _messy(rng, skills):
    return [rng.choice(SKILLS[s]) for s in skills]


def _candidates(rng):
    rows, truth = [], {}
    for i in range(1, N_CANDIDATES + 1):
        cid = f"C{i:04d}"
        profile = rng.random()
        if profile < 0.15:  # sparse fresh grad
            years, count = 0, rng.randint(0, 2)
        else:
            years = rng.choice([0, 1, 1, 2, 2, 3, 4, 5, 6, 8, 10, 15])
            count = rng.randint(3, 8)
        skills = rng.sample(list(SKILLS), count)
        raw = _messy(rng, skills)
        if not raw:
            text = "Fresh graduate."
        elif years == 0:
            text = f"Fresh graduate. Coursework in {', '.join(raw)}."
        else:
            text = f"{years} yrs experience. Worked with {', '.join(raw)}."
        rows.append({"candidate_id": cid, "city": rng.choice(CITIES),
                     "years_exp": years, "raw_skills": raw, "resume_text": text})
        truth[cid] = set(skills)
    return rows, truth


def _jobs(rng):
    rows, truth = [], {}
    for i in range(1, N_JOBS + 1):
        jid = f"J{i:03d}"
        title = rng.choice(list(TITLES))
        pool = TITLES[title]
        required = rng.sample(pool, rng.randint(2, 3))
        others = [s for s in SKILLS if s not in required]
        preferred = rng.sample(others, rng.randint(1, 3))
        # Jobs open in the first 5 months so each has time to get applicants.
        created = _timestamp(rng, START, datetime(2026, 6, 1))
        rows.append({"job_id": jid, "title": title,
                     "required_skills": _messy(rng, required),
                     "preferred_skills": _messy(rng, preferred),
                     "created_at": created.isoformat()})
        truth[jid] = (set(required), set(preferred), created)
    return rows, truth


def _outcomes(rng, cand_truth, job_truth):
    pairs = [(c, j) for c in cand_truth for j in job_truth]
    rows = []
    for cid, jid in rng.sample(pairs, N_OUTCOMES):
        required, preferred, created = job_truth[jid]
        have = cand_truth[cid]
        chance = (0.05 + 0.65 * len(have & required) / len(required)
                  + 0.20 * len(have & preferred) / len(preferred))
        rows.append({"candidate_id": cid, "job_id": jid,
                     "applied_at": _timestamp(rng, created, END).isoformat(),
                     "shortlisted": int(rng.random() < chance)})
    rows.sort(key=lambda r: (r["applied_at"], r["candidate_id"], r["job_id"]))
    return rows


def generate_dataset(seed=42):
    """Return {"candidates": [...], "jobs": [...], "outcomes": [...]}."""
    rng = random.Random(seed)  # local RNG, no shared global state
    candidates, cand_truth = _candidates(rng)
    jobs, job_truth = _jobs(rng)
    return {"candidates": candidates, "jobs": jobs,
            "outcomes": _outcomes(rng, cand_truth, job_truth)}


def write_dataset(dataset, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in dataset.items():
        body = "".join(json.dumps(row) + "\n" for row in rows)
        # write_bytes keeps LF line endings on Windows too.
        (out / f"{name}.jsonl").write_bytes(body.encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", default="data/synthetic")
    args = parser.parse_args()
    dataset = generate_dataset(args.seed)
    write_dataset(dataset, args.out)
    for name, rows in dataset.items():
        print(f"{name}: {len(rows)}")
    print(f"shortlisted: {sum(r['shortlisted'] for r in dataset['outcomes'])}")


if __name__ == "__main__":
    main()
