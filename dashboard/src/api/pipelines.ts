/**
 * Pipeline status API routes.
 */

import { API_DEFAULTS, type ApiResponse } from "@/lib/api-client";

export interface PipelineRun {
  id: string;
  name: string;
  status: string;
  created_at: string;
  finished_at: string | null;
  pipeline_name: string;
}

export async function getPipelineRuns(): Promise<PipelineRun[]> {
  try {
    const res = await fetch(`${API_DEFAULTS.kfpUrl}/apis/v2beta1/runs`, {
      headers: { "Content-Type": "application/json" },
    });

    if (!res.ok) return [];

    const data = await res.json();
    return (data.runs ?? []).map((run: Record<string, unknown>) => ({
      id: run.run_id,
      name: run.display_name,
      status: run.state,
      created_at: run.created_at,
      finished_at: run.finished_at,
      pipeline_name: run.pipeline_spec?.pipeline_name ?? "unknown",
    }));
  } catch {
    return [];
  }
}

export async function getPipelineRunStatus(runId: string): Promise<PipelineRun | null> {
  try {
    const res = await fetch(
      `${API_DEFAULTS.kfpUrl}/apis/v2beta1/runs/${runId}`,
      { headers: { "Content-Type": "application/json" } },
    );

    if (!res.ok) return null;

    const run = await res.json();
    return {
      id: run.run_id,
      name: run.display_name,
      status: run.state,
      created_at: run.created_at,
      finished_at: run.finished_at,
      pipeline_name: run.pipeline_spec?.pipeline_name ?? "unknown",
    };
  } catch {
    return null;
  }
}
