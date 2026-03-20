/**
 * Inference proxy API routes.
 */

import { predict, type InferenceRequest, type InferenceResponse } from "@/lib/api-client";

export interface InferenceResult {
  modelName: string;
  predictions: unknown[];
  latencyMs: number;
  error: string | null;
}

export async function runInference(
  modelName: string,
  instances: unknown[],
): Promise<InferenceResult> {
  const start = Date.now();

  const request: InferenceRequest = { instances };
  const response = await predict(modelName, request);

  const latencyMs = Date.now() - start;

  if (response.error) {
    return {
      modelName,
      predictions: [],
      latencyMs,
      error: response.error,
    };
  }

  return {
    modelName,
    predictions: response.data?.predictions ?? [],
    latencyMs,
    error: null,
  };
}
