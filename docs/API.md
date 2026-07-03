# Velora AI API Reference

## Base URL

- Development: `http://localhost:8000/api/v1`
- Production: `https://your-backend.vercel.app/api/v1`

## Authentication

### POST /auth/signup
Register a new user.

```json
{
  "email": "user@example.com",
  "password": "password123",
  "name": "John Doe"
}
```

### POST /auth/login
Authenticate and receive JWT token.

```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

Response:
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": { "id": "...", "email": "...", "name": "...", "role": "user" }
}
```

### GET /auth/me
Get current user profile. Requires Bearer token.

## Workspaces

### GET /workspaces
List all workspaces for the authenticated user.

### POST /workspaces
Create a new workspace.

```json
{
  "name": "My Company",
  "description": "Optional description"
}
```

### GET /workspaces/{id}
Get workspace details.

### PUT /workspaces/{id}
Update workspace name/description.

### DELETE /workspaces/{id}
Delete workspace. Admin only.

## Workspace Members

### GET /workspaces/{id}/members
List workspace members.

### POST /workspaces/{id}/members
Add member. Admin only.

```json
{
  "user_id": "user-uuid",
  "role": "member"
}
```

### DELETE /workspaces/{id}/members/{member_id}
Remove member. Admin only.

## Documents

### GET /workspaces/{id}/documents
List documents. Supports `?status=&search=&limit=&offset=`.

### POST /workspaces/{id}/documents
Upload document (multipart form data with `file` field).

### GET /workspaces/{workspace_id}/documents/{document_id}
Get document detail with processing results.

### DELETE /workspaces/{workspace_id}/documents/{document_id}
Delete document.

## Dashboard

### GET /workspaces/{id}/dashboard
Get workspace statistics (total docs, by status, recent activity).

## Reports

### POST /workspaces/{id}/reports/generate
Generate analytics report. Optional `?start_date=&end_date=`.

## Search

### GET /workspaces/{id}/search?q=term
Full-text search across documents.

## Audit

### GET /workspaces/{id}/audit-logs
Get audit trail. Supports `?limit=&offset=`.

## Admin

### GET /admin/users
List all users. Admin only.

### GET /admin/users/{id}
Get user details. Admin only.

## Health

### GET /api/health
Health check endpoint.

## Error Format

All errors follow this structure:

```json
{
  "error": {
    "code": "not_found",
    "message": "Document with id 'xyz' not found"
  }
}
```

HTTP status codes: 400, 401, 403, 404, 409, 422, 429, 500.
