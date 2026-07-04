export interface User {
  id: string;
  email: string;
  name: string;
  role: "admin" | "user";
  is_active: boolean;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Workspace {
  id: string;
  name: string;
  description: string | null;
  owner_id: string;
  created_at: string;
  updated_at: string;
  member_count: number;
}

export interface WorkspaceMember {
  id: string;
  user_id: string;
  name: string;
  email: string;
  role: "admin" | "member";
  created_at: string;
}

export interface Document {
  id: string;
  workspace_id: string;
  filename: string;
  content_type: string | null;
  size: number | null;
  status: "pending" | "processing" | "completed" | "failed";
  uploaded_by: string;
  created_at: string;
  updated_at: string;
}

export interface ProcessingResult {
  id: string;
  document_id: string;
  extracted_data: Record<string, unknown> | null;
  classification: string | null;
  priority: string | null;
  summary: string | null;
  suggested_action: string | null;
  confidence: number | null;
  processing_time_ms: number | null;
  status: string;
  error_message: string | null;
  metadata: Record<string, unknown> | null;
  created_at: string;
}

export interface DocumentDetail extends Document {
  processing_result: ProcessingResult | null;
}

export interface DashboardStats {
  total_documents: number;
  by_status: Record<string, number>;
  recent_documents: {
    id: string;
    filename: string;
    status: string;
    created_at: string;
  }[];
}

export interface SearchResult {
  id: string;
  filename: string;
  status: string;
  classification: string | null;
  summary: string | null;
  created_at: string;
}

export interface AuditLogEntry {
  id: string;
  action: string;
  resource_type: string;
  resource_id: string | null;
  user_id: string | null;
  details: Record<string, unknown> | null;
  created_at: string;
}

export interface ApiError {
  error: {
    code: string;
    message: string;
  };
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  limit: number;
  offset: number;
}
