'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import InterviewPrepForm from '@/components/InterviewPrepForm';
import LoadingSteps from '@/components/LoadingSteps';
import KnowledgeBase from '@/components/KnowledgeBase';
import { runInterviewPrep } from '@/lib/api';
import { InterviewPrepRequest, InterviewPrepResponse } from '@/types/interview';

export default function Home() {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);
  const [loadingStep, setLoadingStep] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [showKnowledgeBase, setShowKnowledgeBase] = useState(false);

  const handleSubmit = async (data: InterviewPrepRequest) => {
    setIsLoading(true);
    setError(null);
    setLoadingStep(0);

    // Simulate loading steps
    const stepInterval = setInterval(() => {
      setLoadingStep(prev => {
        if (prev < 3) return prev + 1;
        clearInterval(stepInterval);
        return prev;
      });
    }, 2000);

    try {
      const response: InterviewPrepResponse = await runInterviewPrep(data);
      clearInterval(stepInterval);
      
      // Store result in sessionStorage for results page
      sessionStorage.setItem('interviewResult', JSON.stringify(response));
      router.push('/results');
    } catch (err) {
      clearInterval(stepInterval);
      setError(err instanceof Error ? err.message : 'An error occurred');
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-12">
        <div className="max-w-3xl mx-auto">
          <div className="text-center mb-10">
            <h1 className="text-4xl font-bold text-gray-900 mb-3">
              Interview Preparation Agent
            </h1>
            <p className="text-lg text-gray-600">
              Get personalized interview preparation based on your resume, job description, and company research
            </p>
          </div>

          <div className="bg-white rounded-xl shadow-lg p-8">
            {isLoading ? (
              <LoadingSteps currentStep={loadingStep} />
            ) : (
              <>
                {error && (
                  <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
                    <p className="text-red-700">{error}</p>
                  </div>
                )}
                <InterviewPrepForm onSubmit={handleSubmit} isLoading={isLoading} />
              </>
            )}
          </div>

          <div className="mt-6 text-center">
            <button
              onClick={() => setShowKnowledgeBase(!showKnowledgeBase)}
              className="text-indigo-600 hover:text-indigo-700 font-medium"
            >
              {showKnowledgeBase ? 'Hide Knowledge Base' : 'Show Knowledge Base'}
            </button>
          </div>

          {showKnowledgeBase && <KnowledgeBase />}
        </div>
      </div>
    </div>
  );
}
