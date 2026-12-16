"""Convert numpy-100 exercises100.ktx into curriculum/numpy-100/drills.json."""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

OUTPUT_JSON = Path(__file__).resolve().parents[1] / "curriculum" / "numpy-100" / "drills.json"


def classify_topic(num: int, prompt: str, hint: str, solution: str) -> str:
    blob = f"{prompt} {hint} {solution}".lower()
    if num <= 16 or any(k in blob for k in ("zeros", "ones", "eye", "arange", "pad", "checkerboard", "diag", "import the numpy", "version")):
        return "Creation & Basics"
    if any(k in blob for k in ("datetime", "timedelta", "dtype=", "structured array", "frombuffer", "genfromtxt", "stringio")):
        return "Dates & Structured Arrays"
    if any(k in blob for k in ("dot", "einsum", "matmul", "eigen", "svd", "rank", "diagonal", "stride_tricks", "sliding_window", "kronecker", "cartesian")):
        return "Linear Algebra & Strides"
    if any(k in blob for k in ("random", "randint", "uniform", "normal", "randn", "mean", "median", "percentile", "bootstrap", "bincount", "histogram", "unique", "argsort", "argpartition")):
        return "Random, Stats & Sorting"
    if any(k in blob for k in ("mask", "nonzero", "where", "argwhere", "slice", "reverse", "swap", "index", "fancy", "unravel_index", "put", "add.at")):
        return "Indexing & Masks"
    return "Math & Broadcasting"


def sanitize_solution_for_numpy2(num: int, solution: str) -> str:
    """Keep official numpy-100 solutions runnable in standalone Python 3.14 + NumPy 2.x."""
    s = solution.strip()
    if num == 5:
        return "import numpy as np\n\nnp.info(np.add)"
    if num == 27:
        return (
            "import numpy as np\n\n"
            "Z = np.arange(1, 5)\n"
            "print('Z**Z:', Z**Z)           # Legal\n"
            "print('2 << Z >> 2:', 2 << Z >> 2)  # Legal\n"
            "print('Z <- Z:', Z < -Z)       # Legal\n"
            "print('1j*Z:', 1j * Z)         # Legal\n"
            "print('Z/1/1:', Z / 1 / 1)     # Legal\n"
            "try:\n"
            "    _ = Z < Z > Z              # Illegal: ambiguous truth value\n"
            "except ValueError as exc:\n"
            "    print('Z < Z > Z raises ValueError:', exc)"
        )
    if num == 43:
        return (
            "import numpy as np\n\n"
            "Z = np.zeros(10)\n"
            "Z.flags.writeable = False\n"
            "try:\n"
            "    Z[0] = 1\n"
            "except ValueError as exc:\n"
            "    print('Read-only guard worked:', exc)"
        )
    if num == 53:
        return (
            "import numpy as np\n\n"
            "Z = (np.random.rand(10) * 100).astype(np.float32)\n"
            "Y = Z.view(np.int32)\n"
            "Y[:] = Z\n"
            "print(Y)"
        )
    if num == 79:
        return (
            "import numpy as np\n\n"
            "def distance_points_to_lines(p: np.ndarray, p_1: np.ndarray, p_2: np.ndarray) -> np.ndarray:\n"
            "    x_0, y_0 = p.T\n"
            "    x_1, y_1 = p_1.T\n"
            "    x_2, y_2 = p_2.T\n"
            "    dx = x_2 - x_1\n"
            "    dy = y_2 - y_1\n"
            "    cross_term = x_2 * y_1 - y_2 * x_1\n"
            "    numerator = np.abs(\n"
            "        dy[np.newaxis, :] * x_0[:, np.newaxis]\n"
            "        - dx[np.newaxis, :] * y_0[:, np.newaxis]\n"
            "        + cross_term[np.newaxis, :]\n"
            "    )\n"
            "    denominator = np.sqrt(dx**2 + dy**2)\n"
            "    return numerator / denominator[np.newaxis, :]\n\n"
            "P0 = np.random.uniform(-10, 10, (5, 2))\n"
            "P1 = np.random.uniform(-10, 10, (5, 2))\n"
            "P = np.random.uniform(-10, 10, (5, 2))\n"
            "print(distance_points_to_lines(P, P0, P1))"
        )

    # Replace IPython magic lines if any
    s = re.sub(r"(?m)^%.*$", lambda m: f"# {m.group(0)}", s)
    # NumPy 2.x compatibility cleanups
    s = s.replace("np.float,", "float,").replace("dtype=np.float)", "dtype=float)")
    s = s.replace("np.int,", "int,").replace("dtype=np.int)", "dtype=int)")
    s = s.replace("np.bool)", "bool)")
    s = s.replace("np.row_stack", "np.vstack")
    s = s.replace("np.in1d(", "np.isin(")
    s = s.replace("np.asfarray(", "np.asarray(")
    s = s.replace("np.math.", "math.")
    s = s.replace("np.core.records.fromarrays", "np.rec.fromarrays")

    prefix_imports: list[str] = []
    if "import numpy" not in s and "np." in s:
        prefix_imports.append("import numpy as np")
    if "math." in s and "import math" not in s:
        prefix_imports.append("import math")
    if "stride_tricks." in s and "import stride_tricks" not in s:
        prefix_imports.append("from numpy.lib import stride_tricks")
    if "sliding_window_view(" in s and "import sliding_window_view" not in s:
        prefix_imports.append("from numpy.lib.stride_tricks import sliding_window_view")
    if prefix_imports:
        s = "\n".join(prefix_imports) + "\n\n" + s
    return s


