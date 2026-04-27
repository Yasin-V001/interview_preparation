'use client';

import { useState } from 'react';
import { InterviewPrepRequest } from '@/types/interview';

interface InterviewPrepFormProps {
  onSubmit: (data: InterviewPrepRequest) => void;
  isLoading: boolean;
}

export default function InterviewPrepForm({ onSubmit, isLoading }: InterviewPrepFormProps) {
  const [formData, setFormData] = useState<InterviewPrepRequest>({
    resume_text: '',
    job_description: '',
    company_name: '',
    session_id: '',
  });

  const [errors, setErrors] = useState<Partial<Record<keyof InterviewPrepRequest, string>>>({});

  const validateForm = (): boolean => {
    const newErrors: Partial<Record<keyof InterviewPrepRequest, string>> = {};

    if (!formData.resume_text.trim()) {
      newErrors.resume_text = 'Resume is required';
    }
    if (!formData.job_description.trim()) {
      newErrors.job_description = 'Job description is required';
    }
    if (!formData.company_name.trim()) {
      newErrors.company_name = 'Company name is required';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (validateForm()) {
      onSubmit(formData);
    }
  };

  const handleChange = (field: keyof InterviewPrepRequest, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    if (errors[field]) {
      setErrors(prev => ({ ...prev, [field]: undefined }));
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div>
        <label htmlFor="resume" className="block text-sm font-medium text-gray-700 mb-2">
          Resume
        </label>
        <textarea
          id="resume"
          rows={8}
          value={formData.resume_text}
          onChange={(e) => handleChange('resume_text', e.target.value)}
          className={`w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none ${
            errors.resume_text ? 'border-red-500' : 'border-gray-300'
          }`}
          placeholder="Paste your resume text here..."
          disabled={isLoading}
        />
        {errors.resume_text && (
          <p className="mt-1 text-sm text-red-600">{errors.resume_text}</p>
        )}
      </div>

      <div>
        <label htmlFor="jobDescription" className="block text-sm font-medium text-gray-700 mb-2">
          Job Description
        </label>
        <textarea
          id="jobDescription"
          rows={8}
          value={formData.job_description}
          onChange={(e) => handleChange('job_description', e.target.value)}
          className={`w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none ${
            errors.job_description ? 'border-red-500' : 'border-gray-300'
          }`}
          placeholder="Paste the job description here..."
          disabled={isLoading}
        />
        {errors.job_description && (
          <p className="mt-1 text-sm text-red-600">{errors.job_description}</p>
        )}
      </div>

      <div>
        <label htmlFor="company" className="block text-sm font-medium text-gray-700 mb-2">
          Company Name
        </label>
        <input
          id="company"
          type="text"
          value={formData.company_name}
          onChange={(e) => handleChange('company_name', e.target.value)}
          className={`w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
            errors.company_name ? 'border-red-500' : 'border-gray-300'
          }`}
          placeholder="Enter the company name"
          disabled={isLoading}
        />
        {errors.company_name && (
          <p className="mt-1 text-sm text-red-600">{errors.company_name}</p>
        )}
      </div>

      <div>
        <label htmlFor="sessionId" className="block text-sm font-medium text-gray-700 mb-2">
          Session ID (Optional - for RAG context)
        </label>
        <input
          id="sessionId"
          type="text"
          value={formData.session_id || ''}
          onChange={(e) => handleChange('session_id', e.target.value)}
          className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          placeholder="Enter session ID if you have ingested documents"
          disabled={isLoading}
        />
        <p className="mt-1 text-sm text-gray-500">
          Use the Knowledge Base section below to ingest documents first
        </p>
      </div>

      <button
        type="submit"
        disabled={isLoading}
        className="w-full bg-blue-600 text-white py-3 px-6 rounded-lg font-medium hover:bg-blue-700 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
      >
        {isLoading ? 'Processing...' : 'Generate Interview Prep'}
      </button>
    </form>
  );
}
