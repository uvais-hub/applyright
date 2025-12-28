/** User interface. */
export interface User {
  id: number;
  email: string;
  full_name: string | null;
  is_active: boolean;
  created_at: string;
}

/** Login request interface. */
export interface LoginRequest {
  email: string;
  password: string;
}

/** Register request interface. */
export interface RegisterRequest {
  email: string;
  password: string;
  full_name?: string;
}

/** Auth tokens response. */
export interface AuthTokens {
  access_token: string;
  token_type: string;
}

/** Resume interface. */
export interface Resume {
  id: number;
  user_id: number;
  title: string;
  original_content: string | null;
  optimized_content: string | null;
  job_description: string | null;
  file_name: string | null;
  file_size: number | null;
  token_usage: number | null;
  created_at: string;
  updated_at: string;
}

/** Job description interface. */
export interface Job {
  id: number;
  user_id: number;
  title: string;
  description: string;
  company: string | null;
  created_at: string;
}

/** Usage statistics interface. */
export interface UsageStats {
  generations_used: number;
  generations_limit: number;
  reset_date: string;
}

