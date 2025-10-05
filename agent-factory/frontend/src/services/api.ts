import axios from 'axios';
import type { AgentSpec, Project, AgentTemplate, ExecutionResult } from '@/types';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const projectsApi = {
  // Create new project
  create: async (spec: AgentSpec): Promise<Project> => {
    const response = await api.post('/projects', spec);
    return response.data;
  },

  // List all projects
  list: async (): Promise<Project[]> => {
    const response = await api.get('/projects');
    return response.data;
  },

  // Get project by ID
  get: async (id: string): Promise<Project> => {
    const response = await api.get(`/projects/${id}`);
    return response.data;
  },

  // Generate agent from project
  generate: async (id: string): Promise<{project: Project; template: AgentTemplate; kb_id: string}> => {
    const response = await api.post(`/projects/${id}/generate`);
    return response.data;
  },

  // Upload data file
  uploadData: async (id: string, file: File): Promise<{message: string; path: string}> => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post(`/projects/${id}/upload`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Run agent with query
  run: async (id: string, query: string): Promise<ExecutionResult> => {
    const response = await api.post(`/projects/${id}/run`, { query });
    return response.data;
  },

  // Chat with specialized agent
  chat: async (id: string, message: string): Promise<{response: string; citations: string[]; timestamp: string}> => {
    const response = await api.post(`/projects/${id}/chat`, { message });
    return response.data;
  },
};

export const templatesApi = {
  // List all templates
  list: async (): Promise<AgentTemplate[]> => {
    const response = await api.get('/templates');
    return response.data;
  },

  // Get template by ID
  get: async (id: string): Promise<AgentTemplate> => {
    const response = await api.get(`/templates/${id}`);
    return response.data;
  },
};

export const healthApi = {
  check: async (): Promise<{status: string; timestamp: string}> => {
    const response = await api.get('/health');
    return response.data;
  },
};

export default api;