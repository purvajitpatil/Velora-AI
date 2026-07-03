"use client";

import React, { useState } from "react";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Card } from "@/components/ui/Card";
import { api } from "@/lib/api-client";
import toast from "react-hot-toast";

interface ReportGeneratorProps {
  workspaceId: string;
}

export function ReportGenerator({ workspaceId }: ReportGeneratorProps) {
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [report, setReport] = useState<Record<string, unknown> | null>(null);

  const handleGenerate = async () => {
    setIsLoading(true);
    try {
      const data = await api.post<{ report: Record<string, unknown> }>(
        `/workspaces/${workspaceId}/reports/generate`,
        { start_date: startDate || undefined, end_date: endDate || undefined }
      );
      setReport(data.report);
      toast.success("Report generated");
    } catch (err) {
      toast.error("Failed to generate report");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <h3 className="mb-4 font-semibold">Generate Report</h3>
        <div className="flex flex-wrap gap-4">
          <div className="flex-1 min-w-[200px]">
            <Input
              label="Start Date"
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
            />
          </div>
          <div className="flex-1 min-w-[200px]">
            <Input
              label="End Date"
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
            />
          </div>
        </div>
        <Button className="mt-4" onClick={handleGenerate} isLoading={isLoading}>
          Generate Report
        </Button>
      </Card>

      {report && (
        <Card>
          <h3 className="mb-4 font-semibold">Report Results</h3>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div className="rounded-lg bg-muted p-4">
              <p className="text-sm text-muted-foreground">Total Documents</p>
              <p className="text-2xl font-bold">{report.total_documents as number}</p>
            </div>
            <div className="rounded-lg bg-muted p-4">
              <p className="text-sm text-muted-foreground">Generated</p>
              <p className="text-sm font-medium">
                {new Date(report.generated_at as string).toLocaleString()}
              </p>
            </div>
          </div>

          <div className="mt-6">
            <h4 className="mb-2 text-sm font-medium">By Status</h4>
            <div className="flex flex-wrap gap-2">
              {Object.entries((report.by_status as Record<string, number>) || {}).map(
                ([status, count]) => (
                  <span
                    key={status}
                    className="rounded-full bg-muted px-3 py-1 text-sm"
                  >
                    {status}: {count as number}
                  </span>
                )
              )}
            </div>
          </div>

          <div className="mt-4">
            <h4 className="mb-2 text-sm font-medium">By Type</h4>
            <div className="flex flex-wrap gap-2">
              {Object.entries((report.by_type as Record<string, number>) || {}).map(
                ([type, count]) => (
                  <span
                    key={type}
                    className="rounded-full bg-muted px-3 py-1 text-sm"
                  >
                    {type}: {count as number}
                  </span>
                )
              )}
            </div>
          </div>

          <div className="mt-4">
            <h4 className="mb-2 text-sm font-medium">By Priority</h4>
            <div className="flex flex-wrap gap-2">
              {Object.entries(
                (report.by_priority as Record<string, number>) || {}
              ).map(([priority, count]) => (
                <span
                  key={priority}
                  className="rounded-full bg-muted px-3 py-1 text-sm"
                >
                  {priority}: {count as number}
                </span>
              ))}
            </div>
          </div>
        </Card>
      )}
    </div>
  );
}
