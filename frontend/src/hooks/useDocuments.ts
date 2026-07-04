"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api-client";
import type { Document, DocumentDetail, DashboardStats, PaginatedResponse } from "@/types";
import toast from "react-hot-toast";

export function useDocuments(
  workspaceId: string,
  params?: { status?: string; search?: string; limit?: number; offset?: number }
) {
  return useQuery({
    queryKey: ["documents", workspaceId, params],
    queryFn: async () => {
      const res = await api.get<PaginatedResponse<Document>>(`/workspaces/${workspaceId}/documents`, params as Record<string, string | number | undefined>);
      return res;
    },
    enabled: !!workspaceId,
  });
}

export function useDocument(workspaceId: string, documentId: string) {
  return useQuery({
    queryKey: ["document", workspaceId, documentId],
    queryFn: () =>
      api.get<DocumentDetail>(
        `/workspaces/${workspaceId}/documents/${documentId}`
      ),
    enabled: !!workspaceId && !!documentId,
  });
}

export function useUploadDocument() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({
      workspaceId,
      file,
    }: {
      workspaceId: string;
      file: File;
    }) => api.uploadDocument<Document>(workspaceId, file),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({
        queryKey: ["documents", variables.workspaceId],
      });
      queryClient.invalidateQueries({
        queryKey: ["dashboard", variables.workspaceId],
      });
      toast.success("Document uploaded");
    },
    onError: (err: Error) => toast.error(err.message),
  });
}

export function useProcessDocument(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (documentId: string) =>
      api.post(`/workspaces/${workspaceId}/documents/${documentId}/process`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["documents", workspaceId] });
      toast.success("Processing started");
    },
    onError: (err: Error) => toast.error(err.message),
  });
}

export function useDeleteDocument() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({
      workspaceId,
      documentId,
    }: {
      workspaceId: string;
      documentId: string;
    }) => api.delete(`/workspaces/${workspaceId}/documents/${documentId}`),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({
        queryKey: ["documents", variables.workspaceId],
      });
      toast.success("Document deleted");
    },
    onError: (err: Error) => toast.error(err.message),
  });
}

export function useDashboard(workspaceId: string) {
  return useQuery({
    queryKey: ["dashboard", workspaceId],
    queryFn: () =>
      api.get<DashboardStats>(`/workspaces/${workspaceId}/dashboard`),
    enabled: !!workspaceId,
  });
}
