"""Automated retraining pipeline triggered by drift detection."""

from kfp import dsl


@dsl.component(
    base_image="python:3.11-slim",
    packages_to_install=["pandas", "pyarrow", "numpy"],
)
def check_drift(
    reference_data_path: str,
    current_data_path: str,
    psi_threshold: float,
    drift_report_output: dsl.OutputPath("DriftReport"),  # type: ignore[valid-type]
) -> bool:
    """Check for data drift between reference and current data."""
    import json

    import numpy as np
    import pandas as pd

    ref = pd.read_parquet(reference_data_path)
    cur = pd.read_parquet(current_data_path)

    numeric_cols = ref.select_dtypes(include=["number"]).columns
    drift_results: dict = {"columns": {}, "overall_drift": False}

    for col in numeric_cols:
        if col not in cur.columns:
            continue

        # Compute PSI
        breakpoints = np.linspace(
            min(ref[col].min(), cur[col].min()),
            max(ref[col].max(), cur[col].max()),
            11,
        )
        ref_counts = np.histogram(ref[col], bins=breakpoints)[0]
        cur_counts = np.histogram(cur[col], bins=breakpoints)[0]

        ref_pct = (ref_counts + 1) / (len(ref) + 10)
        cur_pct = (cur_counts + 1) / (len(cur) + 10)

        psi = float(np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct)))
        drift_results["columns"][col] = {"psi": psi, "drifted": psi > psi_threshold}

    drifted = [c for c, v in drift_results["columns"].items() if v["drifted"]]
    drift_results["overall_drift"] = len(drifted) > 0
    drift_results["drifted_columns"] = drifted

    with open(drift_report_output, "w") as f:
        json.dump(drift_results, f)

    return drift_results["overall_drift"]


@dsl.component(
    base_image="python:3.11-slim",
    packages_to_install=["httpx"],
)
def notify_drift_detected(
    drift_report_path: dsl.InputPath("DriftReport"),  # type: ignore[valid-type]
    notification_channel: str = "log",
) -> None:
    """Send notification about detected drift."""
    import json

    with open(drift_report_path) as f:
        report = json.load(f)

    message = (
        f"Data drift detected! "
        f"Drifted columns: {report.get('drifted_columns', [])}"
    )
    print(f"[NOTIFICATION:{notification_channel}] {message}")


@dsl.pipeline(
    name="hades-retraining-pipeline",
    description="Automated retraining pipeline triggered by drift detection",
)
def retraining_pipeline(
    reference_data_path: str,
    current_data_path: str,
    target_column: str = "target",
    model_name: str = "hades-model",
    experiment_name: str = "hades-retraining",
    mlflow_tracking_uri: str = "http://mlflow:5000",
    psi_threshold: float = 0.2,
    min_val_score: float = 0.7,
) -> None:
    """Drift detection + conditional retraining pipeline."""
    from pipelines.pipelines.training_pipeline import (
        data_ingestion,
        evaluate_model,
        feature_engineering,
        register_model,
        train_model,
    )

    drift_task = check_drift(
        reference_data_path=reference_data_path,
        current_data_path=current_data_path,
        psi_threshold=psi_threshold,
    )

    notify_task = notify_drift_detected(
        drift_report_path=drift_task.outputs["drift_report_output"],
    )

    with dsl.Condition(drift_task.output == True):  # noqa: E712
        ingest_task = data_ingestion(data_source=current_data_path)

        feature_task = feature_engineering(
            data_path=ingest_task.outputs["output_path"],
            target_column=target_column,
        )

        train_task = train_model(
            data_path=feature_task.outputs["output_path"],
            target_column=target_column,
            model_name=f"{model_name}-retrained",
            experiment_name=experiment_name,
            mlflow_tracking_uri=mlflow_tracking_uri,
        )

        eval_task = evaluate_model(
            metrics_path=train_task.outputs["metrics_output"],
            min_val_score=min_val_score,
        )

        with dsl.Condition(eval_task.output == True):  # noqa: E712
            register_model(
                run_id_path=train_task.outputs["run_id_output"],
                model_name=model_name,
                mlflow_tracking_uri=mlflow_tracking_uri,
            )


if __name__ == "__main__":
    from kfp import compiler

    compiler.Compiler().compile(
        pipeline_func=retraining_pipeline,
        package_path="retraining_pipeline.yaml",
    )
