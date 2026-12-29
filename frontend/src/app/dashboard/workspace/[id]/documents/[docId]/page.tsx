"use client";

import React from "react";
import { useParams, useRouter } from "next/navigation";
import { DashboardShell } from "@/components/layout/DashboardShell";
import { useDocument, useDeleteDocument } from "@/hooks/useDocuments";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Skeleton } from "@/components/ui/Skeleton";
import { ErrorState } from "@/components/ui/ErrorState";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { ProcessingStatus } from "@/components/documents/ProcessingStatus";
import { formatDate, formatFileSize } from "@/lib/utils";
import {
  FileText,
  Trash2,
  ArrowLeft,
  Tag,
  AlertTriangle,
  Lightbulb,
  Clock,
} from "lucide-react";
import { useState } from "react";

export default function DocumentDetailPage() {
  const params = useParams();
  const router = useRouter();
  const workspaceId = params.id as string;
  const documentId = params.docId as string;
  const [showDelete, setShowDelete] = useState(false);
  const { data: doc, isLoading, error, refetch } = useDocument(workspaceId, documentId);
  const deleteMutation = useDeleteDocument();

  const handleDelete = async () => {
    await deleteMutation.mutateAsync({ workspaceId, documentId });
    router.push(`/dashboard/workspace/${workspaceId}/documents`);
  };

  if (isLoading) {
    return (
      <DashboardShell workspaceId={workspaceId}>
        <div className="space-y-6">
          <Skeleton className="h-8 w-64" />
          <Skeleton className="h-48 w-full" />
          <Skeleton className="h-48 w-full" />
        </div>
      </DashboardShell>
    );
  }

  if (error) {
    return (
      <DashboardShell workspaceId={workspaceId}>
        <ErrorState message="Failed to load document" onRetry={() => refetch()} />
      </DashboardShell>
    );
  }

  if (!doc) return null;

  const result = doc.processing_result;

  return (
    <DashboardShell workspaceId={workspaceId}>
      <div className="mb-6">
        <Button
          variant="ghost"
          size="sm"
          onClick={() => router.back()}
        >
          <ArrowLeft className="mr-2 h-4 w-4" />
          Back
        </Button>
      </div>

      <div className="mb-6 flex items-start justify-between">
        <div className="flex items-start gap-4">
          <div className="rounded-lg bg-muted p-3">
            <FileText className="h-8 w-8 text-indigo-500" />
          </div>
          <div>
            <h1 className="text-2xl font-bold">{doc.filename}</h1>
            <div className="mt-2 flex flex-wrap items-center gap-3 text-sm text-muted-foreground">
              <span>{formatFileSize(doc.size)}</span>
              <span>{doc.content_type}</span>
              <span>{formatDate(doc.created_at)}</span>
            </div>
          </div>
        </div>
        <Button
          variant="danger"
          size="sm"
          onClick={() => setShowDelete(true)}
        >
          <Trash2 className="mr-2 h-4 w-4" />
          Delete
        </Button>
      </div>

      <div className="mb-6">
        <ProcessingStatus status={doc.status} error={result?.error_message} />
      </div>

      {result && doc.status === "completed" && (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-3">
            <Card>
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Tag className="h-4 w-4" />
                Classification
              </div>
              <p className="mt-1 text-lg font-semibold capitalize">
                {result.classification || "N/A"}
              </p>
            </Card>
            <Card>
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <AlertTriangle className="h-4 w-4" />
                Priority
              </div>
              <p className={`mt-1 text-lg font-semibold capitalize ${getPriorityColor(result.priority)}`}>
                {result.priority || "N/A"}
              </p>
            </Card>
            <Card>
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Clock className="h-4 w-4" />
                Processing time
              </div>
              <p className="mt-1 text-lg font-semibold">
                {result.processing_time_ms ? `${(result.processing_time_ms / 1000).toFixed(1)} s` : "N/A"}
              </p>
            </Card>
          </div>

          <Card>
            <h3 className="mb-3 font-semibold">Summary</h3>
            <p className="text-muted-foreground">
              {result.summary || "No summary available"}
            </p>
          </Card>

          <Card>
            <div className="flex items-center gap-2 mb-3">
              <Lightbulb className="h-5 w-5 text-yellow-500" />
              <h3 className="font-semibold">Suggested Action</h3>
            </div>
            <p className="text-muted-foreground">
              {result.suggested_action || "No action suggested"}
            </p>
          </Card>

          {result.extracted_data && Object.keys(result.extracted_data).length > 0 && (
            <Card>
              <h3 className="mb-3 font-semibold">Extracted Data</h3>
              <div className="grid gap-2 sm:grid-cols-2">
                {Object.entries(result.extracted_data).map(([key, value]) => (
                  <div key={key} className="rounded-lg bg-muted p-3">
                    <p className="text-xs text-muted-foreground capitalize">
                      {key.replace(/_/g, " ")}
                    </p>
                    <p className="text-sm font-medium">
                      {typeof value === "object"
                        ? JSON.stringify(value)
                        : String(value || "N/A")}
                    </p>
                  </div>
                ))}
              </div>
            </Card>
          )}
        </div>
      )}

      {doc.status === "pending" && (
        <Card>
          <p className="text-muted-foreground">
            This document is waiting to be processed. Processing will start
            automatically.
          </p>
        </Card>
      )}

      <ConfirmDialog
        isOpen={showDelete}
        onClose={() => setShowDelete(false)}
        onConfirm={handleDelete}
        title="Delete Document"
        message="Are you sure you want to delete this document? This action cannot be undone."
        confirmLabel="Delete"
        isLoading={deleteMutation.isPending}
      />
    </DashboardShell>
  );
}

function getPriorityColor(priority: string | null): string {
  switch (priority) {
    case "critical": return "text-red-600";
    case "high": return "text-orange-600";
    case "medium": return "text-yellow-600";
    case "low": return "text-green-600";
    default: return "";
  }
}
