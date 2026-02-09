// frontend/src/services/api.ts

import axios, { AxiosInstance, AxiosRequestConfig } from 'axios';

// Base API configuration - Point to frontend API routes which will proxy to backend
const API_BASE_URL = '';

class ApiService {
  private api: AxiosInstance;

  constructor() {
    this.api = axios.create({
      baseURL: API_BASE_URL,
      timeout: 10000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add request interceptor to include token
    this.api.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('token');
        if (token) {
          // Ensure the token is in the format "Bearer <actual-token>"
          if (token.startsWith('Bearer ')) {
            config.headers.Authorization = token;
          } else {
            config.headers.Authorization = `Bearer ${token}`;
          }
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Add response interceptor to handle errors globally
    this.api.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          // Token might be expired, redirect to login
          localStorage.removeItem('token');
          localStorage.removeItem('user');
          window.location.href = '/login'; // Redirect to login
        }
        return Promise.reject(error);
      }
    );
  }

  // Authentication endpoints
  async register(email: string, password: string, confirmPassword: string) {
    return this.api.post('/api/auth/register', {
      email,
      password,
      confirm_password: confirmPassword,
    });
  }

  async login(email: string, password: string) {
    return this.api.post('/api/auth/login', {
      email,
      password,
    });
  }

  async logout() {
    return this.api.post('/api/auth/logout');
  }

  async getCurrentUser() {
    return this.api.get('/api/auth/me');
  }

  // Task endpoints
  async getTasks(params?: { completed?: boolean; limit?: number; offset?: number }) {
    const response = await this.api.get('/api/tasks', { params });

    // Handle different response formats
    if (response.data.success && response.data.data && response.data.data.tasks) {
      // Format: { success: true, data: { tasks: [...] } }
      return response.data.data.tasks;
    } else if (response.data.success && Array.isArray(response.data.data)) {
      // Format: { success: true, data: [...] }
      return response.data.data;
    } else if (Array.isArray(response.data)) {
      // Format: [...] (direct array)
      return response.data;
    } else {
      // Fallback: return whatever we got
      return response.data;
    }
  }

  async createTask(title: string, description?: string) {
    const response = await this.api.post('/api/tasks', {
      title,
      description: description || null,
    });

    // Handle different response formats for create
    if (response.data.success && response.data.data && response.data.data.task) {
      // Format: { success: true, data: { task: {...} } }
      return response.data.data.task;
    } else if (response.data.success && typeof response.data.data === 'object') {
      // Format: { success: true, data: {...} }
      return response.data.data;
    } else {
      // Fallback
      return response.data;
    }
  }

  async updateTask(id: number, data: { title?: string; description?: string; completed?: boolean }) {
    console.log('Updating task with ID:', id, 'Type:', typeof id, 'and data:', data); // Debug logging

    // Validate the ID before making the request - check for undefined specifically
    if (typeof id === 'undefined' || id === null || typeof id !== 'number' || isNaN(id) || id <= 0) {
      console.error('Invalid task ID provided:', id, 'Type:', typeof id);
      throw new Error(`Invalid task ID: ${id}. Expected a positive number, got ${typeof id}.`);
    }

    try {
      const response = await this.api.put(`/api/tasks/${id}`, data);

      // Handle different response formats for update
      if (response.data.success && response.data.data && response.data.data.task) {
        // Format: { success: true, data: { task: {...} } }
        return response.data.data.task;
      } else if (response.data.success && typeof response.data.data === 'object') {
        // Format: { success: true, data: {...} }
        return response.data.data;
      } else {
        // Fallback
        return response.data;
      }
    } catch (error) {
      console.error(`API call failed for task ID ${id}:`, error);
      throw error;
    }
  }

  async deleteTask(id: number) {
    console.log('Deleting task with ID:', id); // Debug logging

    if (!id || typeof id !== 'number' || isNaN(id)) {
      throw new Error(`Invalid task ID: ${id}. Expected a valid number.`);
    }

    return this.api.delete(`/api/tasks/${id}`);
  }
}

export default new ApiService();