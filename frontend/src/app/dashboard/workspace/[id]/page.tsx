"use client";

import React from "react";
import { useParams } from "next/navigation";
import { DashboardShell } from "@/components/layout/DashboardShell";
import { useWorkspace } from "@/hooks/useWorkspace";
import { useDashboard } from "@/hooks/useDocuments";
import { StatsCard } from "@/components/dashboard/StatsCard";
import { ActivityFeed } from "@/components/dashboard/ActivityFeed";
import { CardSkeleton } from "@/components/ui/Skeleton";
import { ErrorState } from "@/components/ui/ErrorState";
import { FileText, Clock, CheckCircle, AlertCircle } from "lucide-react";

export default function WorkspaceDashboardPage() {
  const params = useParams();
  const workspaceId = params.id as string;
  const { data: workspace, isLoading: wsLoading, error: wsError } = useWorkspace(workspaceId);
  const { data: dashboard, isLoading: dashLoading, error: dashError, refetch } = useDashboard(workspaceId);

  if (wsLoading || dashLoading) {
    return (
      <DashboardShell workspaceId={workspaceId}>
        <div className="space-y-6">
          <CardSkeleton />
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[1, 2, 3, 4].map((i) => (
              <CardSkeleton key={i} />
            ))}
          </div>
        </div>
      </DashboardShell>
    );
  }

  if (wsError || dashError) {
    return (
      <DashboardShell workspaceId={workspaceId}>
        <ErrorState
          message="Failed to load workspace data"
          onRetry={() => refetch()}
        />
      </DashboardShell>
    );
  }

  const stats = [
    {
      title: "Total Documents",
      value: dashboard?.total_documents || 0,
      icon: <FileText className="h-5 w-5" />,
    },
    {
      title: "Pending",
      value: dashboard?.by_status?.pending || 0,
      icon: <Clock className="h-5 w-5" />,
      className: "text-yellow-600",
    },
    {
      title: "Completed",
      value: dashboard?.by_status?.completed || 0,
      icon: <CheckCircle className="h-5 w-5" />,
    },
    {
      title: "Failed",
      value: dashboard?.by_status?.failed || 0,
      icon: <AlertCircle className="h-5 w-5" />,
    },
  ];

  return (
    <DashboardShell workspaceId={workspaceId}>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">{workspace?.name}</h1>
        {workspace?.description && (
          <p className="text-muted-foreground">{workspace.description}</p>
        )}
      </div>

      <div className="mb-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => (
          <StatsCard
            key={stat.title}
            title={stat.title}
            value={stat.value}
            icon={stat.icon}
          />
        ))}
      </div>

      <ActivityFeed activities={dashboard?.recent_documents || []} />
    </DashboardShell>
  );
}
