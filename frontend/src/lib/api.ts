import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios';
import { AuthTokens, ApiResponse, PaginatedResponse } from '@/types';
import { toast } from 'react-hot-toast';

// Create axios instance
const api: AxiosInstance = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Token management
class TokenManager {
  private static readonly ACCESS_TOKEN_KEY = 'access_token';
  private static readonly REFRESH_TOKEN_KEY = 'refresh_token';

  static getAccessToken(): string | null {
    if (typeof window === 'undefined') return null;
    return localStorage.getItem(this.ACCESS_TOKEN_KEY);
  }

  static getRefreshToken(): string | null {
    if (typeof window === 'undefined') return null;
    return localStorage.getItem(this.REFRESH_TOKEN_KEY);
  }

  static setTokens(tokens: AuthTokens): void {
    if (typeof window === 'undefined') return;
    localStorage.setItem(this.ACCESS_TOKEN_KEY, tokens.access);
    localStorage.setItem(this.REFRESH_TOKEN_KEY, tokens.refresh);
  }

  static clearTokens(): void {
    if (typeof window === 'undefined') return;
    localStorage.removeItem(this.ACCESS_TOKEN_KEY);
    localStorage.removeItem(this.REFRESH_TOKEN_KEY);
  }

  static isTokenExpired(token: string): boolean {
    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      const currentTime = Date.now() / 1000;
      return payload.exp < currentTime;
    } catch {
      return true;
    }
  }
}

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = TokenManager.getAccessToken();
    if (token && !TokenManager.isTokenExpired(token)) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      const refreshToken = TokenManager.getRefreshToken();
      if (refreshToken && !TokenManager.isTokenExpired(refreshToken)) {
        try {
          const response = await axios.post(
            `${process.env.NEXT_PUBLIC_API_URL}/auth/token/refresh/`,
            { refresh: refreshToken }
          );

          const newTokens = {
            access: response.data.access,
            refresh: refreshToken,
          };

          TokenManager.setTokens(newTokens);
          originalRequest.headers.Authorization = `Bearer ${newTokens.access}`;

          return api(originalRequest);
        } catch (refreshError) {
          TokenManager.clearTokens();
          if (typeof window !== 'undefined') {
            window.location.href = '/auth/login';
          }
          return Promise.reject(refreshError);
        }
      } else {
        TokenManager.clearTokens();
        if (typeof window !== 'undefined') {
          window.location.href = '/auth/login';
        }
      }
    }

    return Promise.reject(error);
  }
);

// API client class
export class ApiClient {
  // Generic request method
  private static async request<T>(
    method: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE',
    url: string,
    data?: any,
    config?: AxiosRequestConfig
  ): Promise<T> {
    try {
      const response: AxiosResponse<T> = await api.request({
        method,
        url,
        data,
        ...config,
      });
      return response.data;
    } catch (error: any) {
      this.handleError(error);
      throw error;
    }
  }

  // Error handler
  private static handleError(error: any): void {
    if (error.response) {
      const { status, data } = error.response;
      
      switch (status) {
        case 400:
          if (data.errors) {
            // Handle validation errors
            Object.values(data.errors).forEach((messages: any) => {
              if (Array.isArray(messages)) {
                messages.forEach((message: string) => toast.error(message));
              }
            });
          } else if (data.error) {
            toast.error(data.error);
          } else if (data.message) {
            toast.error(data.message);
          }
          break;
        case 401:
          toast.error('Authentication required. Please log in.');
          break;
        case 403:
          toast.error('You do not have permission to perform this action.');
          break;
        case 404:
          toast.error('The requested resource was not found.');
          break;
        case 429:
          toast.error('Too many requests. Please try again later.');
          break;
        case 500:
          toast.error('Internal server error. Please try again later.');
          break;
        default:
          toast.error(data.message || 'An unexpected error occurred.');
      }
    } else if (error.request) {
      toast.error('Network error. Please check your connection.');
    } else {
      toast.error('An unexpected error occurred.');
    }
  }

  // GET request
  static async get<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
    return this.request<T>('GET', url, undefined, config);
  }

  // POST request
  static async post<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    return this.request<T>('POST', url, data, config);
  }

  // PUT request
  static async put<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    return this.request<T>('PUT', url, data, config);
  }

  // PATCH request
  static async patch<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    return this.request<T>('PATCH', url, data, config);
  }

  // DELETE request
  static async delete<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
    return this.request<T>('DELETE', url, undefined, config);
  }

  // Upload file
  static async upload<T>(
    url: string,
    file: File,
    onProgress?: (progress: number) => void
  ): Promise<T> {
    const formData = new FormData();
    formData.append('file', file);

    return this.request<T>('POST', url, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (onProgress && progressEvent.total) {
          const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          onProgress(progress);
        }
      },
    });
  }

  // Download file
  static async download(url: string, filename?: string): Promise<void> {
    try {
      const response = await api.get(url, {
        responseType: 'blob',
      });

      const blob = new Blob([response.data]);
      const downloadUrl = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = downloadUrl;
      link.download = filename || 'download';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(downloadUrl);
    } catch (error) {
      this.handleError(error);
      throw error;
    }
  }
}

