/**
 * 유틸리티 함수들
 */

import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

/**
 * Tailwind CSS 클래스를 병합하는 함수
 */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/**
 * 파일 크기를 사람이 읽기 쉬운 형태로 변환
 */
export function formatFileSize(bytes: number): string {
  if (bytes === 0) return '0 Bytes';
  
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  
  return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
}

/**
 * 날짜를 한국 형식으로 포맷팅
 */
export function formatDate(dateString: string): string {
  const date = new Date(dateString);
  return date.toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  });
}

/**
 * 파일 확장자로부터 아이콘 이름 반환
 */
export function getFileIcon(fileType: string): string {
  const iconMap: Record<string, string> = {
    'pdf': '📄',
    'docx': '📝',
    'doc': '📝',
    'txt': '📃',
    'md': '📋',
    'xlsx': '📊',
    'xls': '📊',
  };
  
  return iconMap[fileType.toLowerCase()] || '📄';
}

/**
 * 파일 확장자 검증
 */
export function isValidFileType(filename: string): boolean {
  const validExtensions = ['.pdf', '.docx', '.doc', '.txt', '.md', '.xlsx', '.xls'];
  const ext = filename.toLowerCase().substring(filename.lastIndexOf('.'));
  return validExtensions.includes(ext);
}

