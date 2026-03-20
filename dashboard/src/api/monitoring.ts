/**
 * Monitoring and metrics API routes.
 */

import { queryPrometheus } from "@/lib/api-client";

export interface MetricSnapshot {
  name: string;
  value: number;
  labels: Record<string, string>;
}

export async function getModelLatency(modelName: string): Promise<MetricSnapshot | null> {
  const query = `histogram_quantile(0.99, rate(kserve_inference_duration_seconds_bucket{model_name="${modelName}"}[5m]))`;
  const response = await queryPrometheus(query);

  if (response.error || !response.data?.data.result.length) {
    return null;
  }

  const result = response.data.data.result[0];
  return {
    name: "p99_latency_seconds",
    value: parseFloat(result.value[1]),
    labels: result.metric,
  };
}

export async function getModelErrorRate(modelName: string): Promise<MetricSnapshot | null> {
  const query = `rate(kserve_inference_errors_total{model_name="${modelName}"}[5m]) / rate(kserve_inference_count_total{model_name="${modelName}"}[5m])`;
  const response = await queryPrometheus(query);

  if (response.error || !response.data?.data.result.length) {
    return null;
  }

  const result = response.data.data.result[0];
  return {
    name: "error_rate",
    value: parseFloat(result.value[1]),
    labels: result.metric,
  };
}

export async function getModelThroughput(modelName: string): Promise<MetricSnapshot | null> {
  const query = `rate(kserve_inference_count_total{model_name="${modelName}"}[5m])`;
  const response = await queryPrometheus(query);

  if (response.error || !response.data?.data.result.length) {
    return null;
  }

  const result = response.data.data.result[0];
  return {
    name: "requests_per_second",
    value: parseFloat(result.value[1]),
    labels: result.metric,
  };
}

export interface SystemMetrics {
  cpuUsage: number | null;
  memoryUsage: number | null;
  podCount: number | null;
}

export async function getSystemMetrics(namespace: string = "default"): Promise<SystemMetrics> {
  const [cpuRes, memRes, podRes] = await Promise.all([
    queryPrometheus(
      `sum(rate(container_cpu_usage_seconds_total{namespace="${namespace}"}[5m]))`,
    ),
    queryPrometheus(
      `sum(container_memory_usage_bytes{namespace="${namespace}"}) / (1024*1024*1024)`,
    ),
    queryPrometheus(
      `count(kube_pod_status_phase{namespace="${namespace}", phase="Running"})`,
    ),
  ]);

  return {
    cpuUsage: cpuRes.data?.data.result[0]
      ? parseFloat(cpuRes.data.data.result[0].value[1])
      : null,
    memoryUsage: memRes.data?.data.result[0]
      ? parseFloat(memRes.data.data.result[0].value[1])
      : null,
    podCount: podRes.data?.data.result[0]
      ? parseInt(podRes.data.data.result[0].value[1], 10)
      : null,
  };
}
