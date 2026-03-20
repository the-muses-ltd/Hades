"use client";

import { useEffect, useState } from "react";

interface ExperimentRun {
  run_id: string;
  status: string;
  start_time: number;
  metrics: Record<string, number>;
  params: Record<string, string>;
}

interface ExperimentViewerProps {
  experimentId: string;
  apiBaseUrl?: string;
}

export default function ExperimentViewer({
  experimentId,
  apiBaseUrl = "",
}: ExperimentViewerProps) {
  const [runs, setRuns] = useState<ExperimentRun[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchRuns() {
      try {
        const res = await fetch(
          `${apiBaseUrl}/api/experiments/${experimentId}/runs`,
        );
        if (res.ok) {
          setRuns(await res.json());
        }
      } finally {
        setLoading(false);
      }
    }
    fetchRuns();
  }, [experimentId, apiBaseUrl]);

  if (loading) return <div className="p-4">Loading experiment runs...</div>;

  return (
    <div className="p-4">
      <h2 className="text-xl font-bold mb-4">
        Experiment Runs ({experimentId})
      </h2>
      {runs.length === 0 ? (
        <p className="text-gray-500">No runs found for this experiment.</p>
      ) : (
        <table className="w-full border-collapse">
          <thead>
            <tr className="border-b">
              <th className="text-left p-2">Run ID</th>
              <th className="text-left p-2">Status</th>
              <th className="text-left p-2">Started</th>
              <th className="text-left p-2">Metrics</th>
            </tr>
          </thead>
          <tbody>
            {runs.map((run) => (
              <tr key={run.run_id} className="border-b hover:bg-gray-50">
                <td className="p-2 font-mono text-sm">
                  {run.run_id.substring(0, 8)}...
                </td>
                <td className="p-2">
                  <span
                    className={`px-2 py-1 rounded text-sm ${
                      run.status === "FINISHED"
                        ? "bg-green-100 text-green-800"
                        : run.status === "RUNNING"
                          ? "bg-blue-100 text-blue-800"
                          : "bg-red-100 text-red-800"
                    }`}
                  >
                    {run.status}
                  </span>
                </td>
                <td className="p-2 text-sm">
                  {new Date(run.start_time).toLocaleString()}
                </td>
                <td className="p-2 text-sm font-mono">
                  {Object.entries(run.metrics)
                    .map(([k, v]) => `${k}=${v.toFixed(4)}`)
                    .join(", ")}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
