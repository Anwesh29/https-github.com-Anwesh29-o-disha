import axios, { AxiosError, AxiosRequestConfig } from 'axios';

// Create axios instance with default configuration
export const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

// Request interceptor to attach JWT token
api.interceptors.request.use(
  (config) => {
    // Get token from localStorage (client-side only)
    if (typeof window !== 'undefined') {
      const token = localStorage.getItem('token');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error: AxiosError) => {
    // Log errors in development
    if (process.env.NODE_ENV === 'development') {
      console.error('API Error:', error);
    }

    if (typeof window !== 'undefined') {
      // Handle 401 Unauthorized errors
      if (error.response?.status === 401) {
        // Clear tokens
        localStorage.removeItem('token');
        localStorage.removeItem('refresh_token');
        
        // Allow all student, employer, and university pages to handle 401 gracefully
        const isProtectedSection = 
          window.location.pathname.startsWith('/student/') ||
          window.location.pathname.startsWith('/employer/') ||
          window.location.pathname.startsWith('/university/');
        
        console.log('[API Interceptor] 401 Error Handler:', {
          pathname: window.location.pathname,
          isProtectedSection,
          willRedirect: !isProtectedSection && !window.location.pathname.startsWith('/login')
        });
        
        // Don't redirect if in a protected section (let component handle it) or already on login page
        if (!isProtectedSection && !window.location.pathname.startsWith('/login')) {
          const currentPath = window.location.pathname;
          const redirectUrl = encodeURIComponent(currentPath);
          console.log('[API Interceptor] Redirecting to login from:', currentPath);
          window.location.href = `/login?reason=session_expired&redirect=${redirectUrl}`;
        } else {
          console.log('[API Interceptor] Skipping redirect - page will handle 401 gracefully');
        }
      }

      // Handle 403 Forbidden errors
      if (error.response?.status === 403) {
        // Log the detailed error for debugging
        const errorDetail = error.response?.data?.detail || 'No detail provided';
        console.error('403 Forbidden Error:', {
          detail: errorDetail,
          path: window.location.pathname,
          url: error.config?.url,
          method: error.config?.method
        });
        
        // Allow all student, employer, and university pages to handle 403 gracefully
        const isProtectedSection = 
          window.location.pathname.startsWith('/student/') ||
          window.location.pathname.startsWith('/employer/') ||
          window.location.pathname.startsWith('/university/');
        
        // Don't redirect if in a protected section (let component handle it) or already on login page
        if (!isProtectedSection && !window.location.pathname.startsWith('/login')) {
          // Clear tokens on 403 to force re-authentication with correct user type
          localStorage.removeItem('token');
          localStorage.removeItem('refresh_token');
          
          const currentPath = window.location.pathname;
          const redirectUrl = encodeURIComponent(currentPath);
          window.location.href = `/login?reason=forbidden&redirect=${redirectUrl}`;
        }
      }

      // Handle 500 Internal Server Error
      // TEMPORARILY DISABLED - Don't redirect on 500 errors, just log them
      if (error.response?.status === 500) {
        console.error('Server error: Please try again later.', error);
        // Don't redirect - let the component handle the error
        // if (!window.location.pathname.startsWith('/login')) {
        //   const currentPath = window.location.pathname;
        //   const redirectUrl = encodeURIComponent(currentPath);
        //   window.location.href = `/login?reason=server_error&redirect=${redirectUrl}`;
        // }
      }

      // Handle network errors
      if (!error.response && error.message === 'Network Error') {
        console.error('Connection error: Please check your internet connection.');
      }
    }

    return Promise.reject(error);
  }
);

// Helper function to extract user-friendly error messages
export function handleApiError(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<{ 
      detail?: string | Array<{ type: string; loc: string[]; msg: string; input?: any; ctx?: any }>; 
      message?: string 
    }>;
    
    // Handle specific HTTP status codes
    if (axiosError.response?.status === 401) {
      return 'Session expired. Please login again.';
    }
    
    if (axiosError.response?.status === 403) {
      return 'Access denied. You don\'t have permission to access this resource.';
    }
    
    if (axiosError.response?.status === 404) {
      return 'Resource not found.';
    }
    
    if (axiosError.response?.status === 500) {
      return 'Server error. Please try again later.';
    }
    
    // Handle 422 Validation Errors (Pydantic)
    if (axiosError.response?.status === 422 && axiosError.response?.data?.detail) {
      const detail = axiosError.response.data.detail;
      
      // If detail is an array of validation errors
      if (Array.isArray(detail)) {
        // Extract all error messages and join them
        const errorMessages = detail.map((err) => {
          const field = err.loc?.[err.loc.length - 1] || 'field';
          return `${field}: ${err.msg}`;
        });
        return errorMessages.join('; ');
      }
      
      // If detail is a string
      if (typeof detail === 'string') {
        return detail;
      }
    }
    
    // Handle network errors
    if (!axiosError.response && axiosError.message === 'Network Error') {
      return 'Connection error. Please check your internet connection.';
    }
    
    // Extract error message from response
    if (axiosError.response?.data) {
      const detail = axiosError.response.data.detail;
      const message = axiosError.response.data.message;
      
      // Handle string detail
      if (typeof detail === 'string') {
        return detail;
      }
      
      if (typeof message === 'string') {
        return message;
      }
      
      return 'An error occurred';
    }
    
    if (axiosError.message) {
      return axiosError.message;
    }
  }
  
  return 'An unexpected error occurred';
}

// Export structured error type
export interface ApiErrorResponse {
  message: string;
  type: 'auth' | 'permission' | 'server' | 'network' | 'validation' | 'unknown';
  statusCode?: number;
}

// Helper function to get structured error details
export function getApiErrorDetails(error: unknown): ApiErrorResponse {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<{ detail?: string; message?: string }>;
    const statusCode = axiosError.response?.status;
    
    if (statusCode === 401) {
      return {
        message: 'Session expired. Please login again.',
        type: 'auth',
        statusCode,
      };
    }
    
    if (statusCode === 403) {
      return {
        message: 'Access denied. You don\'t have permission to access this resource.',
        type: 'permission',
        statusCode,
      };
    }
    
    if (statusCode && statusCode >= 500) {
      return {
        message: 'Server error. Please try again later.',
        type: 'server',
        statusCode,
      };
    }
    
    if (!axiosError.response && axiosError.message === 'Network Error') {
      return {
        message: 'Connection error. Please check your internet connection.',
        type: 'network',
      };
    }
    
    if (statusCode && statusCode >= 400 && statusCode < 500) {
      const message = axiosError.response?.data?.detail || 
                     axiosError.response?.data?.message || 
                     'Validation error';
      return {
        message,
        type: 'validation',
        statusCode,
      };
    }
  }
  
  return {
    message: 'An unexpected error occurred',
    type: 'unknown',
  };
}

// Type definitions for API responses
export interface ApiResponse<T> {
  data: T;
  message?: string;
  success: boolean;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface ApiError {
  detail: string;
  code?: string;
}

// Default export for convenience
export default api;

