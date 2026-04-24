'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import ResultDashboard from '@/components/ResultDashboard';
import { InterviewPrepResponse } from '@/types/interview';

export default function ResultsPage() {
  const router = useRouter();
  const [result, setResult] = useState<InterviewPrepResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const storedResult = sessionStorage.getItem('interviewResult');
    if (storedResult) {
      try {
        setResult(JSON.parse(storedResult));
      } catch (e) {
        setError('Failed to load results');
      }
    } else {
      setError('No results found. Please start over.');
    }
  }, []);

  const handleNewRequest = () => {
    sessionStorage.removeItem('interviewResult');
    router.push('/');
  };

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
        <div className="container mx-auto px-4 py-12">
          <div className="max-w-3xl mx-auto">
            <div className="bg-white rounded-xl shadow-lg p-8">
              <div className="text-center">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">Error</h2>
                <p className="text-gray-600 mb-6">{error}</p>
                <button
                  onClick={handleNewRequest}
                  className="bg-blue-600 text-white py-2 px-6 rounded-lg hover:bg-blue-700 transition-colors"
                >
                  Start Over
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
        <div className="container mx-auto px-4 py-12">
          <div className="max-w-3xl mx-auto">
            <div className="bg-white rounded-xl shadow-lg p-8">
              <div className="text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
                <p className="text-gray-600">Loading results...</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-12">
        <div className="max-w-4xl mx-auto">
          <div className="bg-white rounded-xl shadow-lg p-8">
            <div className="mb-6 flex justify-between items-center">
              <h1 className="text-3xl font-bold text-gray-900">Your Interview Prep</h1>
              <button
                onClick={handleNewRequest}
                className="bg-blue-600 text-white py-2 px-6 rounded-lg hover:bg-blue-700 transition-colors"
              >
                New Request
              </button>
            </div>
            <ResultDashboard summary={result.summary} />
          </div>
        </div>
      </div>
    </div>
  );
}