// Authentication API
export const authApi = {
  login: (credentials: { email: string; password: string }) =>
    ApiClient.post<ApiResponse>('/auth/login/', credentials),

  register: (userData: any) =>
    ApiClient.post<ApiResponse>('/auth/register/', userData),

  logout: (refreshToken: string) =>
    ApiClient.post<ApiResponse>('/auth/logout/', { refresh_token: refreshToken }),

  refreshToken: (refreshToken: string) =>
    ApiClient.post<{ access: string }>('/auth/token/refresh/', { refresh: refreshToken }),

  getProfile: () =>
    ApiClient.get<ApiResponse>('/auth/profile/'),

  updateProfile: (data: any) =>
    ApiClient.patch<ApiResponse>('/auth/profile/', data),

  changePassword: (data: { old_password: string; new_password: string; new_password_confirm: string }) =>
    ApiClient.post<ApiResponse>('/auth/change-password/', data),

  requestPasswordReset: (email: string) =>
    ApiClient.post<ApiResponse>('/auth/password-reset/', { email }),

  confirmPasswordReset: (data: { token: string; new_password: string; new_password_confirm: string }) =>
    ApiClient.post<ApiResponse>('/auth/password-reset/confirm/', data),

  getUserStats: () =>
    ApiClient.get<ApiResponse>('/auth/users/stats/'),
};

// Tests API
export const testsApi = {
  getCategories: () =>
    ApiClient.get<PaginatedResponse>('/tests/categories/'),

  getTests: (params?: any) =>
    ApiClient.get<PaginatedResponse>('/tests/', { params }),

  getTest: (id: number) =>
    ApiClient.get<ApiResponse>(`/tests/${id}/`),

  getPackages: () =>
    ApiClient.get<PaginatedResponse>('/tests/packages/'),

  getPackage: (id: number) =>
    ApiClient.get<ApiResponse>(`/tests/packages/${id}/`),

  getBookings: (params?: any) =>
    ApiClient.get<PaginatedResponse>('/tests/bookings/', { params }),

  getBooking: (id: number) =>
    ApiClient.get<ApiResponse>(`/tests/bookings/${id}/`),

  createBooking: (data: any) =>
    ApiClient.post<ApiResponse>('/tests/bookings/', data),

  updateBooking: (id: number, data: any) =>
    ApiClient.patch<ApiResponse>(`/tests/bookings/${id}/`, data),

  cancelBooking: (id: number) =>
    ApiClient.delete<ApiResponse>(`/tests/bookings/${id}/`),

  getResults: (params?: any) =>
    ApiClient.get<PaginatedResponse>('/tests/results/', { params }),

  getResult: (id: number) =>
    ApiClient.get<ApiResponse>(`/tests/results/${id}/`),

  getLocations: () =>
    ApiClient.get<PaginatedResponse>('/tests/locations/'),

  getBookingStats: () =>
    ApiClient.get<ApiResponse>('/tests/bookings/stats/'),
};

// Payments API
export const paymentsApi = {
  getPaymentMethods: () =>
    ApiClient.get<PaginatedResponse>('/payments/methods/'),

  getPayments: (params?: any) =>
    ApiClient.get<PaginatedResponse>('/payments/', { params }),

  getPayment: (id: number) =>
    ApiClient.get<ApiResponse>(`/payments/${id}/`),

  initiatePayment: (data: any) =>
    ApiClient.post<ApiResponse>('/payments/initiate/', data),

  getDiscounts: () =>
    ApiClient.get<PaginatedResponse>('/payments/discounts/'),

  validateDiscount: (data: { code: string; booking_id: number }) =>
    ApiClient.post<ApiResponse>('/payments/discounts/validate/', data),

  applyDiscount: (data: { code: string; booking_id: number }) =>
    ApiClient.post<ApiResponse>('/payments/discounts/apply/', data),

  requestRefund: (data: { payment_id: number; refund_amount: string; reason: string }) =>
    ApiClient.post<ApiResponse>('/payments/refund/', data),

  getPaymentStats: () =>
    ApiClient.get<ApiResponse>('/payments/stats/'),
};

// Reports API
export const reportsApi = {
  getReports: (params?: any) =>
    ApiClient.get<PaginatedResponse>('/reports/', { params }),

  getReport: (id: number) =>
    ApiClient.get<ApiResponse>(`/reports/${id}/`),

  generateReport: (data: any) =>
    ApiClient.post<ApiResponse>('/reports/generate/', data),

  downloadReport: (id: number, filename?: string) =>
    ApiClient.download(`/reports/${id}/download/`, filename),

  previewReport: (data: any) =>
    ApiClient.post<ApiResponse>('/reports/preview/', data),

  deliverReport: (data: any) =>
    ApiClient.post<ApiResponse>('/reports/deliver/', data),

  getReportStats: () =>
    ApiClient.get<ApiResponse>('/reports/stats/'),
};

// Notifications API
export const notificationsApi = {
  getNotifications: (params?: any) =>
    ApiClient.get<PaginatedResponse>('/notifications/', { params }),

  getNotification: (id: number) =>
    ApiClient.get<ApiResponse>(`/notifications/${id}/`),

  markAsRead: (notificationIds: number[]) =>
    ApiClient.post<ApiResponse>('/notifications/mark-as-read/', { notification_ids: notificationIds }),

  markAllAsRead: () =>
    ApiClient.post<ApiResponse>('/notifications/mark-all-as-read/'),

  getUnreadCount: () =>
    ApiClient.get<{ unread_count: number }>('/notifications/unread-count/'),

  getPreferences: () =>
    ApiClient.get<ApiResponse>('/notifications/preferences/'),

  updatePreferences: (data: any) =>
    ApiClient.patch<ApiResponse>('/notifications/preferences/', data),

  sendNotification: (data: any) =>
    ApiClient.post<ApiResponse>('/notifications/send/', data),

  getNotificationStats: () =>
    ApiClient.get<ApiResponse>('/notifications/stats/'),
};

// Export token manager for use in other parts of the app
export { TokenManager };

// Export the configured axios instance
export default api;
