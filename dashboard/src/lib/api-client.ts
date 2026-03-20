/**
 * API client utilities for communicating with backend services.
 */

const API_DEFAULTS = {
  mlflowUrl: process.env.MLFLOW_TRACKING_URI ?? "http://localhost:5000",
  prometheusUrl: process.env.PROMETHEUS_URL ?? "http://localhost:9090",
  kfpUrl: process.env.KFP_URL ?? "http://localhost:8888",
  kserveUrl: process.env.KSERVE_URL ?? "http://localhost:8080",
};

export interface ApiResponse<T> {
  data: T | null;
  error: string | null;
  status: number;
}

async function fetchApi<T>(
  url: string,
  options?: RequestInit,
): Promise<ApiResponse<T>> {
  try {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });

    if (!res.ok) {
      return {
        data: null,
        error: `HTTP ${res.status}: ${res.statusText}`,
        status: res.status,
      };
    }

    const data = (await res.json()) as T;
    return { data, error: null, status: res.status };
  } catch (err) {
    return {
      data: null,
      error: err instanceof Error ? err.message : "Unknown error",
      status: 0,
    };
  }
}

// ── MLflow API ──────────────────────────────────────────────

export interface MlflowExperiment {
  experiment_id: string;
  name: string;
  lifecycle_stage: string;
}

export interface MlflowRun {
  info: {
    run_id: string;
    experiment_id: string;
    status: string;
    start_time: number;
    end_time: number;
  };
  data: {
    metrics: Record<string, number>;
    params: Record<string, string>;
    tags: Record<string, string>;
  };
}

export interface RegisteredModel {
  name: string;
  latest_versions: Array<{
    version: string;
    current_stage: string;
    status: string;
  }>;
}

export async function listExperiments(): Promise<
  ApiResponse<{ experiments: MlflowExperiment[] }>
> {
  return fetchApi(`${API_DEFAULTS.mlflowUrl}/api/2.0/mlflow/experiments/search`, {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function listRuns(
  experimentId: string,
): Promise<ApiResponse<{ runs: MlflowRun[] }>> {
  return fetchApi(`${API_DEFAULTS.mlflowUrl}/api/2.0/mlflow/runs/search`, {
    method: "POST",
    body: JSON.stringify({
      experiment_ids: [experimentId],
      order_by: ["start_time DESC"],
      max_results: 50,
    }),
  });
}

export async function listRegisteredModels(): Promise<
  ApiResponse<{ registered_models: RegisteredModel[] }>
> {
  return fetchApi(
    `${API_DEFAULTS.mlflowUrl}/api/2.0/mlflow/registered-models/search`,
    {
      method: "POST",
      body: JSON.stringify({}),
    },
  );
}

// ── Prometheus API ──────────────────────────────────────────

export interface PrometheusQueryResult {
  status: string;
  data: {
    resultType: string;
    result: Array<{
      metric: Record<string, string>;
      value: [number, string];
    }>;
  };
}

export async function queryPrometheus(
  query: string,
): Promise<ApiResponse<PrometheusQueryResult>> {
  const params = new URLSearchParams({ query });
  return fetchApi(
    `${API_DEFAULTS.prometheusUrl}/api/v1/query?${params.toString()}`,
  );
}

// ── KServe API ──────────────────────────────────────────────

export interface InferenceRequest {
  instances: unknown[];
}

export interface InferenceResponse {
  predictions: unknown[];
}

export async function predict(
  modelName: string,
  request: InferenceRequest,
): Promise<ApiResponse<InferenceResponse>> {
  return fetchApi(
    `${API_DEFAULTS.kserveUrl}/v1/models/${modelName}:predict`,
    {
      method: "POST",
      body: JSON.stringify(request),
    },
  );
}

export { API_DEFAULTS };
