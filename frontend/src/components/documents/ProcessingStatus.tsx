"use client";

import React from "react";
import { Badge } from "@/components/ui/Badge";
import { Spinner } from "@/components/ui/Spinner";
import { getStatusColor } from "@/lib/utils";
import { CheckCircle2, XCircle, Clock, AlertTriangle } from "lucide-react";

interface ProcessingStatusProps {
  status: string;
  error?: string | null;
}

export function ProcessingStatus({ status, error }: ProcessingStatusProps) {
  const icons = {
    pending: <Clock className="h-4 w-4" />,
    processing: <Spinner size="sm" />,
    completed: <CheckCircle2 className="h-4 w-4 text-green-500" />,
    failed: <XCircle className="h-4 w-4 text-red-500" />,
  };

  const statusColors = {
    pending: "warning",
    processing: "info",
    completed: "success",
    failed: "danger",
  } as const;

  return (
    <div className="flex items-center gap-2">
      <Badge
        variant={statusColors[status as keyof typeof statusColors] || "default"}
      >
        <span className="flex items-center gap-1">
          {icons[status as keyof typeof icons] || null}
          {status}
        </span>
      </Badge>
      {status === "failed" && error && (
        <span className="flex items-center gap-1 text-xs text-red-500">
          <AlertTriangle className="h-3 w-3" />
          {error}
        </span>
      )}
    </div>
  );
}
