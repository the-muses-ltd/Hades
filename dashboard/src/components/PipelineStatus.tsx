"use client";

import { useEffect, useState } from "react";
import type { PipelineRun } from "@/api/pipelines";

interface PipelineStatusProps {
  apiBaseUrl?: string;
  refreshIntervalMs?: number;
}

const STATUS_COLORS: Record<string, string> = {
  SUCCEEDED: "bg-green-100 text-green-800",
  RUNNING: "bg-blue-100 text-blue-800",
  FAILED: "bg-red-100 text-red-800",
  PENDING: "bg-yellow-100 text-yellow-800",
  SKIPPED: "bg-gray-100 text-gray-800",
};

export default function PipelineStatus({
  apiBaseUrl = "",
  refreshIntervalMs = 30000,
}: PipelineStatusProps) {
  const [runs, setRuns] = useState<PipelineRun[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchRuns() {
      try {
        const res = await fetch(`${apiBaseUrl}/api/pipelines`);
        if (res.ok) {
          setRuns(await res.json());
        }
      } finally {
        setLoading(false);
      }
    }

    fetchRuns();
    const interval = setInterval(fetchRuns, refreshIntervalMs);
    return () => clearInterval(interval);
  }, [apiBaseUrl, refreshIntervalMs]);

  if (loading) return <div className="p-4">Loading pipeline runs...</div>;

  return (
    <div className="p-4">
      <h2 className="text-xl font-bold mb-4">Pipeline Runs</h2>
      {runs.length === 0 ? (
        <p className="text-gray-500">No pipeline runs found.</p>
      ) : (
        <table className="w-full border-collapse">
          <thead>
            <tr className="border-b">
              <th className="text-left p-2">Name</th>
              <th className="text-left p-2">Pipeline</th>
              <th className="text-left p-2">Status</th>
              <th className="text-left p-2">Started</th>
              <th className="text-left p-2">Finished</th>
            </tr>
          </thead>
          <tbody>
            {runs.map((run) => (
              <tr key={run.id} className="border-b hover:bg-gray-50">
                <td className="p-2 font-mono text-sm">{run.name}</td>
                <td className="p-2">{run.pipeline_name}</td>
                <td className="p-2">
                  <span
                    className={`px-2 py-1 rounded text-sm ${STATUS_COLORS[run.status] ?? "bg-gray-100"}`}
                  >
                    {run.status}
                  </span>
                </td>
                <td className="p-2 text-sm">
                  {new Date(run.created_at).toLocaleString()}
                </td>
                <td className="p-2 text-sm">
                  {run.finished_at
                    ? new Date(run.finished_at).toLocaleString()
                    : "-"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
