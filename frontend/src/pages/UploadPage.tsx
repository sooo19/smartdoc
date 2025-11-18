/**
 * 업로드 페이지
 */

import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import UploadModal from '@/components/UploadModal';
import { Upload as UploadIcon } from 'lucide-react';

export default function UploadPage() {
  const [isModalOpen, setIsModalOpen] = useState(true);
  const navigate = useNavigate();

  const handleClose = () => {
    setIsModalOpen(false);
    navigate('/documents');
  };

  const handleSuccess = () => {
    navigate('/documents');
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="text-center mb-8">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-primary-100 rounded-full mb-4">
          <UploadIcon className="w-8 h-8 text-primary-600" />
        </div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          문서 업로드
        </h1>
        <p className="text-lg text-gray-600">
          분석할 문서를 업로드해주세요
        </p>
      </div>

      <div className="bg-white rounded-xl border-2 border-dashed border-gray-300 p-12">
        <div className="text-center">
          <UploadIcon className="w-16 h-16 mx-auto mb-4 text-gray-400" />
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            문서 업로드 시작
          </h2>
          <p className="text-gray-600 mb-6">
            업로드 버튼을 클릭하여 시작하세요
          </p>
          <button
            onClick={() => setIsModalOpen(true)}
            className="px-8 py-3 bg-primary-600 text-white rounded-lg font-medium hover:bg-primary-700 transition-colors"
          >
            업로드 시작
          </button>
        </div>

        {/* 업로드 가이드 */}
        <div className="mt-12 pt-8 border-t border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            📋 업로드 가이드
          </h3>

          <div className="space-y-3 text-gray-600">
            <div className="flex items-start space-x-2">
              <span className="font-semibold text-primary-600">1.</span>
              <p>
                <strong>지원 포맷:</strong> PDF, DOCX, TXT, Markdown, XLSX 파일을 업로드할 수 있습니다.
              </p>
            </div>

            <div className="flex items-start space-x-2">
              <span className="font-semibold text-primary-600">2.</span>
              <p>
                <strong>파일 크기:</strong> 파일 크기는 최대 10MB까지 가능합니다.
              </p>
            </div>

            <div className="flex items-start space-x-2">
              <span className="font-semibold text-primary-600">3.</span>
              <p>
                <strong>카테고리:</strong> 문서의 용도에 맞는 카테고리를 선택해주세요.
              </p>
            </div>

            <div className="flex items-start space-x-2">
              <span className="font-semibold text-primary-600">4.</span>
              <p>
                <strong>태그:</strong> 검색이 용이하도록 관련 태그를 추가해주세요.
              </p>
            </div>

            <div className="flex items-start space-x-2">
              <span className="font-semibold text-primary-600">5.</span>
              <p>
                <strong>처리 시간:</strong> 업로드 후 AI 분석에는 수십 초가 소요될 수 있습니다.
              </p>
            </div>
          </div>
        </div>
      </div>

      <UploadModal
        isOpen={isModalOpen}
        onClose={handleClose}
        onSuccess={handleSuccess}
      />
    </div>
  );
}

