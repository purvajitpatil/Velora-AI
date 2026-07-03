"use client";

import React from "react";
import { Card } from "@/components/ui/Card";
import { formatDate } from "@/lib/utils";
import { FileText, CheckCircle, AlertCircle, Clock } from "lucide-react";

interface Activity {
  id: string;
  filename: string;
  status: string;
  created_at: string;
}

interface ActivityFeedProps {
  activities: Activity[];
}

export function ActivityFeed({ activities }: ActivityFeedProps) {
  const getIcon = (status: string) => {
    switch (status) {
      case "completed":
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      case "failed":
        return <AlertCircle className="h-4 w-4 text-red-500" />;
      case "processing":
        return <Clock className="h-4 w-4 text-blue-500" />;
      default:
        return <FileText className="h-4 w-4 text-gray-400" />;
    }
  };

  if (activities.length === 0) {
    return (
      <Card>
        <h3 className="mb-4 font-semibold">Recent Activity</h3>
        <p className="text-sm text-muted-foreground">No recent activity</p>
      </Card>
    );
  }

  return (
    <Card>
      <h3 className="mb-4 font-semibold">Recent Activity</h3>
      <div className="space-y-3">
        {activities.map((activity) => (
          <div
            key={activity.id}
            className="flex items-center gap-3 rounded-lg border border-border p-3"
          >
            {getIcon(activity.status)}
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium truncate">{activity.filename}</p>
              <p className="text-xs text-muted-foreground">
                {formatDate(activity.created_at)}
              </p>
            </div>
            <span className="text-xs capitalize text-muted-foreground">
              {activity.status}
            </span>
          </div>
        ))}
      </div>
    </Card>
  );
}
