'use client';

import { InterviewPrepSummary, CompanyData } from '@/types/interview';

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

function CompanyDataSection({ companyData }: { companyData: CompanyData }) {
  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
      <h3 className="text-lg font-semibold text-gray-900 mb-3">About Company</h3>
      <div className="space-y-4">
        <div>
          <h4 className="font-medium text-gray-900 mb-1">Overview</h4>
          <p className="text-gray-700">{companyData.company_overview}</p>
        </div>
        <div>
          <h4 className="font-medium text-gray-900 mb-1">Products/Services</h4>
          <ul className="space-y-1">
            {companyData.company_products_or_services.map((item, index) => (
              <li key={index} className="text-gray-700 flex items-start">
                <span className="text-blue-600 mr-2">•</span>
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h4 className="font-medium text-gray-900 mb-1">Industry Context</h4>
          <p className="text-gray-700">{companyData.industry_context}</p>
        </div>
        <div>
          <h4 className="font-medium text-gray-900 mb-1">Recent Trends</h4>
          <ul className="space-y-1">
            {companyData.recent_trends.map((item, index) => (
              <li key={index} className="text-gray-700 flex items-start">
                <span className="text-blue-600 mr-2">•</span>
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h4 className="font-medium text-gray-900 mb-1">Role-Relevant Context</h4>
          <ul className="space-y-1">
            {companyData.role_relevant_context.map((item, index) => (
              <li key={index} className="text-gray-700 flex items-start">
                <span className="text-blue-600 mr-2">•</span>
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h4 className="font-medium text-gray-900 mb-1">Key Leadership</h4>
          <ul className="space-y-1">
            {companyData.key_leadership.map((item, index) => (
              <li key={index} className="text-gray-700 flex items-start">
                <span className="text-blue-600 mr-2">•</span>
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

export default function ResultDashboard({ summary }: ResultDashboardProps) {
  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Interview Preparation Summary</h2>
      
      <div className="grid gap-6">
        <CompanyDataSection companyData={summary.company_data} />
        <ResultSection title="Company Summary" content={summary.company_overview} />
        <ResultSection title="Recent Company Trends" content={summary.recent_trends} />
        <ResultSection title="Candidate-Role Fit" content={summary.resume_match} />
        <ResultSection title="Candidate-Company Fit Context" content={summary.jd_match} />
        <ResultSection title="Likely Interview Questions" content={summary.possible_questions} />
        <ResultSection title="Strong Talking Points" content={summary.interview_talking_points} />
        <ResultSection title="Final Preparation Advice" content={summary.preparation_advice} />
      </div>
    </div>
  );
}
