"""Run the modeling notebook as a regular Python script.

The notebook remains the source of truth. This runner executes its code cells
sequentially so the pipeline is also available from the command line.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def _display(*values, **_kwargs) -> None:
    """Small terminal replacement for Jupyter's display function."""
    for value in values:
        if hasattr(value, "head") and hasattr(value, "to_string"):
            try:
                print(value.head(20).to_string())
            except TypeError:
                print(value.to_string())
        else:
            print(value)


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    notebook_path = project_root / "analysis" / "player_performance_modeling.ipynb"
    notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
    namespace = {"__name__": "__main__", "display": _display}

    # Plots remain available in the notebook; CLI runs close them instead of opening a UI.
    plt.show = lambda *_args, **_kwargs: plt.close("all")

    for cell_number, cell in enumerate(notebook["cells"], start=1):
        if cell.get("cell_type") != "code":
            continue
        source = "".join(cell.get("source", []))
        if not source.strip():
            continue
        print(f"Running code cell {cell_number}...", flush=True)
        # Executing the project's own notebook cells is the purpose of this runner.
        exec(compile(source, f"{notebook_path.name}:cell-{cell_number}", "exec"), namespace)  # noqa: S102

    print("Modeling and error analysis completed.", flush=True)


if __name__ == "__main__":
    main()
