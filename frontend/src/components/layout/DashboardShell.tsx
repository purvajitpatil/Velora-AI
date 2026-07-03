"use client";

import React from "react";
import { Sidebar } from "./Sidebar";
import { ThemeToggle } from "@/components/ui/ThemeToggle";
import { useAuth } from "@/lib/auth-context";
import { useRouter } from "next/navigation";
import { LogOut } from "lucide-react";

interface DashboardShellProps {
  children: React.ReactNode;
  workspaceId: string;
}

export function DashboardShell({ children, workspaceId }: DashboardShellProps) {
  const { logout } = useAuth();
  const router = useRouter();

  const handleLogout = () => {
    logout();
    router.push("/");
  };

  return (
    <div className="flex min-h-screen">
      <Sidebar workspaceId={workspaceId} />
      <div className="flex flex-1 flex-col">
        <header className="flex h-14 items-center justify-end gap-3 border-b border-border px-6">
          <ThemeToggle />
          <button
            onClick={handleLogout}
            className="rounded-lg p-2 hover:bg-accent transition-colors"
            aria-label="Logout"
          >
            <LogOut className="h-5 w-5" />
          </button>
        </header>
        <main className="flex-1 overflow-auto p-6">{children}</main>
      </div>
    </div>
  );
}
