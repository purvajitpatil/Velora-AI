"use client";

import React from "react";
import { useParams, useRouter } from "next/navigation";
import { DashboardShell } from "@/components/layout/DashboardShell";
import { UploadDropzone } from "@/components/documents/UploadDropzone";
import { useUploadDocument } from "@/hooks/useDocuments";
import toast from "react-hot-toast";

export default function UploadDocumentPage() {
  const params = useParams();
  const router = useRouter();
  const workspaceId = params.id as string;
  const uploadMutation = useUploadDocument();

  const handleUpload = async (file: File) => {
    try {
      const doc = await uploadMutation.mutateAsync({ workspaceId, file });
      toast.success("Document uploaded successfully");
      router.push(
        `/dashboard/workspace/${workspaceId}/documents/${doc.id}`
      );
    } catch (err) {
      toast.error("Upload failed. Please try again.");
    }
  };

  return (
    <DashboardShell workspaceId={workspaceId}>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Upload Document</h1>
        <p className="text-sm text-muted-foreground">
          Upload a document for AI processing and analysis
        </p>
      </div>

      <div className="mx-auto max-w-2xl">
        <UploadDropzone
          onUpload={handleUpload}
          isUploading={uploadMutation.isPending}
        />
      </div>
    </DashboardShell>
  );
}
