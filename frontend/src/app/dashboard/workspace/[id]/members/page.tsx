"use client";

import React, { useState } from "react";
import { useParams } from "next/navigation";
import { DashboardShell } from "@/components/layout/DashboardShell";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Table } from "@/components/ui/Table";
import { Modal } from "@/components/ui/Modal";
import { Input } from "@/components/ui/Input";
import { Select } from "@/components/ui/Select";
import { api } from "@/lib/api-client";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import type { WorkspaceMember } from "@/types";
import toast from "react-hot-toast";
import { formatDate } from "@/lib/utils";
import { UserPlus, Trash2 } from "lucide-react";

export default function MembersPage() {
  const params = useParams();
  const workspaceId = params.id as string;
  const queryClient = useQueryClient();
  const [showAdd, setShowAdd] = useState(false);
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("member");

  const { data: members, isLoading } = useQuery({
    queryKey: ["workspace-members", workspaceId],
    queryFn: () => api.get<WorkspaceMember[]>(`/workspaces/${workspaceId}/members`),
  });

  const addMutation = useMutation({
    mutationFn: () =>
      api.post(`/workspaces/${workspaceId}/members`, {
        user_id: email,
        role,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["workspace-members"] });
      toast.success("Member added");
      setShowAdd(false);
      setEmail("");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const removeMutation = useMutation({
    mutationFn: (memberId: string) =>
      api.delete(`/workspaces/${workspaceId}/members/${memberId}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["workspace-members"] });
      toast.success("Member removed");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const columns = [
    { key: "name", header: "Name" },
    { key: "email", header: "Email" },
    {
      key: "role",
      header: "Role",
      render: (item: WorkspaceMember) => (
        <span className="capitalize">{item.role}</span>
      ),
    },
    {
      key: "created_at",
      header: "Joined",
      render: (item: WorkspaceMember) => formatDate(item.created_at),
    },
    {
      key: "actions",
      header: "",
      render: (item: WorkspaceMember) => (
        <button
          onClick={(e) => {
            e.stopPropagation();
            removeMutation.mutate(item.id);
          }}
          className="text-red-500 hover:text-red-700"
        >
          <Trash2 className="h-4 w-4" />
        </button>
      ),
    },
  ];

  return (
    <DashboardShell workspaceId={workspaceId}>
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Members</h1>
          <p className="text-sm text-muted-foreground">
            Manage workspace members and their roles
          </p>
        </div>
        <Button onClick={() => setShowAdd(true)}>
          <UserPlus className="mr-2 h-4 w-4" />
          Add Member
        </Button>
      </div>

      <Card>
        <Table
          columns={columns}
          data={members || []}
          emptyMessage="No members found"
        />
      </Card>

      <Modal
        isOpen={showAdd}
        onClose={() => setShowAdd(false)}
        title="Add Member"
      >
        <div className="space-y-4">
          <Input
            label="User ID or Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="Enter user ID"
          />
          <Select
            label="Role"
            options={[
              { value: "member", label: "Member" },
              { value: "admin", label: "Admin" },
            ]}
            value={role}
            onChange={(e) => setRole(e.target.value)}
          />
          <div className="flex justify-end gap-3">
            <Button variant="secondary" onClick={() => setShowAdd(false)}>
              Cancel
            </Button>
            <Button onClick={() => addMutation.mutate()} isLoading={addMutation.isPending}>
              Add
            </Button>
          </div>
        </div>
      </Modal>
    </DashboardShell>
  );
}
