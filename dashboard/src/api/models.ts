/**
 * Model registry API routes.
 * These functions are used by Next.js API routes or server components.
 */

import { listRegisteredModels, listRuns, type RegisteredModel } from "@/lib/api-client";

export interface ModelSummary {
  name: string;
  latestVersion: string;
  stage: string;
  status: string;
}

export async function getModels(): Promise<ModelSummary[]> {
  const response = await listRegisteredModels();
  if (response.error || !response.data) {
    return [];
  }

  return response.data.registered_models.map((model: RegisteredModel) => {
    const latest = model.latest_versions[0];
    return {
      name: model.name,
      latestVersion: latest?.version ?? "N/A",
      stage: latest?.current_stage ?? "None",
      status: latest?.status ?? "Unknown",
    };
  });
}

export async function getModelRuns(experimentId: string) {
  const response = await listRuns(experimentId);
  if (response.error || !response.data) {
    return [];
  }
  return response.data.runs;
}
