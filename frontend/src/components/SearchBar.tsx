/**
 * 검색바 컴포넌트
 * AI 검색과 파일명 검색을 지원합니다.
 */

import { useState } from 'react';
import { Search, Loader2 } from 'lucide-react';

interface SearchBarProps {
  onSearch: (query: string, searchType: 'ai' | 'filename') => void;
  isLoading?: boolean;
  placeholder?: string;
}

export default function SearchBar({
  onSearch,
  isLoading = false,
  placeholder = '무엇이든 물어보세요...',
}: SearchBarProps) {
  const [query, setQuery] = useState('');
  const [searchType, setSearchType] = useState<'ai' | 'filename'>('ai');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      onSearch(query.trim(), searchType);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="w-full">
      <div className="relative">
        {/* 검색 입력 */}
        <div className="relative flex items-center">
          <Search className="absolute left-4 w-5 h-5 text-gray-400" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={placeholder}
            disabled={isLoading}
            className="
              w-full pl-12 pr-4 py-4 
              text-lg
              border-2 border-gray-200 
              rounded-xl
              focus:outline-none focus:border-primary-500
              disabled:bg-gray-100 disabled:cursor-not-allowed
              transition-colors duration-200
            "
          />
          {isLoading && (
            <Loader2 className="absolute right-4 w-5 h-5 text-primary-600 animate-spin" />
          )}
        </div>

        {/* 검색 타입 선택 버튼 */}
        <div className="flex gap-3 mt-4">
          <button
            type="submit"
            onClick={() => setSearchType('ai')}
            disabled={isLoading}
            className={`
              flex-1 py-3 px-6 rounded-lg font-medium
              transition-all duration-200
              ${
                searchType === 'ai'
                  ? 'bg-primary-600 text-white shadow-lg shadow-primary-200'
                  : 'bg-white text-gray-700 border-2 border-gray-200 hover:border-primary-300'
              }
              disabled:opacity-50 disabled:cursor-not-allowed
            `}
          >
            🤖 AI 답변 검색
          </button>

          <button
            type="submit"
            onClick={() => setSearchType('filename')}
            disabled={isLoading}
            className={`
              flex-1 py-3 px-6 rounded-lg font-medium
              transition-all duration-200
              ${
                searchType === 'filename'
                  ? 'bg-primary-600 text-white shadow-lg shadow-primary-200'
                  : 'bg-white text-gray-700 border-2 border-gray-200 hover:border-primary-300'
              }
              disabled:opacity-50 disabled:cursor-not-allowed
            `}
          >
            📄 문서명 검색
          </button>
        </div>
      </div>
    </form>
  );
}

