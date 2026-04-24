'use client';

import { InterviewPrepSummary } from '@/types/interview';

interface ResultDashboardProps {
  summary: InterviewPrepSummary;
}

interface ResultSectionProps {
  title: string;
  content: string | string[];
}

function ResultSection({ title, content }: ResultSectionProps) {
  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
      <h3 className="text-lg font-semibold text-gray-900 mb-3">{title}</h3>
      {Array.isArray(content) ? (
        <ul className="space-y-2">
          {content.map((item, index) => (
            <li key={index} className="text-gray-700 flex items-start">
              <span className="text-blue-600 mr-2">•</span>
              <span>{item}</span>
            </li>
          ))}
        </ul>
      ) : (
        <p className="text-gray-700 whitespace-pre-wrap">{content}</p>
      )}
    </div>
  );
}

export default function ResultDashboard({ summary }: ResultDashboardProps) {
  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Interview Preparation Summary</h2>
      
      <div className="grid gap-6">
        <ResultSection title="Candidate Profile" content={summary.candidate_profile_summary} />
        <ResultSection title="Role Summary" content={summary.role_summary} />
        <ResultSection title="Company Summary" content={summary.company_summary} />
        <ResultSection title="Recent Company Trends" content={summary.company_recent_trends} />
        <ResultSection title="Resume-Role Fit" content={summary.resume_role_fit} />
        <ResultSection title="Likely Interview Questions" content={summary.likely_interview_questions} />
        <ResultSection title="Strong Talking Points" content={summary.strong_talking_points} />
        <ResultSection title="Risk Areas / Gaps" content={summary.risk_areas_or_gaps} />
        <ResultSection title="Recommended Answer Strategy" content={summary.recommended_answer_strategy} />
        <ResultSection title="Final Interview Brief" content={summary.final_interview_brief} />
      </div>
    </div>
  );
}
