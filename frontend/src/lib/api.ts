const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";
const TOKEN_KEY = "plan2bim_access_token";

export interface OrganizationSummary {
  id: string;
  name: string;
  slug: string;
  role: string;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  created_at: string;
  organizations: OrganizationSummary[];
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface DrawingFile {
  id: string;
  project_id: string;
  original_filename: string;
  mime_type: string;
  source_format: string;
  file_size_bytes: number;
  sha256_checksum: string;
  page_count: number | null;
  image_width: number | null;
  image_height: number | null;
  processing_status: string;
  metadata_json: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface Project {
  id: string;
  organization_id: string;
  created_by_id: string;
  name: string;
  description: string | null;
  building_type: string;
  status: string;
  file_count: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectDetail extends Project {
  files: DrawingFile[];
}

export interface PaginatedProjects {
  items: Project[];
  total: number;
  page: number;
  page_size: number;
}

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    window.localStorage.setItem(TOKEN_KEY, token);
  } else {
    window.localStorage.removeItem(TOKEN_KEY);
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers);
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (options.body && !(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const resp = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (resp.status === 204) {
    return undefined as T;
  }

  const data = await resp.json().catch(() => null);
  if (!resp.ok) {
    const detail = data?.detail || `Request failed with status ${resp.status}`;
    throw new ApiError(typeof detail === "string" ? detail : JSON.stringify(detail), resp.status);
  }
  return data as T;
}

export const api = {
  register(payload: { email: string; password: string; full_name: string; organization_name?: string }) {
    return request<AuthResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  login(payload: { email: string; password: string }) {
    return request<AuthResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  me() {
    return request<User>("/auth/me");
  },
  listProjects(page = 1, pageSize = 20) {
    return request<PaginatedProjects>(`/projects?page=${page}&page_size=${pageSize}`);
  },
  createProject(payload: { name: string; description?: string; building_type: string }) {
    return request<Project>("/projects", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  getProject(projectId: string) {
    return request<ProjectDetail>(`/projects/${projectId}`);
  },
  deleteProject(projectId: string) {
    return request<void>(`/projects/${projectId}`, { method: "DELETE" });
  },
  completeFile(fileId: string) {
    return request<{ file: DrawingFile; verified: boolean; message: string }>(
      `/files/${fileId}/complete`,
      { method: "POST" },
    );
  },
  uploadFileWithProgress(
    projectId: string,
    file: File,
    onProgress: (percent: number) => void,
  ): Promise<DrawingFile> {
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      xhr.open("POST", `${API_BASE}/projects/${projectId}/files`);
      const token = getStoredToken();
      if (token) {
        xhr.setRequestHeader("Authorization", `Bearer ${token}`);
      }
      xhr.upload.onprogress = (event) => {
        if (event.lengthComputable) {
          onProgress(Math.round((event.loaded / event.total) * 100));
        }
      };
      xhr.onload = () => {
        let parsed: Record<string, unknown> | null = null;
        try {
          parsed = JSON.parse(xhr.responseText);
        } catch {
          parsed = null;
        }
        if (xhr.status >= 200 && xhr.status < 300 && parsed) {
          resolve(parsed as unknown as DrawingFile);
        } else {
          const msg = (parsed?.detail as string) || `Upload failed (${xhr.status})`;
          reject(new ApiError(msg, xhr.status));
        }
      };
      xhr.onerror = () => reject(new ApiError("Network error during upload.", 0));
      const formData = new FormData();
      formData.append("upload", file);
      xhr.send(formData);
    });
  },
  async downloadFileBlob(fileId: string): Promise<Blob> {
    const token = getStoredToken();
    const resp = await fetch(`${API_BASE}/files/${fileId}/download`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!resp.ok) {
      throw new ApiError("Could not download file.", resp.status);
    }
    return resp.blob();
  },
};
