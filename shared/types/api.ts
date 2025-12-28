/**
 * Shared API types between frontend and backend.
 * These types should match between TypeScript (frontend) and Pydantic (backend).
 */

/** User entity */
export interface User {
  id: number;
  email: string;
  full_name: string | null;
  is_active: boolean;
  created_at: string;
}

/** Resume entity */
export interface Resume {
  id: number;
  user_id: number;
  title: string;
  original_content?: string;
  optimized_content?: string;
  job_description?: string;
  created_at: string;
  updated_at: string;
}

/** Job description entity */
export interface Job {
  id: number;
  user_id: number;
  title: string;
  description: string;
  company: string | null;
  created_at: string;
}

/** API response wrapper */
export interface ApiResponse<T> {
  data: T;
  message?: string;
}

/** Error response */
export interface ApiError {
  detail: string;
  status_code?: number;
}

/** Pagination params */
export interface PaginationParams {
  page?: number;
  limit?: number;
}

/** Paginated response */
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pages: number;
}
