/**
 * API 서비스
 * 백엔드와 통신하는 모든 API 함수들
 */

import axios from 'axios';
import type { Document, SearchResult, SearchHistory, Statistics, UploadResponse } from '@/types';

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// 문서 관련 API
export const documentAPI = {
  /**
   * 문서 업로드
   */
  upload: async (file: File, category: string, tags: string): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('category', category);
    formData.append('tags', tags);
    
    const response = await api.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  },

  /**
   * 문서 목록 조회
   */
  list: async (params: {
    skip?: number;
    limit?: number;
    category?: string;
    search?: string;
  }): Promise<{
    total: number;
    skip: number;
    limit: number;
    documents: Document[];
  }> => {
    const response = await api.get('/documents/', { params });
    return response.data;
  },

  /**
   * 문서 상세 조회
   */
  get: async (id: number): Promise<Document> => {
    const response = await api.get(`/documents/${id}`);
    return response.data;
  },

  /**
   * 문서 삭제
   */
  delete: async (id: number): Promise<{ message: string }> => {
    const response = await api.delete(`/documents/${id}`);
    return response.data;
  },

  /**
   * 문서 통계
   */
  stats: async (): Promise<Statistics> => {
    const response = await api.get('/documents/stats');
    return response.data;
  },

  /**
   * 파일명 검색
   */
  searchByFilename: async (query: string): Promise<{
    query: string;
    count: number;
    documents: Document[];
  }> => {
    const response = await api.get('/documents/search/filename', {
      params: { query },
    });
    return response.data;
  },
};

// 검색 관련 API
export const searchAPI = {
  /**
   * AI 기반 검색
   */
  aiSearch: async (query: string): Promise<SearchResult> => {
    const response = await api.post('/search/ai', {
      query,
      search_type: 'ai',
    });
    return response.data;
  },

  /**
   * 검색 히스토리 조회
   */
  history: async (limit: number = 10): Promise<{ history: SearchHistory[] }> => {
    const response = await api.get('/search/history', {
      params: { limit },
    });
    return response.data;
  },

  /**
   * 피드백 제출
   */
  feedback: async (data: {
    query: string;
    answer: string;
    rating: number;
    comment?: string;
  }): Promise<{ message: string }> => {
    const response = await api.post('/search/feedback', data);
    return response.data;
  },

  /**
   * 추천 검색어
   */
  suggestions: async (): Promise<{ suggestions: string[] }> => {
    const response = await api.get('/search/suggestions');
    return response.data;
  },
};

// 헬스 체크
export const healthCheck = async (): Promise<{
  status: string;
  environment: string;
  openai_configured: boolean;
}> => {
  const response = await api.get('/health');
  return response.data;
};

export default api;

