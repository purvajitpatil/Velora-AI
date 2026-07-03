"use client";

import React from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api-client";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Table } from "@/components/ui/Table";
import { Spinner } from "@/components/ui/Spinner";
import { ThemeToggle } from "@/components/ui/ThemeToggle";
import { ErrorState } from "@/components/ui/ErrorState";
import { TableSkeleton } from "@/components/ui/Skeleton";
import type { User } from "@/types";
import { Shield, ArrowLeft, LogOut } from "lucide-react";
import { formatDate } from "@/lib/utils";

export default function AdminPage() {
  const { user, logout } = useAuth();
  const router = useRouter();

  const { data: users, isLoading, error, refetch } = useQuery({
    queryKey: ["admin-users"],
    queryFn: () => api.get<User[]>("/admin/users"),
    enabled: user?.role === "admin",
  });

  if (user?.role !== "admin") {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <Card className="text-center">
          <Shield className="mx-auto mb-4 h-12 w-12 text-red-500" />
          <h1 className="text-xl font-bold">Access Denied</h1>
          <p className="mt-2 text-muted-foreground">
            Admin access required
          </p>
          <Button className="mt-4" onClick={() => router.push("/dashboard")}>
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Dashboard
          </Button>
        </Card>
      </div>
    );
  }

  const columns = [
    { key: "name", header: "Name" },
    { key: "email", header: "Email" },
    {
      key: "role",
      header: "Role",
      render: (u: User) => (
        <span className="capitalize">{u.role}</span>
      ),
    },
    {
      key: "is_active",
      header: "Status",
      render: (u: User) =>
        u.is_active ? (
          <span className="text-green-600">Active</span>
        ) : (
          <span className="text-red-600">Inactive</span>
        ),
    },
  ];

  return (
    <div className="min-h-screen bg-background">
      <header className="flex items-center justify-between border-b border-border px-6 py-4">
        <div className="flex items-center gap-2">
          <Shield className="h-5 w-5 text-indigo-600" />
          <h1 className="text-lg font-semibold">Admin Panel</h1>
        </div>
        <div className="flex items-center gap-3">
          <ThemeToggle />
          <Button variant="ghost" size="sm" onClick={() => router.push("/dashboard")}>
            <ArrowLeft className="mr-1 h-4 w-4" />
            Dashboard
          </Button>
          <Button variant="ghost" size="sm" onClick={() => { logout(); router.push("/"); }}>
            <LogOut className="mr-1 h-4 w-4" />
            Logout
          </Button>
        </div>
      </header>

      <main className="mx-auto max-w-5xl p-6">
        <div className="mb-6">
          <h2 className="text-2xl font-bold">User Management</h2>
          <p className="text-sm text-muted-foreground">
            View and manage all registered users
          </p>
        </div>

        <Card>
          {isLoading ? (
            <TableSkeleton rows={5} cols={4} />
          ) : error ? (
            <ErrorState message="Failed to load users" onRetry={() => refetch()} />
          ) : (
            <Table columns={columns} data={users || []} emptyMessage="No users found" />
          )}
        </Card>
      </main>
    </div>
  );
}
