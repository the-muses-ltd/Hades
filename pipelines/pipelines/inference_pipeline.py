"""Batch inference pipeline using Kubeflow Pipelines v2 SDK."""

from kfp import dsl


@dsl.component(
    base_image="python:3.11-slim",
    packages_to_install=["pandas", "pyarrow", "mlflow", "scikit-learn", "boto3"],
)
def batch_predict(
    data_source: str,
    model_name: str,
    mlflow_tracking_uri: str,
    output_path: dsl.OutputPath("Predictions"),
) -> None:
    """Run batch inference using a registered model."""
    import mlflow
    import pandas as pd

    mlflow.set_tracking_uri(mlflow_tracking_uri)

    # Load the production model
    model_uri = f"models:/{model_name}/Production"
    model = mlflow.pyfunc.load_model(model_uri)

    # Load data
    if data_source.endswith(".csv"):
        data = pd.read_csv(data_source)
    else:
        data = pd.read_parquet(data_source)

    # Predict
    predictions = model.predict(data)
    result = data.copy()
    result["prediction"] = predictions

    # Save
    result.to_parquet(output_path, index=False)


@dsl.pipeline(
    name="hades-inference-pipeline",
    description="Batch inference pipeline using registered model",
)
def inference_pipeline(
    data_source: str,
    model_name: str = "hades-model",
    mlflow_tracking_uri: str = "http://mlflow:5000",
) -> None:
    """Batch inference pipeline."""
    batch_predict(
        data_source=data_source,
        model_name=model_name,
        mlflow_tracking_uri=mlflow_tracking_uri,
    )


if __name__ == "__main__":
    from kfp import compiler

    compiler.Compiler().compile(
        pipeline_func=inference_pipeline,
        package_path="inference_pipeline.yaml",
    )
