"use client";

import React from "react";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { formatDate, formatFileSize } from "@/lib/utils";
import { FileText } from "lucide-react";
import type { Document } from "@/types";

interface DocumentCardProps {
  document: Document;
  onClick?: () => void;
}

export function DocumentCard({ document, onClick }: DocumentCardProps) {
  const statusColors: Record<string, "warning" | "info" | "success" | "danger"> = {
    pending: "warning",
    processing: "info",
    completed: "success",
    failed: "danger",
  };

  return (
    <Card
      className="cursor-pointer transition-shadow hover:shadow-md"
      onClick={onClick}
    >
      <div className="flex items-start gap-4">
        <div className="rounded-lg bg-muted p-3">
          <FileText className="h-6 w-6 text-indigo-500" />
        </div>
        <div className="flex-1 min-w-0">
          <p className="font-medium truncate">{document.filename}</p>
          <p className="text-sm text-muted-foreground">
            {formatFileSize(document.size)}
          </p>
          <p className="text-xs text-muted-foreground mt-1">
            {formatDate(document.created_at)}
          </p>
        </div>
        <Badge variant={statusColors[document.status] || "default"}>
          {document.status}
        </Badge>
      </div>
    </Card>
  );
}
