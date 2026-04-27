import {
  InterviewPrepRequest,
  InterviewPrepResponse,
  HealthResponse,
  WikipediaIngestRequest,
  WikipediaIngestResponse,
  PDFIngestResponse,
  KnowledgeQueryRequest,
  KnowledgeQueryResponse,
} from '@/types/interview';

const API_BASE_URL = (process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '');

function isStringArray(value: unknown): value is string[] {
  return Array.isArray(value) && value.every((item) => typeof item === 'string');
}

function isInterviewPrepResponse(value: unknown): value is InterviewPrepResponse {
  if (!value || typeof value !== 'object') return false;
  const data = value as Record<string, unknown>;
  const summary = data.summary as Record<string, unknown> | undefined;
  if (!summary || typeof summary !== 'object') return false;

  return (
    typeof data.status === 'string' &&
    typeof summary.candidate_profile_summary === 'string' &&
    typeof summary.role_summary === 'string' &&
    typeof summary.company_summary === 'string' &&
    isStringArray(summary.recent_company_trends) &&
    typeof summary.candidate_role_fit === 'string' &&
    typeof summary.candidate_company_fit_context === 'string' &&
    isStringArray(summary.likely_interview_focus_areas) &&
    isStringArray(summary.likely_questions) &&
    isStringArray(summary.suggested_talking_points) &&
    isStringArray(summary.risks_or_gaps_to_prepare_for) &&
    typeof summary.final_prompt_summary === 'string'
  );
}

export async function healthCheck(): Promise<HealthResponse> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/health`);
    if (!response.ok) {
      throw new Error('Health check failed');
    }
    return await response.json();
  } catch (error) {
    throw new Error(`Network error: ${error instanceof Error ? error.message : 'Unknown error'}`);
  }
}

export async function runInterviewPrep(payload: InterviewPrepRequest): Promise<InterviewPrepResponse> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/interview-prep`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(errorData.detail || 'Request failed');
    }

    const responseData: unknown = await response.json();
    // if (!isInterviewPrepResponse(responseData)) {
    //   throw new Error('Invalid response from backend workflow');
    // }

    return responseData as InterviewPrepResponse;
  } catch (error) {
    if (error instanceof Error) {
      throw error;
    }
    throw new Error('Unknown error occurred');
  }
}

export async function ingestWikipedia(
  payload: WikipediaIngestRequest
): Promise<WikipediaIngestResponse> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/knowledge/ingest/wiki`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(errorData.detail || 'Wikipedia ingestion failed');
    }

    return await response.json();
  } catch (error) {
    if (error instanceof Error) {
      throw error;
    }
    throw new Error('Unknown error occurred');
  }
}

export async function ingestPDF(
  sessionId: string,
  files: File[],
  companyName?: string
): Promise<PDFIngestResponse> {
  try {
    const formData = new FormData();
    files.forEach((file) => formData.append('files', file));
    formData.append('session_id', sessionId);
    if (companyName) formData.append('company_name', companyName);

    const response = await fetch(`${API_BASE_URL}/api/knowledge/ingest/pdf`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(errorData.detail || 'PDF ingestion failed');
    }

    return await response.json();
  } catch (error) {
    if (error instanceof Error) {
      throw error;
    }
    throw new Error('Unknown error occurred');
  }
}

export async function queryKnowledgeBase(
  payload: KnowledgeQueryRequest
): Promise<KnowledgeQueryResponse> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/knowledge/query`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(errorData.detail || 'Query failed');
    }

    return await response.json();
  } catch (error) {
    if (error instanceof Error) {
      throw error;
    }
    throw new Error('Unknown error occurred');
  }
}
