import { api } from "@/lib/api";

export interface LoginCredentials {
  email: string;
  password: string;
  user_type: "student" | "employer" | "university_admin";
}

export interface RegisterStudentData {
  email: string;
  password: string;
  first_name: string;
  last_name: string;
  college_id: string;
  branch: string;
  year: number;
  phone?: string;
}

export interface RegisterEmployerData {
  email: string;
  password: string;
  company_name: string;
  industry?: string;
  company_size?: string;
  website?: string;
  contact_person_name?: string;
}

export interface RegisterUniversityAdminData {
  email: string;
  password: string;
  first_name: string;
  last_name: string;
  college_id: string;
  designation: string;
  role: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user_type: string;
  user_id: string;
}

/**
 * Login with email and password
 */
export async function login(credentials: LoginCredentials): Promise<TokenResponse> {
  const response = await api.post<TokenResponse>("/api/auth/login", credentials);
  const { access_token, refresh_token, user_type, user_id } = response.data;
  
  console.log('[AUTH] Login successful:', { user_type, user_id });
  
  // Store tokens in localStorage
  localStorage.setItem("token", access_token);
  localStorage.setItem("refresh_token", refresh_token);
  
  console.log('[AUTH] Tokens stored in localStorage');
  
  return response.data;
}

/**
 * Register a new student account
 */
export async function registerStudent(data: RegisterStudentData): Promise<TokenResponse> {
  const response = await api.post<TokenResponse>("/api/auth/register/student", data);
  const { access_token, refresh_token } = response.data;
  
  // Store tokens in localStorage
  localStorage.setItem("token", access_token);
  localStorage.setItem("refresh_token", refresh_token);
  
  return response.data;
}

/**
 * Register a new employer account
 */
export async function registerEmployer(data: RegisterEmployerData): Promise<TokenResponse> {
  const response = await api.post<TokenResponse>("/api/auth/register/employer", data);
  const { access_token, refresh_token } = response.data;
  
  // Store tokens in localStorage
  localStorage.setItem("token", access_token);
  localStorage.setItem("refresh_token", refresh_token);
  
  return response.data;
}

/**
 * Register a new university admin account
 */
export async function registerUniversityAdmin(data: RegisterUniversityAdminData): Promise<TokenResponse> {
  const response = await api.post<TokenResponse>("/api/auth/register/university-admin", data);
  const { access_token, refresh_token } = response.data;
  
  // Store tokens in localStorage
  localStorage.setItem("token", access_token);
  localStorage.setItem("refresh_token", refresh_token);
  
  return response.data;
}

/**
 * Logout and clear authentication tokens
 */
export function logout() {
  localStorage.removeItem("token");
  localStorage.removeItem("refresh_token");
  window.location.href = "/login";
}

/**
 * Get the current access token
 */
export function getToken(): string | null {
  return localStorage.getItem("token");
}

/**
 * Check if user is authenticated
 */
export function isAuthenticated(): boolean {
  return !!getToken();
}

