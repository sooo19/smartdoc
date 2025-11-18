/**
 * TypeScript 타입 정의
 */

export interface Document {
  id: number;
  filename: string;
  file_type: string;
  file_size: number;
  category: string;
  tags: string[];
  upload_date: string;
  status: string;
}

export interface SearchResult {
  answer: string;
  sources: DocumentSource[];
  success: boolean;
}

export interface DocumentSource {
  filename: string;
  category: string;
  chunks: {
    content: string;
    similarity_score: number;
  }[];
}

export interface SearchHistory {
  id: number;
  query: string;
  search_type: string;
  result_count: number;
  search_date: string;
}

export interface Statistics {
  total_documents: number;
  categories: {
    name: string;
    count: number;
  }[];
  file_types: {
    type: string;
    count: number;
  }[];
}

export interface UploadResponse {
  message: string;
  document: {
    id: number;
    filename: string;
    file_type: string;
    file_size: number;
    category: string;
    tags: string;
    chunks_created: number;
    status: string;
  };
}

