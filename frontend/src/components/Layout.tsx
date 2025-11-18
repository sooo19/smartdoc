/**
 * 레이아웃 컴포넌트
 * 공통 헤더와 내비게이션을 제공합니다.
 */

import { ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { FileText, Search, Upload, LayoutDashboard } from 'lucide-react';

interface LayoutProps {
  children: ReactNode;
}

export default function Layout({ children }: LayoutProps) {
  const location = useLocation();

  const navItems = [
    { path: '/', icon: Search, label: '검색' },
    { path: '/documents', icon: FileText, label: '문서 관리' },
    { path: '/upload', icon: Upload, label: '업로드' },
  ];

  const isActive = (path: string) => location.pathname === path;

  return (
    <div className="min-h-screen bg-gray-50">
      {/* 헤더 */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            {/* 로고 */}
            <Link to="/" className="flex items-center space-x-2">
              <LayoutDashboard className="w-8 h-8 text-primary-600" />
              <span className="text-2xl font-bold text-gray-900">
                SmartDoc
              </span>
            </Link>

            {/* 내비게이션 */}
            <nav className="flex space-x-1">
              {navItems.map((item) => {
                const Icon = item.icon;
                const active = isActive(item.path);

                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={`
                      flex items-center space-x-2 px-4 py-2 rounded-lg
                      transition-colors duration-200
                      ${
                        active
                          ? 'bg-primary-50 text-primary-700 font-medium'
                          : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                      }
                    `}
                  >
                    <Icon className="w-5 h-5" />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </nav>
          </div>
        </div>
      </header>

      {/* 메인 컨텐츠 */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>

      {/* 푸터 */}
      <footer className="bg-white border-t border-gray-200 mt-auto">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-gray-500 text-sm">
            © 2024 SmartDoc. 지능형 문서 검색 시스템
          </p>
        </div>
      </footer>
    </div>
  );
}

