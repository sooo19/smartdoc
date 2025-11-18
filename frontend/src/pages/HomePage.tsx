/**
 * 홈 페이지 (검색 중심)
 */

import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import SearchBar from '@/components/SearchBar';
import AIAnswer from '@/components/AIAnswer';
import DocumentList from '@/components/DocumentList';
import { searchAPI, documentAPI } from '@/services/api';
import type { SearchResult } from '@/types';
import { Lightbulb, TrendingUp } from 'lucide-react';

export default function HomePage() {
  const [searchResult, setSearchResult] = useState<SearchResult | null>(null);
  const [searchType, setSearchType] = useState<'ai' | 'filename' | null>(null);
  const [searching, setSearching] = useState(false);
  const [currentQuery, setCurrentQuery] = useState('');
  const [filenameResults, setFilenameResults] = useState<any>(null);

  // 통계 정보 가져오기
  const { data: stats } = useQuery({
    queryKey: ['stats'],
    queryFn: documentAPI.stats,
  });

  // 추천 검색어 가져오기
  const { data: suggestions } = useQuery({
    queryKey: ['suggestions'],
    queryFn: searchAPI.suggestions,
  });

  const handleSearch = async (query: string, type: 'ai' | 'filename') => {
    setSearching(true);
    setCurrentQuery(query);
    setSearchType(type);
    setSearchResult(null);
    setFilenameResults(null);

    try {
      if (type === 'ai') {
        const result = await searchAPI.aiSearch(query);
        setSearchResult(result);
      } else {
        const result = await documentAPI.searchByFilename(query);
        setFilenameResults(result);
      }
    } catch (error) {
      console.error('Search failed:', error);
    } finally {
      setSearching(false);
    }
  };

  const handleSuggestionClick = (suggestion: string) => {
    handleSearch(suggestion, 'ai');
  };

  return (
    <div className="space-y-8">
      {/* 검색 섹션 */}
      <div className="max-w-3xl mx-auto">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-3">
            무엇을 도와드릴까요?
          </h1>
          <p className="text-lg text-gray-600">
            문서에서 필요한 정보를 AI가 찾아드립니다
          </p>
        </div>

        <SearchBar
          onSearch={handleSearch}
          isLoading={searching}
        />

        {/* 추천 질문 */}
        {!searchResult && !filenameResults && suggestions && (
          <div className="mt-8">
            <div className="flex items-center space-x-2 mb-4">
              <Lightbulb className="w-5 h-5 text-yellow-500" />
              <h3 className="text-lg font-semibold text-gray-900">
                추천 질문
              </h3>
            </div>

            <div className="flex flex-wrap gap-2">
              {suggestions.suggestions.map((suggestion, index) => (
                <button
                  key={index}
                  onClick={() => handleSuggestionClick(suggestion)}
                  className="px-4 py-2 bg-white border border-gray-200 rounded-lg hover:border-primary-400 hover:bg-primary-50 transition-colors text-sm text-gray-700"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* 통계 */}
        {!searchResult && !filenameResults && stats && (
          <div className="mt-8 bg-gradient-to-r from-primary-50 to-blue-50 rounded-xl p-6">
            <div className="flex items-center space-x-2 mb-4">
              <TrendingUp className="w-5 h-5 text-primary-600" />
              <h3 className="text-lg font-semibold text-gray-900">통계</h3>
            </div>

            <div className="grid grid-cols-3 gap-4">
              <div className="bg-white rounded-lg p-4 text-center">
                <p className="text-3xl font-bold text-primary-600">
                  {stats.total_documents}
                </p>
                <p className="text-sm text-gray-600 mt-1">총 문서</p>
              </div>

              <div className="bg-white rounded-lg p-4 text-center">
                <p className="text-3xl font-bold text-primary-600">
                  {stats.categories.length}
                </p>
                <p className="text-sm text-gray-600 mt-1">카테고리</p>
              </div>

              <div className="bg-white rounded-lg p-4 text-center">
                <p className="text-3xl font-bold text-primary-600">
                  {stats.file_types.length}
                </p>
                <p className="text-sm text-gray-600 mt-1">파일 타입</p>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* 검색 결과 */}
      {searchType === 'ai' && searchResult && (
        <div className="max-w-4xl mx-auto">
          <button
            onClick={() => {
              setSearchResult(null);
              setSearchType(null);
            }}
            className="mb-4 text-primary-600 hover:text-primary-700 font-medium"
          >
            ← 새로운 검색
          </button>

          <div className="mb-4">
            <p className="text-sm text-gray-500">검색 질문:</p>
            <p className="text-xl font-semibold text-gray-900">
              "{currentQuery}"
            </p>
          </div>

          <AIAnswer query={currentQuery} result={searchResult} />
        </div>
      )}

      {searchType === 'filename' && filenameResults && (
        <div className="max-w-4xl mx-auto">
          <button
            onClick={() => {
              setFilenameResults(null);
              setSearchType(null);
            }}
            className="mb-4 text-primary-600 hover:text-primary-700 font-medium"
          >
            ← 새로운 검색
          </button>

          <div className="mb-4">
            <p className="text-sm text-gray-500">검색어:</p>
            <p className="text-xl font-semibold text-gray-900">
              "{currentQuery}" - {filenameResults.count}개 결과
            </p>
          </div>

          <DocumentList documents={filenameResults.documents} />
        </div>
      )}
    </div>
  );
}

