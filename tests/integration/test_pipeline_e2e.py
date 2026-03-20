"""End-to-end pipeline integration tests."""

import pytest

pytestmark = pytest.mark.integration


class TestPipelineE2E:
    @pytest.mark.skip(reason="Requires local Kubeflow cluster")
    def test_training_pipeline_compiles(self):
        """Test that the training pipeline compiles to YAML."""
        from kfp import compiler
        from pipelines.pipelines.training_pipeline import training_pipeline

        compiler.Compiler().compile(
            pipeline_func=training_pipeline,
            package_path="/tmp/test_pipeline.yaml",
        )

    @pytest.mark.skip(reason="Requires local Kubeflow cluster")
    def test_retraining_pipeline_compiles(self):
        """Test that the retraining pipeline compiles to YAML."""
        from kfp import compiler
        from pipelines.pipelines.retraining_pipeline import retraining_pipeline

        compiler.Compiler().compile(
            pipeline_func=retraining_pipeline,
            package_path="/tmp/test_retraining_pipeline.yaml",
        )
