export interface InterviewPrepRequest {
  resume_text: string;
  job_description: string;
  company_name: string;
  session_id?: string;
}

export interface CompanyData {
  company_overview: string;
  company_products_or_services: string[];
  industry_context: string;
  recent_trends: string[];
  role_relevant_context: string[];
  key_leadership: string[];
}

export interface InterviewPrepSummary {
  company_data: CompanyData;
  company_overview: string;
  recent_trends: string[];
  resume_match: string;
  jd_match: string;
  interview_talking_points: string[];
  possible_questions: string[];
  preparation_advice: string;
}

export interface InterviewPrepResponse {
  status: string;
  summary: InterviewPrepSummary;
}

export interface HealthResponse {
  status: string;
}

export interface WikipediaIngestRequest {
  session_id: string;
  pages: string[];
  company_name?: string;
}

export interface WikipediaIngestResponse {
  status: string;
  session_id: string;
  pages_ingested: number;
}

export interface PDFIngestResponse {
  status: string;
  session_id: string;
  documents_ingested: number;
  index_path: string;
}

export interface KnowledgeQueryRequest {
  session_id: string;
  query: string;
  top_k?: number;
}

export interface KnowledgeSource {
  text: string;
  source: string;
  score: number;
}

export interface KnowledgeQueryResponse {
  answer: string;
  sources: KnowledgeSource[];
}
