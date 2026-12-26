"""Upgrade 20 additional NumPy 100 sandbox drills into auto-tested function drills.

Leaves np100-003 (and 59 other exploratory exercises) as deterministic Open Practice Sandbox drills,
bringing NumPy 100 from 20 -> 40 auto-tested drills (total drills unchanged at 100).
"""

from __future__ import annotations

import json
from pathlib import Path

NP100_JSON = Path(__file__).resolve().parents[1] / "curriculum" / "numpy-100" / "drills.json"

UPGRADES: dict[int, dict[str, str]] = {
    6: {
        "prompt_md": "Create a null vector of size 10 where the fifth value (index 4) is 1.\n\nImplement `make_fifth_one() -> np.ndarray` returning the 1D float array.",
        "starter_code": "import numpy as np\n\ndef make_fifth_one() -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef make_fifth_one() -> np.ndarray:\n    Z = np.zeros(10)\n    Z[4] = 1.0\n    return Z\n",
        "test_code": "import numpy as np\nz = make_fifth_one()\nassert z.shape == (10,) and z[4] == 1.0 and z.sum() == 1.0\n",
    },
    7: {
        "prompt_md": "Create a vector with integer values ranging from 10 to 49 inclusive.\n\nImplement `range_10_to_49() -> np.ndarray`.",
        "starter_code": "import numpy as np\n\ndef range_10_to_49() -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef range_10_to_49() -> np.ndarray:\n    return np.arange(10, 50)\n",
        "test_code": "import numpy as np\nz = range_10_to_49()\nassert z.shape == (40,) and z[0] == 10 and z[-1] == 49 and np.array_equal(z, np.arange(10, 50))\n",
    },
    8: {
        "prompt_md": "Reverse a 1D vector so the first element becomes last.\n\nImplement `reverse_vector(arr: np.ndarray) -> np.ndarray`.",
        "starter_code": "import numpy as np\n\ndef reverse_vector(arr: np.ndarray) -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef reverse_vector(arr: np.ndarray) -> np.ndarray:\n    return arr[::-1]\n",
        "test_code": "import numpy as np\nassert np.array_equal(reverse_vector(np.array([1, 2, 3, 4])), np.array([4, 3, 2, 1]))\n",
    },
    9: {
        "prompt_md": "Create a 3×3 matrix with values ranging from 0 to 8.\n\nImplement `grid_3x3() -> np.ndarray`.",
        "starter_code": "import numpy as np\n\ndef grid_3x3() -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef grid_3x3() -> np.ndarray:\n    return np.arange(9).reshape(3, 3)\n",
        "test_code": "import numpy as np\ng = grid_3x3()\nassert g.shape == (3, 3) and g[0, 0] == 0 and g[2, 2] == 8 and g[1, 1] == 4\n",
    },
    11: {
        "prompt_md": "Create an `n × n` identity matrix.\n\nImplement `identity_matrix(n: int = 3) -> np.ndarray`.",
        "starter_code": "import numpy as np\n\ndef identity_matrix(n: int = 3) -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef identity_matrix(n: int = 3) -> np.ndarray:\n    return np.eye(n)\n",
        "test_code": "import numpy as np\nI = identity_matrix(4)\nassert I.shape == (4, 4) and np.allclose(np.diag(I), 1.0) and I.sum() == 4.0\n",
    },
    15: {
        "prompt_md": "Create an `n × n` 2D array with `1` on the border and `0` inside.\n\nImplement `bordered_ones(n: int = 5) -> np.ndarray`.",
        "starter_code": "import numpy as np\n\ndef bordered_ones(n: int = 5) -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef bordered_ones(n: int = 5) -> np.ndarray:\n    Z = np.ones((n, n))\n    Z[1:-1, 1:-1] = 0.0\n    return Z\n",
        "test_code": "import numpy as np\nZ = bordered_ones(5)\nassert Z.shape == (5, 5) and Z[1:-1, 1:-1].sum() == 0.0 and Z.sum() == 16.0\n",
    },
    16: {
        "prompt_md": "Add a 1-pixel border filled with `0`s around an existing 2D array.\n\nImplement `pad_zero_border(arr: np.ndarray) -> np.ndarray` using `np.pad`.",
        "starter_code": "import numpy as np\n\ndef pad_zero_border(arr: np.ndarray) -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef pad_zero_border(arr: np.ndarray) -> np.ndarray:\n    return np.pad(arr, pad_width=1, mode=\"constant\", constant_values=0)\n",
        "test_code": "import numpy as np\nout = pad_zero_border(np.ones((2, 3)))\nassert out.shape == (4, 5) and out[1:3, 1:4].sum() == 6.0 and out.sum() == 6.0\n",
    },
    18: {
        "prompt_md": "Create a 5×5 matrix with values `1, 2, 3, 4` placed strictly on the sub-diagonal (`k=-1`) just below the main diagonal.\n\nImplement `subdiag_matrix() -> np.ndarray`.",
        "starter_code": "import numpy as np\n\ndef subdiag_matrix() -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef subdiag_matrix() -> np.ndarray:\n    return np.diag(np.arange(1, 5), k=-1)\n",
        "test_code": "import numpy as np\nM = subdiag_matrix()\nassert M.shape == (5, 5) and np.array_equal(np.diag(M, k=-1), [1, 2, 3, 4]) and M.sum() == 10\n",
    },
    19: {
        "prompt_md": "Create an 8×8 integer matrix filled with a checkerboard pattern (`0` at `[0, 0]`, alternating `0` and `1`).\n\nImplement `checkerboard_slice() -> np.ndarray`.",
        "starter_code": "import numpy as np\n\ndef checkerboard_slice() -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef checkerboard_slice() -> np.ndarray:\n    Z = np.zeros((8, 8), dtype=int)\n    Z[1::2, ::2] = 1\n    Z[::2, 1::2] = 1\n    return Z\n",
        "test_code": "import numpy as np\nC = checkerboard_slice()\nassert C.shape == (8, 8) and C[0, 0] == 0 and C[0, 1] == 1 and C[1, 0] == 1 and C.sum() == 32\n",
    },
    20: {
        "prompt_md": "Given a 3D array of shape `(6, 7, 8)`, find the 3D coordinates `(x, y, z)` of the 100th element (0-indexed flat index `99`).\n\nImplement `unravel_100th() -> tuple[int, int, int]` using `np.unravel_index`.",
        "starter_code": "import numpy as np\n\ndef unravel_100th() -> tuple[int, int, int]:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef unravel_100th() -> tuple[int, int, int]:\n    return tuple(int(v) for v in np.unravel_index(99, (6, 7, 8)))\n",
        "test_code": "assert unravel_100th() == (1, 5, 3)\n",
    },
    21: {
        "prompt_md": "Create an 8×8 checkerboard matrix using `np.tile`.\n\nImplement `checkerboard_tile() -> np.ndarray`.",
        "starter_code": "import numpy as np\n\ndef checkerboard_tile() -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef checkerboard_tile() -> np.ndarray:\n    return np.tile(np.array([[0, 1], [1, 0]]), (4, 4))\n",
        "test_code": "import numpy as np\nC = checkerboard_tile()\nassert C.shape == (8, 8) and C[0, 0] == 0 and C[0, 1] == 1 and C.sum() == 32\n",
    },
    29: {
        "prompt_md": "Round a float array **away from zero** (e.g., `-1.2 -> -2.0`, `1.2 -> 2.0`).\n\nImplement `round_away_from_zero(arr: np.ndarray) -> np.ndarray`.",
        "starter_code": "import numpy as np\n\ndef round_away_from_zero(arr: np.ndarray) -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef round_away_from_zero(arr: np.ndarray) -> np.ndarray:\n    a = np.asarray(arr, dtype=float)\n    return np.copysign(np.ceil(np.abs(a)), a)\n",
        "test_code": "import numpy as np\nout = round_away_from_zero(np.array([-2.1, -0.3, 0.0, 0.4, 3.7]))\nassert np.allclose(out, [-3.0, -1.0, 0.0, 1.0, 4.0])\n",
    },
    30: {
        "prompt_md": "Find the sorted unique common values shared between two 1D arrays.\n\nImplement `common_values(a: np.ndarray, b: np.ndarray) -> np.ndarray` using `np.intersect1d`.",
        "starter_code": "import numpy as np\n\ndef common_values(a: np.ndarray, b: np.ndarray) -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef common_values(a: np.ndarray, b: np.ndarray) -> np.ndarray:\n    return np.intersect1d(a, b)\n",
        "test_code": "import numpy as np\nout = common_values(np.array([3, 1, 2, 2, 5]), np.array([2, 5, 8, 5]))\nassert np.array_equal(out, np.array([2, 5]))\n",
    },
    35: {
        "prompt_md": "Compute `((A + B) * (-A / 2))` **in place** using `out=` ufunc arguments so `A` is modified in place without allocating extra output buffers.\n\nImplement `compute_inplace(A: np.ndarray, B: np.ndarray) -> np.ndarray` returning the mutated `A`.",
        "starter_code": "import numpy as np\n\ndef compute_inplace(A: np.ndarray, B: np.ndarray) -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef compute_inplace(A: np.ndarray, B: np.ndarray) -> np.ndarray:\n    np.add(A, B, out=B)\n    np.divide(A, 2, out=A)\n    np.negative(A, out=A)\n    np.multiply(A, B, out=A)\n    return A\n",
        "test_code": "import numpy as np\nA = np.array([2.0, 4.0, 6.0]); B = np.array([1.0, 2.0, 3.0])\na_id = id(A)\nout = compute_inplace(A, B)\nassert id(out) == a_id and np.allclose(out, [-3.0, -12.0, -27.0])\n",
    },
    39: {
        "prompt_md": "Create a vector of size `n` with evenly spaced values strictly inside `(0, 1)` (excluding both `0` and `1`).\n\nImplement `open_unit_linspace(n: int = 10) -> np.ndarray`.",
        "starter_code": "import numpy as np\n\ndef open_unit_linspace(n: int = 10) -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef open_unit_linspace(n: int = 10) -> np.ndarray:\n    return np.linspace(0.0, 1.0, n + 2, endpoint=True)[1:-1]\n",
        "test_code": "import numpy as np\nz = open_unit_linspace(10)\nassert z.shape == (10,) and z[0] > 0.0 and z[-1] < 1.0 and np.allclose(np.diff(z), z[0])\n",
    },
    42: {
        "prompt_md": "Compare two float arrays for exact equality AND floating-point tolerance equality (`rtol=1e-5, atol=1e-8`).\n\nImplement `arrays_equal_check(a: np.ndarray, b: np.ndarray) -> tuple[bool, bool]` returning `(exact_equal, allclose_equal)`.",
        "starter_code": "import numpy as np\n\ndef arrays_equal_check(a: np.ndarray, b: np.ndarray) -> tuple[bool, bool]:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef arrays_equal_check(a: np.ndarray, b: np.ndarray) -> tuple[bool, bool]:\n    return bool(np.array_equal(a, b)), bool(np.allclose(a, b))\n",
        "test_code": "import numpy as np\na = np.array([1.0, 2.0]); b = np.array([1.0, 2.0 + 1e-10])\nassert arrays_equal_check(a, b) == (False, True)\nassert arrays_equal_check(a, a.copy()) == (True, True)\n",
    },
    43: {
        "prompt_md": "Make a NumPy array read-only (immutable) so assigning to any element raises `ValueError`.\n\nImplement `freeze_array(arr: np.ndarray) -> np.ndarray` returning a read-only copy.",
        "starter_code": "import numpy as np\n\ndef freeze_array(arr: np.ndarray) -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef freeze_array(arr: np.ndarray) -> np.ndarray:\n    out = arr.copy()\n    out.flags.writeable = False\n    return out\n",
        "test_code": "import numpy as np\na = np.zeros(5)\nf = freeze_array(a)\nassert f.flags.writeable is False and a.flags.writeable is True\ntry:\n    f[0] = 1\n    assert False, 'Expected ValueError'\nexcept ValueError:\n    pass\n",
    },
    44: {
        "prompt_md": "Convert an `(N, 2)` matrix of Cartesian `(x, y)` coordinates into polar coordinates `(r, theta)` where `r = sqrt(x² + y²)` and `theta = arctan2(y, x)`.\n\nImplement `cartesian_to_polar(xy: np.ndarray) -> tuple[np.ndarray, np.ndarray]`.",
        "starter_code": "import numpy as np\n\ndef cartesian_to_polar(xy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef cartesian_to_polar(xy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:\n    x, y = xy[:, 0], xy[:, 1]\n    return np.hypot(x, y), np.arctan2(y, x)\n",
        "test_code": "import numpy as np\nr, th = cartesian_to_polar(np.array([[3.0, 4.0], [0.0, 2.0], [-1.0, 0.0]]))\nassert np.allclose(r, [5.0, 2.0, 1.0])\nassert np.allclose(th[1:], [np.pi / 2, np.pi])\n",
    },
    47: {
        "prompt_md": "Given two 1D arrays `X` and `Y`, construct the Cauchy matrix `C[i, j] = 1 / (X[i] - Y[j])` using broadcasting (`np.subtract.outer` or `[:, None]`).\n\nImplement `cauchy_matrix(X: np.ndarray, Y: np.ndarray) -> np.ndarray`.",
        "starter_code": "import numpy as np\n\ndef cauchy_matrix(X: np.ndarray, Y: np.ndarray) -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef cauchy_matrix(X: np.ndarray, Y: np.ndarray) -> np.ndarray:\n    return 1.0 / np.subtract.outer(X, Y)\n",
        "test_code": "import numpy as np\nC = cauchy_matrix(np.array([1.0, 2.0]), np.array([0.0, 0.5, 4.0]))\nassert C.shape == (2, 3) and np.allclose(C, [[1.0, 2.0, -1/3], [0.5, 2/3, -0.5]])\n",
    },
    56: {
        "prompt_md": "Generate a generic 2D Gaussian-like kernel array over `[-1, 1] × [-1, 1]` of size `n × n`: `G = exp(-((sqrt(X² + Y²) - mu)**2) / (2 * sigma**2))`.\n\nImplement `gaussian_2d_grid(n: int = 5, sigma: float = 1.0, mu: float = 0.0) -> np.ndarray`.",
        "starter_code": "import numpy as np\n\ndef gaussian_2d_grid(n: int = 5, sigma: float = 1.0, mu: float = 0.0) -> np.ndarray:\n    # write your code here\n    pass\n",
        "solution_code": "import numpy as np\n\ndef gaussian_2d_grid(n: int = 5, sigma: float = 1.0, mu: float = 0.0) -> np.ndarray:\n    g = np.linspace(-1.0, 1.0, n)\n    X, Y = np.meshgrid(g, g)\n    D = np.hypot(X, Y)\n    return np.exp(-((D - mu) ** 2) / (2.0 * sigma ** 2))\n",
        "test_code": "import numpy as np\nG = gaussian_2d_grid(5, sigma=1.0, mu=0.0)\nassert G.shape == (5, 5) and np.isclose(G[2, 2], 1.0) and np.isclose(G[0, 0], G[-1, -1])\nassert G[2, 2] > G[2, 0] > G[0, 0]\n",
    },
}


def main() -> None:
    data = json.loads(NP100_JSON.read_text(encoding="utf-8"))
    upgraded = 0
    for item in data["drills"]:
        num = item["number"]
        if num in UPGRADES:
            spec = UPGRADES[num]
            item["source"] = "NumPy 100 (Auto-Graded ML)"
            item["prompt_md"] = spec["prompt_md"]
            item["starter_code"] = spec["starter_code"]
            item["solution_code"] = spec["solution_code"]
            item["test_code"] = spec["test_code"]
            upgraded += 1
    assert upgraded == 20
    NP100_JSON.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    auto_cnt = sum(1 for d in data["drills"] if d.get("test_code"))
    print(f"Upgraded {upgraded} NumPy 100 drills -> {auto_cnt} auto-tested, {100 - auto_cnt} sandbox")


if __name__ == "__main__":
    main()
