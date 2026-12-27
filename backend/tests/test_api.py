from __future__ import annotations

import shutil
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.config import CURRICULUM_DIR
from backend.app.db import LabDatabase
from backend.app.main import create_app


def _make_client(tmp_path: Path) -> TestClient:
    db = LabDatabase(tmp_path / "test.db")
    db.init_db()
    curriculum_copy = tmp_path / "curriculum"
    shutil.copytree(CURRICULUM_DIR, curriculum_copy)
    app = create_app(database=db, curriculum_dir=curriculum_copy)
    return TestClient(app)


def test_full_lesson_flow_progress_sm2_and_hints(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    health = client.get("/api/health").json()
    assert health["status"] == "ok"
    assert client.get("/api/books").status_code == 404

    cur = client.get("/api/curriculum").json()
    assert cur["total_lessons"] == 65
    assert cur["completed_lessons"] == 0
    assert len(cur["tracks"]) == 5

    # Track 1 Lesson 1 includes Language Bridge items & external resources
    py1 = client.get("/api/lessons/py0-01-syntax-object-model").json()
    assert len(py1["from_other_langs"]) >= 3
    assert len(py1["resources"]) >= 2

    # NumPy broadcasting lesson includes related_drills
    lesson = client.get("/api/lessons/np-03-broadcasting-rules").json()
    assert lesson["title"] == "Broadcasting Mechanics & keepdims Reductions"
    assert len(lesson["related_drills"]) >= 1
    assert lesson["total_hints"] >= 2
    assert lesson["revealed_hints"] == []

    # Predict quiz attempt (wrong then right)
    p1 = client.post("/api/lessons/np-03-broadcasting-rules/predict", json={"selected_index": 2}).json()
    assert p1["correct"] is False
    assert p1["progress"]["predict_attempts"] == 1

    p2 = client.post("/api/lessons/np-03-broadcasting-rules/predict", json={"selected_index": 0}).json()
    assert p2["correct"] is True
    assert p2["progress"]["predict_correct"] is True

    # Progressive local hints + solution reveal
    h1 = client.post("/api/lessons/np-03-broadcasting-rules/hints", json={"action": "reveal_hint"}).json()
    assert h1["hints_revealed"] == 1
    assert len(h1["revealed_hints"]) == 1

    sol = client.post("/api/lessons/np-03-broadcasting-rules/hints", json={"action": "reveal_solution"}).json()
    assert sol["solution_code"] is not None

    # Execute solution tests -> completes lesson & sets first SM-2 review
    exec_res = client.post(
        "/api/lessons/np-03-broadcasting-rules/execute",
        json={"code": sol["solution_code"], "mode": "test"},
    ).json()
    assert exec_res["all_passed"] is True
    assert exec_res["progress"]["status"] == "completed"
    assert exec_res["progress"]["sr_interval_days"] == 1
    assert exec_res["progress"]["next_review_at"] is not None

    # Record SM-2 review ("good") -> schedules next interval (6 days)
    rev = client.post("/api/lessons/np-03-broadcasting-rules/review", json={"quality": "good"}).json()
    assert rev["sr_repetitions"] == 2
    assert rev["sr_interval_days"] == 6

    # Save a new lesson into Track 5 (core-ml) without any book reference
    new_lesson = {
        "id": "ml-15-custom-inertia-check",
        "track": "core-ml",
        "module": "trees-ensembles-unsupervised",
        "order": 15,
        "title": "K-Means Clustering & Inertia Check",
        "mechanism_md": "K-Means partitions points by minimizing within-cluster squared distance to centroids.",
        "predict_quiz": {
            "prompt": "What happens to K-Means inertia as K increases toward N?",
            "options": ["Strictly increases", "Monotonically decreases toward 0", "Stays constant", "Oscillates randomly"],
            "answer_index": 1,
            "explanation": "More centroids can only reduce or preserve each point's distance to its nearest centroid.",
        },
        "starter_code": "import numpy as np\ndef cluster_inertia(X, labels, centers):\n    pass\n",
        "test_code": "import numpy as np\nX = np.array([[0.0, 0.0], [2.0, 0.0]])\nassert np.isclose(cluster_inertia(X, np.array([0, 0]), np.array([[1.0, 0.0]])), 2.0)\n",
        "hints": ["Index centers[labels] and sum squared differences."],
    }
    saved = client.post("/api/curriculum/lessons", json={"lesson": new_lesson}).json()
    assert saved["lesson_id"] == "ml-15-custom-inertia-check"

    cur_after = client.get("/api/curriculum").json()
    assert cur_after["total_lessons"] == 66
    ml_track = [t for t in cur_after["tracks"] if t["id"] == "core-ml"][0]
    assert ml_track["status"] == "active"
    assert ml_track["total_lessons"] == 15


def test_multi_library_drills_api_flow(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    listing = client.get("/api/drills").json()
    assert listing["total"] == 410
    assert listing["solved_count"] == 0
    assert listing["categories"] == {
        "python": 120,
        "numpy": 100,
        "pandas": 90,
        "matplotlib": 40,
        "sklearn": 60,
    }

    # 1. Auto-tested Matplotlib drill (#18 3D surface) -> passes tests, captures PNG, auto-marks solved!
    mpl_detail = client.get("/api/drills/mpl-018").json()
    assert mpl_detail["category"] == "matplotlib"
    assert mpl_detail["has_tests"] is True
    mpl_sol = client.post("/api/drills/mpl-018/solution").json()["solution_code"]
    mpl_exec = client.post(
        "/api/drills/mpl-018/execute",
        json={"code": mpl_sol, "compare_reference": True},
    ).json()
    assert mpl_exec["user"]["mode"] == "test"
    assert mpl_exec["user"]["all_passed"] is True
    assert len(mpl_exec["user"]["figures"]) >= 1
    assert mpl_exec["progress"]["solved"] is True

    # 2. Auto-tested Python drill (#120 topological sort) -> passing tests auto-marks solved!
    py_detail = client.get("/api/drills/py-120").json()
    assert py_detail["category"] == "python"
    assert py_detail["has_tests"] is True
    py_sol = client.post("/api/drills/py-120/solution").json()["solution_code"]
    py_exec = client.post(
        "/api/drills/py-120/execute",
        json={"code": py_sol, "compare_reference": True},
    ).json()
    assert py_exec["user"]["mode"] == "test"
    assert py_exec["user"]["all_passed"] is True
    assert py_exec["progress"]["solved"] is True

    # 3. Auto-tested NumPy ML drill (#52 pairwise distances) -> passes tests & auto-marks solved!
    np_auto = client.get("/api/drills/np100-052").json()
    assert np_auto["category"] == "numpy"
    assert np_auto["has_tests"] is True
    np_sol = client.post("/api/drills/np100-052/solution").json()["solution_code"]
    np_exec = client.post(
        "/api/drills/np100-052/execute",
        json={"code": np_sol, "compare_reference": True},
    ).json()
    assert np_exec["user"]["mode"] == "test"
    assert np_exec["user"]["all_passed"] is True
    assert np_exec["progress"]["solved"] is True

    # 4. NumPy 100 Open Practice Sandbox drill -> side-by-side reference comparison
    detail = client.get("/api/drills/np100-003").json()
    assert detail["number"] == 3
    assert detail["category"] == "numpy"
    assert detail["has_tests"] is False

    run = client.post(
        "/api/drills/np100-003/execute",
        json={"code": "import numpy as np\nprint(np.zeros(10))", "compare_reference": True},
    ).json()
    assert run["user"]["success"] is True
    assert run["reference"]["success"] is True
    assert run["user"]["stdout"].strip() == run["reference"]["stdout"].strip()

    marked = client.post("/api/drills/np100-003/solved", json={"solved": True}).json()
    assert marked["solved"] is True

    # 5. Auto-tested Scikit-learn drill (#12 ColumnTransformer pandas output) -> auto-marks solved!
    sk_detail = client.get("/api/drills/sk-012").json()
    assert sk_detail["category"] == "sklearn"
    assert sk_detail["has_tests"] is True
    sk_sol = client.post("/api/drills/sk-012/solution").json()["solution_code"]
    sk_exec = client.post(
        "/api/drills/sk-012/execute",
        json={"code": sk_sol, "compare_reference": True},
    ).json()
    assert sk_exec["user"]["mode"] == "test"
    assert sk_exec["user"]["all_passed"] is True
    assert sk_exec["progress"]["solved"] is True

    listing_after = client.get("/api/drills").json()
    assert listing_after["solved_count"] == 5


def test_reference_hub_endpoint(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    res = client.get("/api/reference")
    assert res.status_code == 200
    hub = res.json()
    assert len(hub["cheatsheets"]) == 30
    assert len(hub["decision_tables"]) == 5
    assert len(hub["datasets"]) == 8
    by_name = {ds["filename"]: ds for ds in hub["datasets"]}
    assert "california_housing_sample.csv" in by_name
    assert "retail_events.csv" in by_name
    assert by_name["california_housing_sample.csv"]["rows"] == 600
    assert len(by_name["california_housing_sample.csv"]["preview_rows"]) == 5
    assert len(by_name["california_housing_sample.csv"]["columns"]) == 10
