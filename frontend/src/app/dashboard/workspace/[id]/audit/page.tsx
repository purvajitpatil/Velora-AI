"use client";

import React from "react";
import { useParams } from "next/navigation";
import { DashboardShell } from "@/components/layout/DashboardShell";
import { Card } from "@/components/ui/Card";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api-client";
import type { AuditLogEntry } from "@/types";
import { formatDate } from "@/lib/utils";
import { TableSkeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { FileSearch } from "lucide-react";

export default function AuditPage() {
  const params = useParams();
  const workspaceId = params.id as string;

  const { data, isLoading } = useQuery({
    queryKey: ["audit-logs", workspaceId],
    queryFn: () =>
      api.get<{ logs: AuditLogEntry[]; total: number }>(
        `/workspaces/${workspaceId}/audit-logs`
      ),
  });

  return (
    <DashboardShell workspaceId={workspaceId}>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Audit Log</h1>
        <p className="text-sm text-muted-foreground">
          Track all actions and changes in your workspace
        </p>
      </div>

      <Card>
        {isLoading ? (
          <TableSkeleton rows={8} cols={3} />
        ) : data && data.logs.length > 0 ? (
          <div className="space-y-2">
            {data.logs.map((log) => (
              <div
                key={log.id}
                className="flex items-start gap-3 rounded-lg border border-border p-3"
              >
                <FileSearch className="mt-0.5 h-4 w-4 text-muted-foreground" />
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-medium">{log.action}</span>
                    <span className="text-xs text-muted-foreground">
                      on {log.resource_type}
                    </span>
                  </div>
                  <p className="text-xs text-muted-foreground">
                    {formatDate(log.created_at)}
                  </p>
                  {log.details && Object.keys(log.details).length > 0 && (
                    <pre className="mt-1 text-xs text-muted-foreground overflow-x-auto">
                      {JSON.stringify(log.details, null, 2)}
                    </pre>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <EmptyState
            title="No audit logs"
            description="Actions will be recorded here as you use the workspace."
          />
        )}
      </Card>
    </DashboardShell>
  );
}