def build_starter_code(num: int, title: str) -> str:
    clean_first = title.splitlines()[0].strip()
    return (
        "import numpy as np\n\n"
        f"# NumPy 100 — Exercise #{num}\n"
        f"# {clean_first}\n\n"
        "# Write your solution below and click Run (Cmd+Enter)\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert numpy-100 exercises100.ktx into drills.json")
    parser.add_argument(
        "--source",
        type=Path,
        default=Path(os.environ.get("NUMPY_100_KTX", "exercises100.ktx")),
        help="Path to upstream numpy-100 exercises100.ktx",
    )
    args = parser.parse_args()
    ktx = args.source.read_text(encoding="utf-8")
    blocks = re.split(r"(?m)^< ([qha])(\d+)\s*$", ktx)
    raw_items: dict[int, dict[str, str]] = {}
    for i in range(1, len(blocks), 3):
        kind, num, body = blocks[i], int(blocks[i + 1]), blocks[i + 2].strip()
        raw_items.setdefault(num, {})[kind] = body

    drills = []
    for num in range(1, 101):
        entry = raw_items[num]
        raw_q = entry["q"]
        star_count = raw_q.count("★")
        difficulty = star_count if star_count in (1, 2, 3) else (1 if num <= 33 else 2 if num <= 66 else 3)
        # Clean star suffix from short title while keeping full markdown prompt
        first_line = raw_q.splitlines()[0]
        short_title = re.sub(r"\s*\([★☆]+\)\s*$", "", first_line).strip()
        hint = re.sub(r"^hint:\s*", "", entry["h"].strip(), flags=re.I)
        if hint.lower() == "no hints provided":
            hint = "Break the array transformation into shape, dtype, and broadcasting steps."
        solution = sanitize_solution_for_numpy2(num, entry["a"])
        topic = classify_topic(num, raw_q, hint, solution)

        drills.append(
            {
                "id": f"np100-{num:03d}",
                "number": num,
                "title": short_title,
                "prompt_md": raw_q,
                "difficulty": difficulty,
                "topic": topic,
                "hint": hint,
                "starter_code": build_starter_code(num, short_title),
                "solution_code": solution,
            }
        )

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(json.dumps({"drills": drills}, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(drills)} drills to {OUTPUT_JSON}")


if __name__ == "__main__":
    main()
