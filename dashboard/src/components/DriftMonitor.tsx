"use client";

import { useEffect, useState } from "react";

interface DriftColumn {
  name: string;
  psi: number;
  drifted: boolean;
}

interface DriftReport {
  timestamp: string;
  overall_drift: boolean;
  columns: DriftColumn[];
}

interface DriftMonitorProps {
  apiBaseUrl?: string;
  refreshIntervalMs?: number;
}

export default function DriftMonitor({
  apiBaseUrl = "",
  refreshIntervalMs = 60000,
}: DriftMonitorProps) {
  const [report, setReport] = useState<DriftReport | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchDrift() {
      try {
        const res = await fetch(`${apiBaseUrl}/api/drift`);
        if (res.ok) {
          setReport(await res.json());
        }
      } finally {
        setLoading(false);
      }
    }

    fetchDrift();
    const interval = setInterval(fetchDrift, refreshIntervalMs);
    return () => clearInterval(interval);
  }, [apiBaseUrl, refreshIntervalMs]);

  if (loading) return <div className="p-4">Loading drift report...</div>;
  if (!report)
    return <div className="p-4 text-gray-500">No drift data available.</div>;

  return (
    <div className="p-4">
      <h2 className="text-xl font-bold mb-4">Data Drift Monitor</h2>

      <div
        className={`p-3 rounded mb-4 ${
          report.overall_drift
            ? "bg-red-50 border border-red-200"
            : "bg-green-50 border border-green-200"
        }`}
      >
        <span className="font-semibold">
          {report.overall_drift
            ? "Drift Detected - Retraining may be needed"
            : "No Significant Drift"}
        </span>
        <span className="text-sm text-gray-500 ml-2">
          Last checked: {new Date(report.timestamp).toLocaleString()}
        </span>
      </div>

      <table className="w-full border-collapse">
        <thead>
          <tr className="border-b">
            <th className="text-left p-2">Feature</th>
            <th className="text-left p-2">PSI Score</th>
            <th className="text-left p-2">Status</th>
          </tr>
        </thead>
        <tbody>
          {report.columns.map((col) => (
            <tr key={col.name} className="border-b hover:bg-gray-50">
              <td className="p-2 font-mono text-sm">{col.name}</td>
              <td className="p-2">{col.psi.toFixed(4)}</td>
              <td className="p-2">
                <span
                  className={`px-2 py-1 rounded text-sm ${
                    col.drifted
                      ? "bg-red-100 text-red-800"
                      : col.psi > 0.1
                        ? "bg-yellow-100 text-yellow-800"
                        : "bg-green-100 text-green-800"
                  }`}
                >
                  {col.drifted ? "Drifted" : col.psi > 0.1 ? "Warning" : "OK"}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
