from matcher.data_gen import generate_dataset, write_dataset


def test_same_seed_same_data():
    assert generate_dataset(seed=42) == generate_dataset(seed=42)


def test_files_are_byte_identical(tmp_path):
    for run in ("a", "b"):
        write_dataset(generate_dataset(seed=42), tmp_path / run)
    for name in ("candidates", "jobs", "outcomes"):
        file = f"{name}.jsonl"
        assert (tmp_path / "a" / file).read_bytes() == (tmp_path / "b" / file).read_bytes()


def test_different_seed_differs():
    assert generate_dataset(seed=42) != generate_dataset(seed=7)


def test_counts_and_links():
    data = generate_dataset()
    assert [len(data[k]) for k in ("candidates", "jobs", "outcomes")] == [300, 60, 1200]
    jobs = {j["job_id"]: j for j in data["jobs"]}
    ids = {c["candidate_id"] for c in data["candidates"]}
    pairs = set()
    for o in data["outcomes"]:
        assert o["candidate_id"] in ids
        assert o["shortlisted"] in (0, 1)
        assert jobs[o["job_id"]]["created_at"] <= o["applied_at"] < "2026-07-01"
        pairs.add((o["candidate_id"], o["job_id"]))
    assert len(pairs) == 1200
