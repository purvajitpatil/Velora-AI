"use client";

import React from "react";
import { useParams } from "next/navigation";
import { DashboardShell } from "@/components/layout/DashboardShell";
import { ReportGenerator } from "@/components/reports/ReportGenerator";

export default function ReportsPage() {
  const params = useParams();
  const workspaceId = params.id as string;

  return (
    <DashboardShell workspaceId={workspaceId}>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Reports</h1>
        <p className="text-sm text-muted-foreground">
          Generate and view workspace analytics reports
        </p>
      </div>

      <ReportGenerator workspaceId={workspaceId} />
    </DashboardShell>
  );
}
