/**
 * 문서 목록 컴포넌트
 */

import { Trash2, Star } from 'lucide-react';
import type { Document } from '@/types';
import { formatFileSize, formatDate, getFileIcon } from '@/lib/utils';

interface DocumentListProps {
  documents: Document[];
  onDelete?: (id: number) => void;
  onToggleFavorite?: (id: number) => void;
  favorites?: Set<number>;
}

export default function DocumentList({
  documents,
  onDelete,
  favorites = new Set(),
}: DocumentListProps) {
  if (documents.length === 0) {
    return (
      <div className="text-center py-12">
        <div className="text-6xl mb-4">📭</div>
        <p className="text-gray-500 text-lg">문서가 없습니다</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {documents.map((doc) => (
        <div
          key={doc.id}
          className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
        >
          <div className="flex items-start justify-between">
            {/* 문서 정보 */}
            <div className="flex items-start space-x-4 flex-1">
              {/* 파일 아이콘 */}
              <div className="text-4xl">{getFileIcon(doc.file_type)}</div>

              {/* 상세 정보 */}
              <div className="flex-1 min-w-0">
                <div className="flex items-center space-x-2 mb-1">
                  <h3 className="text-lg font-semibold text-gray-900 truncate">
                    {doc.filename}
                  </h3>
                  {favorites.has(doc.id) && (
                    <Star className="w-4 h-4 text-yellow-400 fill-current flex-shrink-0" />
                  )}
                </div>

                <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-gray-500">
                  <span>{formatFileSize(doc.file_size)}</span>
                  <span>•</span>
                  <span>{formatDate(doc.upload_date)}</span>
                  <span>•</span>
                  <span className="px-2 py-0.5 bg-primary-50 text-primary-700 rounded-full text-xs font-medium">
                    {doc.category}
                  </span>
                </div>

                {/* 태그 */}
                {doc.tags && doc.tags.length > 0 && (
                  <div className="flex flex-wrap gap-2 mt-2">
                    {doc.tags.map((tag, index) => (
                      <span
                        key={index}
                        className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded text-xs"
                      >
                        #{tag}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {/* 액션 버튼 */}
            <div className="flex items-center space-x-2 ml-4">
              {onDelete && (
                <button
                  onClick={() => onDelete(doc.id)}
                  className="p-2 rounded-lg hover:bg-red-50 text-gray-400 hover:text-red-600 transition-colors"
                  title="삭제"
                >
                  <Trash2 className="w-5 h-5" />
                </button>
              )}
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

