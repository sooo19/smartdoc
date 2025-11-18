/**
 * AI 답변 표시 컴포넌트
 */

import { useState } from 'react';
import { ThumbsUp, ThumbsDown, FileText, ChevronDown, ChevronUp } from 'lucide-react';
import type { SearchResult } from '@/types';
import { searchAPI } from '@/services/api';

interface AIAnswerProps {
  query: string;
  result: SearchResult;
}

export default function AIAnswer({ query, result }: AIAnswerProps) {
  const [feedbackGiven, setFeedbackGiven] = useState(false);
  const [expandedSources, setExpandedSources] = useState<Set<number>>(new Set());

  const handleFeedback = async (rating: number) => {
    if (feedbackGiven) return;

    try {
      await searchAPI.feedback({
        query,
        answer: result.answer,
        rating,
      });
      setFeedbackGiven(true);
    } catch (error) {
      console.error('Failed to submit feedback:', error);
    }
  };

  const toggleSource = (index: number) => {
    const newExpanded = new Set(expandedSources);
    if (newExpanded.has(index)) {
      newExpanded.delete(index);
    } else {
      newExpanded.add(index);
    }
    setExpandedSources(newExpanded);
  };

  return (
    <div className="space-y-6">
      {/* AI 답변 */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <div className="flex items-start justify-between mb-4">
          <div className="flex items-center space-x-2">
            <span className="text-2xl">🤖</span>
            <h3 className="text-lg font-semibold text-gray-900">AI 답변</h3>
          </div>

          {/* 피드백 버튼 */}
          {!feedbackGiven && (
            <div className="flex space-x-2">
              <button
                onClick={() => handleFeedback(1)}
                className="p-2 rounded-lg hover:bg-green-50 text-gray-400 hover:text-green-600 transition-colors"
                title="도움이 되었어요"
              >
                <ThumbsUp className="w-5 h-5" />
              </button>
              <button
                onClick={() => handleFeedback(-1)}
                className="p-2 rounded-lg hover:bg-red-50 text-gray-400 hover:text-red-600 transition-colors"
                title="도움이 안 되었어요"
              >
                <ThumbsDown className="w-5 h-5" />
              </button>
            </div>
          )}

          {feedbackGiven && (
            <span className="text-sm text-green-600 font-medium">
              ✓ 피드백 감사합니다
            </span>
          )}
        </div>

        {/* 답변 내용 */}
        <div className="prose prose-sm max-w-none">
          <div className="whitespace-pre-wrap text-gray-700 leading-relaxed">
            {result.answer}
          </div>
        </div>
      </div>

      {/* 참고 문서 */}
      {result.sources && result.sources.length > 0 && (
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <div className="flex items-center space-x-2 mb-4">
            <FileText className="w-5 h-5 text-primary-600" />
            <h3 className="text-lg font-semibold text-gray-900">
              참고 문서 ({result.sources.length}개)
            </h3>
          </div>

          <div className="space-y-3">
            {result.sources.map((source, index) => (
              <div
                key={index}
                className="border border-gray-200 rounded-lg overflow-hidden"
              >
                <button
                  onClick={() => toggleSource(index)}
                  className="w-full flex items-center justify-between p-4 hover:bg-gray-50 transition-colors"
                >
                  <div className="flex items-center space-x-3">
                    <span className="text-2xl">📄</span>
                    <div className="text-left">
                      <p className="font-medium text-gray-900">
                        {source.filename}
                      </p>
                      <p className="text-sm text-gray-500">
                        카테고리: {source.category}
                      </p>
                    </div>
                  </div>

                  {expandedSources.has(index) ? (
                    <ChevronUp className="w-5 h-5 text-gray-400" />
                  ) : (
                    <ChevronDown className="w-5 h-5 text-gray-400" />
                  )}
                </button>

                {expandedSources.has(index) && (
                  <div className="border-t border-gray-200 bg-gray-50 p-4">
                    <p className="text-sm text-gray-600 mb-2 font-medium">
                      관련 내용:
                    </p>
                    {source.chunks.map((chunk, chunkIndex) => (
                      <div
                        key={chunkIndex}
                        className="bg-white rounded p-3 mb-2 last:mb-0"
                      >
                        <p className="text-sm text-gray-700">
                          {chunk.content}
                        </p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

