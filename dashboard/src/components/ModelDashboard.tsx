"use client";

import { useEffect, useState } from "react";
import type { ModelSummary } from "@/api/models";

interface ModelDashboardProps {
  apiBaseUrl?: string;
}

export default function ModelDashboard({ apiBaseUrl = "" }: ModelDashboardProps) {
  const [models, setModels] = useState<ModelSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchModels() {
      try {
        const res = await fetch(`${apiBaseUrl}/api/models`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        setModels(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to fetch models");
      } finally {
        setLoading(false);
      }
    }
    fetchModels();
  }, [apiBaseUrl]);

  if (loading) return <div className="p-4">Loading models...</div>;
  if (error) return <div className="p-4 text-red-500">Error: {error}</div>;

  return (
    <div className="p-4">
      <h2 className="text-xl font-bold mb-4">Registered Models</h2>
      {models.length === 0 ? (
        <p className="text-gray-500">No models registered yet.</p>
      ) : (
        <table className="w-full border-collapse">
          <thead>
            <tr className="border-b">
              <th className="text-left p-2">Name</th>
              <th className="text-left p-2">Version</th>
              <th className="text-left p-2">Stage</th>
              <th className="text-left p-2">Status</th>
            </tr>
          </thead>
          <tbody>
            {models.map((model) => (
              <tr key={model.name} className="border-b hover:bg-gray-50">
                <td className="p-2 font-mono">{model.name}</td>
                <td className="p-2">{model.latestVersion}</td>
                <td className="p-2">
                  <span
                    className={`px-2 py-1 rounded text-sm ${
                      model.stage === "Production"
                        ? "bg-green-100 text-green-800"
                        : model.stage === "Staging"
                          ? "bg-yellow-100 text-yellow-800"
                          : "bg-gray-100 text-gray-800"
                    }`}
                  >
                    {model.stage}
                  </span>
                </td>
                <td className="p-2">{model.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
