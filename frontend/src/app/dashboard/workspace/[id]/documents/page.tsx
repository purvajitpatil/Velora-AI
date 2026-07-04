"use client";

import React, { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { DashboardShell } from "@/components/layout/DashboardShell";
import { useDocuments } from "@/hooks/useDocuments";
import { useDebounce } from "@/hooks/useDebounce";
import { DocumentCard } from "@/components/documents/DocumentCard";
import { Input } from "@/components/ui/Input";
import { Select } from "@/components/ui/Select";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorState } from "@/components/ui/ErrorState";
import { TableSkeleton } from "@/components/ui/Skeleton";
import { Pagination } from "@/components/ui/Pagination";
import { Search, Upload } from "lucide-react";

const STATUS_OPTIONS = [
  { value: "", label: "All Statuses" },
  { value: "pending", label: "Pending" },
  { value: "processing", label: "Processing" },
  { value: "completed", label: "Completed" },
  { value: "failed", label: "Failed" },
];

export default function DocumentsPage() {
  const params = useParams();
  const router = useRouter();
  const workspaceId = params.id as string;
  const [page, setPage] = useState(1);
  const [status, setStatus] = useState("");
  const [search, setSearch] = useState("");
  const debouncedSearch = useDebounce(search);
  const limit = 12;

  const { data: paginated, isLoading, error, refetch } = useDocuments(workspaceId, {
    limit,
    offset: (page - 1) * limit,
    status: status || undefined,
    search: debouncedSearch || undefined,
  });

  const docs = paginated?.items ?? [];
  const total = paginated?.total ?? 0;
  const totalPages = Math.max(1, Math.ceil(total / limit));

  return (
    <DashboardShell workspaceId={workspaceId}>
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Documents</h1>
          <p className="text-sm text-muted-foreground">
            Manage and view all uploaded documents
          </p>
        </div>
      </div>

      <div className="mb-6 flex flex-col gap-4 sm:flex-row">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <input
            className="flex h-10 w-full rounded-lg border border-border bg-background pl-10 pr-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            placeholder="Search documents..."
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1); }}
          />
        </div>
        <Select
          options={STATUS_OPTIONS}
          value={status}
          onChange={(e) => { setStatus(e.target.value); setPage(1); }}
          className="w-full sm:w-48"
        />
      </div>

      {isLoading ? (
        <TableSkeleton rows={4} cols={1} />
      ) : error ? (
        <ErrorState message="Failed to load documents" onRetry={() => refetch()} />
      ) : docs.length > 0 ? (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {docs.map((doc) => (
              <DocumentCard
                key={doc.id}
                document={doc}
                onClick={() =>
                  router.push(
                    `/dashboard/workspace/${workspaceId}/documents/${doc.id}`
                  )
                }
              />
            ))}
          </div>
          <div className="mt-6">
            <Pagination
              currentPage={page}
              totalPages={totalPages}
              onPageChange={setPage}
            />
          </div>
        </>
      ) : (
        <EmptyState
          title="No documents found"
          description={
            debouncedSearch
              ? "No documents match your search"
              : "Upload your first document to get started"
          }
          action={
            !debouncedSearch
              ? {
                  label: "Upload Document",
                  onClick: () =>
                    router.push(
                      `/dashboard/workspace/${workspaceId}/documents/upload`
                    ),
                }
              : undefined
          }
        />
      )}
    </DashboardShell>
  );
}
