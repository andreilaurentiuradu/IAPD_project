"""Error analysis for the final walk-forward predictions."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

REQUIRED_COLUMNS = {
    "league",
    "match_date",
    "player",
    "high_offensive_performance",
    "predicted_high_performance",
    "predicted_probability",
    "decision_threshold",
    "selected_model",
}


def _safe_ratio(numerator: int, denominator: int) -> float:
    return float(numerator / denominator) if denominator else float("nan")


def _metrics(frame: pd.DataFrame) -> dict[str, float | int]:
    actual = frame["high_offensive_performance"].astype(int).to_numpy()
    predicted = frame["predicted_high_performance"].astype(int).to_numpy()
    probability = pd.to_numeric(frame["predicted_probability"], errors="coerce").to_numpy()
    tn, fp, fn, tp = confusion_matrix(actual, predicted, labels=[0, 1]).ravel()
    roc_auc = roc_auc_score(actual, probability) if np.unique(actual).size == 2 else np.nan
    return {
        "rows": len(frame),
        "actual_positive": int(actual.sum()),
        "predicted_positive": int(predicted.sum()),
        "true_positive": int(tp),
        "true_negative": int(tn),
        "false_positive": int(fp),
        "false_negative": int(fn),
        "error_rate": _safe_ratio(int(fp + fn), len(frame)),
        "false_positive_rate": _safe_ratio(int(fp), int(fp + tn)),
        "false_negative_rate": _safe_ratio(int(fn), int(fn + tp)),
        "accuracy": float(accuracy_score(actual, predicted)),
        "precision": float(precision_score(actual, predicted, zero_division=0)),
        "recall": float(recall_score(actual, predicted, zero_division=0)),
        "f1": float(f1_score(actual, predicted, zero_division=0)),
        "roc_auc": float(roc_auc),
        "average_precision": float(average_precision_score(actual, probability)),
    }


def run_error_analysis(
    predictions: pd.DataFrame,
    output_dir: str | Path,
) -> dict[str, pd.DataFrame]:
    """Create overall, competition, time-block, probability-band and case-level reports."""
    missing = REQUIRED_COLUMNS.difference(predictions.columns)
    if missing:
        raise ValueError(f"Missing prediction columns: {', '.join(sorted(missing))}")

    frame = predictions.copy()
    frame["match_date"] = pd.to_datetime(frame["match_date"], errors="coerce", utc=True)
    frame["high_offensive_performance"] = pd.to_numeric(
        frame["high_offensive_performance"], errors="coerce"
    )
    frame["predicted_high_performance"] = pd.to_numeric(
        frame["predicted_high_performance"], errors="coerce"
    )
    frame["predicted_probability"] = pd.to_numeric(
        frame["predicted_probability"], errors="coerce"
    )
    frame = frame.dropna(
        subset=[
            "match_date",
            "high_offensive_performance",
            "predicted_high_performance",
            "predicted_probability",
        ]
    )
    if frame.empty:
        raise ValueError("No complete predictions are available for error analysis.")

    selected_models = frame["selected_model"].dropna().unique()
    if len(selected_models) != 1:
        raise ValueError("The prediction file must contain one selected model.")
    model_name = str(selected_models[0])
    threshold = float(frame["decision_threshold"].dropna().iloc[0])

    overall = pd.DataFrame([{
        "selected_model": model_name,
        "decision_threshold": threshold,
        **_metrics(frame),
    }])

    competition_rows = []
    for competition, group in frame.groupby("league", dropna=False, sort=True):
        competition_rows.append({
            "competition": competition if pd.notna(competition) else "unknown",
            **_metrics(group),
        })
    by_competition = pd.DataFrame(competition_rows).sort_values(
        "error_rate", ascending=False
    ).reset_index(drop=True)

    block_rows = []
    if "walk_forward_block" in frame.columns:
        for _, group in frame.groupby("walk_forward_block", dropna=False, sort=True):
            block_rows.append({
                # Read the block number from the typed column, not the untyped group key.
                "walk_forward_block": int(group["walk_forward_block"].astype(int).iloc[0]),
                "start_date": group["match_date"].min().date().isoformat(),
                "end_date": group["match_date"].max().date().isoformat(),
                **_metrics(group),
            })
    by_block = pd.DataFrame(block_rows)

    # A plain list of floats (not a NumPy array) matches the type pd.cut declares for bins.
    probability_edges = np.linspace(0.0, 1.0, 11).tolist()
    probability_labels = [
        f"{probability_edges[i]:.1f}-{probability_edges[i + 1]:.1f}"
        for i in range(len(probability_edges) - 1)
    ]
    frame["probability_band"] = pd.cut(
        frame["predicted_probability"].clip(0, 1),
        bins=probability_edges,
        labels=probability_labels,
        include_lowest=True,
    )
    probability_rows = []
    for band, group in frame.groupby("probability_band", observed=True, sort=True):
        observed_rate = float(group["high_offensive_performance"].mean())
        mean_probability = float(group["predicted_probability"].mean())
        probability_rows.append({
            "probability_band": str(band),
            "rows": len(group),
            "mean_predicted_probability": mean_probability,
            "observed_positive_rate": observed_rate,
            "calibration_gap": observed_rate - mean_probability,
            "false_positives": int((
                group["predicted_high_performance"].eq(1)
                & group["high_offensive_performance"].eq(0)
            ).sum()),
            "false_negatives": int((
                group["predicted_high_performance"].eq(0)
                & group["high_offensive_performance"].eq(1)
            ).sum()),
        })
    probability_bins = pd.DataFrame(probability_rows)

    errors = frame.loc[
        frame["high_offensive_performance"].ne(frame["predicted_high_performance"])
    ].copy()
    errors["error_type"] = np.where(
        errors["predicted_high_performance"].eq(1),
        "false_positive",
        "false_negative",
    )
    errors["distance_from_threshold"] = (
        errors["predicted_probability"] - errors["decision_threshold"]
    ).abs()
    case_columns = [
        "error_type",
        "league",
        "match_date",
        "game_id",
        "player",
        "team",
        "opponent",
        "walk_forward_block",
        "high_offensive_performance",
        "predicted_high_performance",
        "predicted_probability",
        "decision_threshold",
        "distance_from_threshold",
        "goals",
        "assists",
        "shots_on_target",
        "expected_minutes_pre_match",
    ]
    errors = errors[[column for column in case_columns if column in errors.columns]]
    false_positives = errors[errors["error_type"].eq("false_positive")].sort_values(
        "predicted_probability", ascending=False
    )
    false_negatives = errors[errors["error_type"].eq("false_negative")].sort_values(
        "predicted_probability", ascending=True
    )
    error_cases = pd.concat([false_positives, false_negatives], ignore_index=True)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    reports = {
        "overall": overall,
        "by_competition": by_competition,
        "by_block": by_block,
        "probability_bins": probability_bins,
        "error_cases": error_cases,
    }
    filenames = {
        "overall": "error_analysis_overall.csv",
        "by_competition": "error_analysis_by_competition.csv",
        "by_block": "error_analysis_by_block.csv",
        "probability_bins": "error_analysis_probability_bins.csv",
        "error_cases": "error_cases.csv",
    }
    for key, filename in filenames.items():
        reports[key].to_csv(output_dir / filename, index=False, encoding="utf-8-sig")
    return reports


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    prediction_file = project_root / "data" / "processed" / "test_predictions.csv"
    if not prediction_file.exists():
        raise FileNotFoundError(
            f"{prediction_file} is missing. Run the modeling pipeline first."
        )
    predictions = pd.read_csv(prediction_file, low_memory=False)
    reports = run_error_analysis(predictions, prediction_file.parent)
    print(reports["overall"].to_string(index=False))
    print(f"Error cases: {len(reports['error_cases']):,}")
    print(f"Saved error analysis reports in {prediction_file.parent}")


if __name__ == "__main__":
    main()
