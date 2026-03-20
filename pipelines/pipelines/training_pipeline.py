"""End-to-end training pipeline using Kubeflow Pipelines v2 SDK."""

from kfp import dsl


@dsl.component(
    base_image="python:3.11-slim",
    packages_to_install=["pandas", "pyarrow"],
)
def data_ingestion(
    data_source: str,
    output_path: dsl.OutputPath("Dataset"),  # type: ignore[valid-type]
) -> None:
    """Ingest data from source and output as parquet."""
    import pandas as pd

    df = pd.read_csv(data_source) if data_source.endswith(".csv") else pd.read_parquet(data_source)
    df.to_parquet(output_path, index=False)


@dsl.component(
    base_image="python:3.11-slim",
    packages_to_install=["pandas", "pyarrow", "numpy"],
)
def data_validation(
    data_path: dsl.InputPath("Dataset"),  # type: ignore[valid-type]
    validation_output: dsl.OutputPath("ValidationResult"),  # type: ignore[valid-type]
    min_rows: int = 100,
) -> None:
    """Validate data quality."""
    import json

    import pandas as pd

    df = pd.read_parquet(data_path)

    results = {
        "num_rows": len(df),
        "num_columns": len(df.columns),
        "null_counts": df.isnull().sum().to_dict(),
        "passed": len(df) >= min_rows,
    }

    with open(validation_output, "w") as f:
        json.dump(results, f)


@dsl.component(
    base_image="python:3.11-slim",
    packages_to_install=["pandas", "pyarrow", "scikit-learn", "numpy"],
)
def feature_engineering(
    data_path: dsl.InputPath("Dataset"),  # type: ignore[valid-type]
    output_path: dsl.OutputPath("Dataset"),  # type: ignore[valid-type]
    target_column: str = "target",
) -> None:
    """Apply feature engineering transformations."""
    import pandas as pd
    from sklearn.preprocessing import StandardScaler

    df = pd.read_parquet(data_path)

    # Scale numeric features (excluding target)
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    if target_column in numeric_cols:
        numeric_cols.remove(target_column)

    if numeric_cols:
        scaler = StandardScaler()
        df[numeric_cols] = scaler.fit_transform(df[numeric_cols])

    df.to_parquet(output_path, index=False)


@dsl.component(
    base_image="python:3.11-slim",
    packages_to_install=[
        "pandas",
        "pyarrow",
        "scikit-learn",
        "mlflow",
        "numpy",
        "boto3",
    ],
)
def train_model(
    data_path: dsl.InputPath("Dataset"),  # type: ignore[valid-type]
    target_column: str,
    model_name: str,
    experiment_name: str,
    mlflow_tracking_uri: str,
    metrics_output: dsl.OutputPath("Metrics"),  # type: ignore[valid-type]
    run_id_output: dsl.OutputPath(str),  # type: ignore[valid-type]
) -> None:
    """Train a model and log to MLflow."""
    import json

    import mlflow
    import pandas as pd
    from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
    from sklearn.model_selection import train_test_split

    mlflow.set_tracking_uri(mlflow_tracking_uri)
    mlflow.set_experiment(experiment_name)

    df = pd.read_parquet(data_path)
    X = df.drop(columns=[target_column])
    y = df[target_column]

    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

    # Auto-detect task type
    n_unique = y.nunique()
    if n_unique <= 20:
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        task = "classification"
    else:
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        task = "regression"

    with mlflow.start_run(run_name=model_name) as run:
        model.fit(X_train, y_train)
        train_score = model.score(X_train, y_train)
        val_score = model.score(X_val, y_val)

        metrics = {
            "train_score": train_score,
            "val_score": val_score,
            "task_type": task,
            "n_samples": len(df),
        }

        mlflow.log_params({"task": task, "n_estimators": 100})
        mlflow.log_metrics({"train_score": train_score, "val_score": val_score})
        mlflow.sklearn.log_model(model, "model")

        with open(metrics_output, "w") as f:
            json.dump(metrics, f)

        with open(run_id_output, "w") as f:
            f.write(run.info.run_id)


@dsl.component(
    base_image="python:3.11-slim",
    packages_to_install=["mlflow", "boto3"],
)
def register_model(
    run_id_path: dsl.InputPath(str),  # type: ignore[valid-type]
    model_name: str,
    mlflow_tracking_uri: str,
) -> None:
    """Register a trained model in MLflow Model Registry."""
    import mlflow

    mlflow.set_tracking_uri(mlflow_tracking_uri)

    with open(run_id_path) as f:
        run_id = f.read().strip()

    model_uri = f"runs:/{run_id}/model"
    mlflow.register_model(model_uri=model_uri, name=model_name)


@dsl.component(
    base_image="python:3.11-slim",
    packages_to_install=["pandas", "pyarrow", "numpy"],
)
def evaluate_model(
    metrics_path: dsl.InputPath("Metrics"),  # type: ignore[valid-type]
    min_val_score: float = 0.7,
) -> bool:
    """Evaluate if model meets quality threshold."""
    import json

    with open(metrics_path) as f:
        metrics = json.load(f)

    val_score = metrics.get("val_score", 0)
    return val_score >= min_val_score


@dsl.pipeline(
    name="hades-training-pipeline",
    description="End-to-end training pipeline: ingest → validate → engineer → train → evaluate → register",
)
def training_pipeline(
    data_source: str,
    target_column: str = "target",
    model_name: str = "hades-model",
    experiment_name: str = "hades-training",
    mlflow_tracking_uri: str = "http://mlflow:5000",
    min_val_score: float = 0.7,
    min_rows: int = 100,
) -> None:
    """Full training pipeline."""
    ingest_task = data_ingestion(data_source=data_source)

    validation_task = data_validation(
        data_path=ingest_task.outputs["output_path"],
        min_rows=min_rows,
    )

    feature_task = feature_engineering(
        data_path=ingest_task.outputs["output_path"],
        target_column=target_column,
    )
    feature_task.after(validation_task)

    train_task = train_model(
        data_path=feature_task.outputs["output_path"],
        target_column=target_column,
        model_name=model_name,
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
        pipeline_func=training_pipeline,
        package_path="training_pipeline.yaml",
    )
