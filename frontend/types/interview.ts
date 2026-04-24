export interface InterviewPrepRequest {
  resume_text: string;
  job_description: string;
  company_name: string;
}

export interface InterviewPrepSummary {
  candidate_profile_summary: string;
  role_summary: string;
  company_summary: string;
  company_recent_trends: string[];
  resume_role_fit: string;
  likely_interview_questions: string[];
  strong_talking_points: string[];
  risk_areas_or_gaps: string[];
  recommended_answer_strategy: string;
  final_interview_brief: string;
}

export interface InterviewPrepResponse {
  status: string;
  summary: InterviewPrepSummary;
}

export interface HealthResponse {
  status: string;
}
