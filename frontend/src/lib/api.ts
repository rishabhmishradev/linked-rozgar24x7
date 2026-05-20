import { deriveRouteGroup, trackEngagementEvent } from "@/lib/engagement"

type AnalyzeMode = "jd" | "resume_only"

type AtsSeverity = "Critical" | "Major" | "Minor"

export interface AtsBreakdownItem {
  id: string
  name: string
  score: number
  total: number
  desc: string
}

export interface AtsIssueItem {
  severity: AtsSeverity
  text: string
}

export interface LlmSectionParseStatus {
  section: string
  valid: boolean
  attempts: number
  issues: string[]
  schema_mode_used: boolean
}

export interface ResumeParseDiagnostics {
  pipeline: string
  parsing_confidence: number
  completeness_score: number
  section_confidence: number
  section_confidence_detail: Record<string, number>
  llm_field_parse_status: Record<string, LlmSectionParseStatus>
}

export interface AtsAnalyzeResponse {
  ok: boolean
  submission_id?: string
  mode: AnalyzeMode
  target_role: string
  ats_score: number
  components: Record<string, unknown>
  breakdown: AtsBreakdownItem[]
  issues: AtsIssueItem[]
  raw: Record<string, unknown>
  resume_parse: ResumeParseDiagnostics
}

export interface GeneratedFileItem {
  format: "txt" | "pdf" | "docx"
  filename: string
  mime_type: string
  base64_data: string
}

export interface AtsFixResponse {
  ok: boolean
  mode: AnalyzeMode
  target_role: string
  before_score: number
  after_score: number
  before_text: string
  optimized_text: string
  latex_source: string
  files: GeneratedFileItem[]
  notes: string[]
  resume_parse: ResumeParseDiagnostics
}

export interface ParseJDAnalysis {
  skills_required: string[]
  skills_optional: string[]
  responsibilities: string[]
  seniority: string
  raw: string
  [key: string]: unknown
}

export interface ParseJDResponse {
  ok: boolean
  jd_analysis: ParseJDAnalysis
}

export interface RoleProfileJDResponse {
  ok: boolean
  role: string
  jd_text: string
}

export interface RoleProfileOption {
  value: string
  label: string
}

export interface RoleProfileListResponse {
  ok: boolean
  roles: RoleProfileOption[]
}

export interface ParseResumeResponse {
  ok: boolean
  filename: string
  resume_analysis: Record<string, unknown>
}

export interface LinkedinProfileFetchResponse {
  ok: boolean
  requested_url: string
  normalized_url: string
  profile_data: Record<string, unknown>
}

interface AnalyzeAtsInput {
  resumeFile: File
  jdText?: string
  targetRole?: string
  benchmarkRole?: string
  userUid?: string
  userName?: string
  userEmail?: string
}

interface FixAtsInput {
  resumeFile: File
  jdText?: string
  targetRole?: string
}

interface SubmitEnhancementResumeInput {
  candidateName: string
  candidateEmailAddress: string
  phoneNumber?: string
  jobRole?: string
  linkedinProfileLink?: string
  candidateUid?: string
  companySlug?: string
  aadharCardNumber?: string
  panCardNumber?: string
  passportNumber?: string
  aadharCardFile?: File | null
  panCardFile?: File | null
  tenthMarksheetFile?: File | null
  twelfthMarksheetFile?: File | null
  universityMarksheetFile?: File | null
  originSubmissionId?: string
  resumeFile: File
}

interface ImproveSubmitResponse {
  ok: boolean
  candidate_id?: string
  bucket_name?: string
  object_key?: string
  resume_link?: string
  candidate_submitted_date?: string
  linkedin_profile_status?: string
  linkedin_profile_error?: string
}

export interface ImproveSubmissionItem {
  candidate_id: string
  candidate_name: string
  candidate_email_address: string
  phone_number: string
  candidate_submitted_date: string
  resume_link: string
  bucket_name: string
  s3_key: string
  company_slug: string
  candidate_uid: string
  job_role: string
  linkedin_profile_link: string
  ats_score: number | null
  aadhar_card_no: string
  pan_card_no: string
  passport_no: string
  status: string
  resume_file_size_bytes: number
  aadhar_card_doc_link: string
  pan_card_doc_link: string
  tenth_marksheet_doc_link: string
  twelfth_marksheet_doc_link: string
  university_marksheet_doc_link: string
  linkedin_profile_status?: string
  linkedin_profile_fetched_at?: string
  linkedin_profile_error?: string
  linkedin_profile_data?: Record<string, unknown>
}

export interface ImproveSubmissionsResponse {
  candidates: ImproveSubmissionItem[]
}

export interface DashboardAuthSessionResponse {
  ok: boolean
  authenticated: boolean
  email: string | null
}

export interface CandidateDashboardStats {
  total_ats_records: number
  ats_submitted_today: number
  total_enhancement_records: number
  enhancement_resumes_submitted: number
}

export interface CandidateDashboardRow {
  candidate_key: string
  uid: string
  resume_id: string
  name: string
  email: string
  phone: string
  job_role: string
  job_description: string
  status: string
  ats_analysis_count: number
  last_score: number | null
  old_resume_name: string
  old_resume_download_id: string
  old_resume_source: string
  old_resume_candidate_id: string
  old_resume_submitted_at: string
  old_resume_submitted_date_display: string
  maximum_score: string
  enhanced_resume_name: string
  enhanced_resume_uploaded_at: string
  enhanced_resume_uploaded_date_display: string
  mail_status: string
  whatsapp_status: string
  call_by: string
  payment_status: string
  plan: string
  amount_paid: string
  resume_sent: boolean
  call_status: string
  remark?: string
}

export interface CandidateDashboardResponse {
  stats: CandidateDashboardStats
  rows: CandidateDashboardRow[]
}

export interface CandidateDashboardUpdateInput {
  resume_id: string
  uid: string
  name: string
  email: string
  phone: string
  job_role: string
  job_description: string
  maximum_score: string
  enhanced_resume_uploaded_at: string
  mail_status: string
  whatsapp_status: string
  call_by: string
  payment_status: string
  plan: string
  amount_paid: string
  resume_sent: boolean
  call_status: string
  remark?: string
}

const rawApiBaseUrl = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.trim()
const API_BASE_URL = rawApiBaseUrl ? rawApiBaseUrl.replace(/\/$/, "") : ""
const DEFAULT_API_TIMEOUT_MS = 120_000
const configuredTimeoutMs = Number(import.meta.env.VITE_API_TIMEOUT_MS ?? DEFAULT_API_TIMEOUT_MS)
const API_TIMEOUT_MS = Number.isFinite(configuredTimeoutMs) && configuredTimeoutMs > 0
  ? configuredTimeoutMs
  : DEFAULT_API_TIMEOUT_MS

function buildUrl(path: string): string {
  if (!path.startsWith("/")) {
    return `${API_BASE_URL}/${path}`
  }
  return `${API_BASE_URL}${path}`
}

async function fetchWithTimeout(url: string, init: RequestInit, timeoutMs = API_TIMEOUT_MS): Promise<Response> {
  const controller = new AbortController()
  const timeoutId = globalThis.setTimeout(() => controller.abort(), timeoutMs)

  try {
    return await fetch(url, { ...init, signal: controller.signal })
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") {
      const seconds = Math.ceil(timeoutMs / 1000)
      throw new Error(`Request timed out after ${seconds}s. Backend may be waking up, please retry.`)
    }
    throw error
  } finally {
    globalThis.clearTimeout(timeoutId)
  }
}

async function readResponseText(response: Response): Promise<string> {
  try {
    return (await response.text()).trim()
  } catch {
    return ""
  }
}

async function parseResponse<T>(response: Response): Promise<T> {
  const contentType = (response.headers.get("content-type") || "").toLowerCase()

  if (response.ok) {
    if (contentType.includes("application/json")) {
      return response.json() as Promise<T>
    }

    const bodyText = await readResponseText(response)
    const looksLikeHtml = contentType.includes("text/html") || /<!doctype html|<html/i.test(bodyText)
    if (looksLikeHtml) {
      throw new Error("Received HTML instead of JSON from API. Check VITE_API_BASE_URL or Vite /api proxy configuration.")
    }

    throw new Error(`Expected JSON response from API but received '${contentType || "unknown content type"}'.`)
  }

  let detail = `Request failed with status ${response.status}`
  if (response.status === 502) {
    detail = "Backend returned 502. Restart or redeploy the API server so the new LinkedIn fetch route is available."
  }
  if (contentType.includes("application/json")) {
    try {
      const errorData = await response.json() as { detail?: string }
      if (errorData?.detail) {
        detail = errorData.detail
      }
    } catch {
      // Keep default message when JSON parsing fails.
    }
  } else {
    const bodyText = await readResponseText(response)
    const looksLikeHtml = contentType.includes("text/html") || /<!doctype html|<html/i.test(bodyText)
    if (looksLikeHtml) {
      detail = `Request failed with status ${response.status}. Backend returned an HTML error page.`
    } else if (bodyText) {
      detail = bodyText.slice(0, 300)
    }
  }

  throw new Error(detail)
}

export async function parseJobDescription(jdText: string): Promise<ParseJDResponse> {
  const response = await fetchWithTimeout(buildUrl("/api/v1/parse/jd"), {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ jd_text: jdText }),
  })

  return parseResponse<ParseJDResponse>(response)
}

export async function fetchRoleProfileJd(role: string): Promise<RoleProfileJDResponse> {
  const query = new URLSearchParams({ role: role.trim() })
  const response = await fetchWithTimeout(buildUrl(`/api/v1/role-profile-jd?${query.toString()}`), {
    method: "GET",
  })

  return parseResponse<RoleProfileJDResponse>(response)
}

export async function fetchRoleProfiles(): Promise<RoleProfileListResponse> {
  const response = await fetchWithTimeout(buildUrl("/api/v1/role-profiles"), {
    method: "GET",
  })

  return parseResponse<RoleProfileListResponse>(response)
}

export async function parseResumeFile(resumeFile: File): Promise<ParseResumeResponse> {
  const formData = new FormData()
  formData.append("resume_file", resumeFile)

  const response = await fetchWithTimeout(buildUrl("/api/v1/parse/resume"), {
    method: "POST",
    body: formData,
  })

  return parseResponse<ParseResumeResponse>(response)
}

export async function fetchLinkedinProfile(linkedinProfileUrl: string): Promise<LinkedinProfileFetchResponse> {
  const response = await fetchWithTimeout(buildUrl("/api/v1/linkedin/profile-fetch"), {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      linkedin_profile_url: linkedinProfileUrl.trim(),
    }),
  })

  const parsed = await parseResponse<LinkedinProfileFetchResponse>(response)
  trackEngagementEvent({
    eventName: "linkedin_profile_fetch_success",
    pagePath: globalThis.location?.pathname || "/linkedin-optimizer",
    routeGroup: deriveRouteGroup(globalThis.location?.pathname || "/linkedin-optimizer"),
    metadata: {
      has_linkedin_url: Boolean(linkedinProfileUrl.trim()),
    },
  })
  return parsed
}

export async function analyzeAts(input: AnalyzeAtsInput): Promise<AtsAnalyzeResponse> {
  const formData = new FormData()
  formData.append("resume_file", input.resumeFile)

  if (input.jdText && input.jdText.trim()) {
    formData.append("job_description", input.jdText.trim())
  }
  if (input.targetRole && input.targetRole.trim()) {
    formData.append("job_role", input.targetRole.trim())
  }
  if (input.benchmarkRole && input.benchmarkRole.trim()) {
    formData.append("benchmark_role", input.benchmarkRole.trim())
  }
  if (input.userUid?.trim()) {
    formData.append("firebase_user_uid", input.userUid.trim())
  }
  if (input.userName?.trim()) {
    formData.append("firebase_user_name", input.userName.trim())
  }
  if (input.userEmail?.trim()) {
    formData.append("firebase_user_email", input.userEmail.trim())
  }

  const response = await fetchWithTimeout(buildUrl("/api/ats/analyze"), {
    method: "POST",
    body: formData,
  })

  const parsed = await parseResponse<AtsAnalyzeResponse>(response)
  trackEngagementEvent({
    eventName: "ats_analyze_success",
    pagePath: globalThis.location?.pathname || "/ats-analysis",
    routeGroup: deriveRouteGroup(globalThis.location?.pathname || "/ats-analysis"),
    metadata: {
      mode: input.jdText?.trim() ? "jd" : "resume_only",
      has_target_role: Boolean(input.targetRole?.trim()),
    },
  })
  return parsed
}

export async function fixAtsWithAi(input: FixAtsInput): Promise<AtsFixResponse> {
  const formData = new FormData()
  formData.append("resume_file", input.resumeFile)

  if (input.jdText && input.jdText.trim()) {
    formData.append("jd_text", input.jdText.trim())
  }
  if (input.targetRole && input.targetRole.trim()) {
    formData.append("target_role", input.targetRole.trim())
  }

  const response = await fetchWithTimeout(buildUrl("/api/v1/analyze/ats/fix"), {
    method: "POST",
    body: formData,
  })

  const parsed = await parseResponse<AtsFixResponse>(response)
  trackEngagementEvent({
    eventName: "ats_fix_success",
    pagePath: globalThis.location?.pathname || "/ats-analysis",
    routeGroup: deriveRouteGroup(globalThis.location?.pathname || "/ats-analysis"),
    metadata: {
      mode: input.jdText?.trim() ? "jd" : "resume_only",
      has_target_role: Boolean(input.targetRole?.trim()),
    },
  })
  return parsed
}

export async function submitEnhancementResume(input: SubmitEnhancementResumeInput): Promise<ImproveSubmitResponse> {
  const formData = new FormData()
  formData.append("candidate_name", input.candidateName.trim())
  formData.append("candidate_email_address", input.candidateEmailAddress.trim())
  formData.append("phone_number", input.phoneNumber?.trim() ?? "")
  formData.append("job_role", input.jobRole?.trim() ?? "")
  formData.append("linkedin_profile_link", input.linkedinProfileLink?.trim() ?? "")
  formData.append("candidate_uid", input.candidateUid?.trim() ?? "")
  formData.append("company_slug", input.companySlug?.trim() ?? "")
  formData.append("aadhar_card_number", input.aadharCardNumber?.trim() ?? "")
  formData.append("pan_card_number", input.panCardNumber?.trim() ?? "")
  formData.append("passport_number", input.passportNumber?.trim() ?? "")
  formData.append("origin_submission_id", input.originSubmissionId?.trim() ?? "")
  formData.append("resume_file", input.resumeFile)
  if (input.aadharCardFile) {
    formData.append("aadhar_card_file", input.aadharCardFile)
  }
  if (input.panCardFile) {
    formData.append("pan_card_file", input.panCardFile)
  }
  if (input.tenthMarksheetFile) {
    formData.append("tenth_marksheet_file", input.tenthMarksheetFile)
  }
  if (input.twelfthMarksheetFile) {
    formData.append("twelfth_marksheet_file", input.twelfthMarksheetFile)
  }
  if (input.universityMarksheetFile) {
    formData.append("university_marksheet_file", input.universityMarksheetFile)
  }

  const response = await fetchWithTimeout(buildUrl("/api/improve/submit"), {
    method: "POST",
    body: formData,
  })

  const parsed = await parseResponse<ImproveSubmitResponse>(response)
  trackEngagementEvent({
    eventName: "resume_improve_submit_success",
    pagePath: globalThis.location?.pathname || "/improve",
    routeGroup: deriveRouteGroup(globalThis.location?.pathname || "/improve"),
    metadata: {
      has_phone_number: Boolean(input.phoneNumber?.trim()),
    },
  })
  return parsed
}

export async function fetchImproveSubmissions(companySlug?: string): Promise<ImproveSubmissionsResponse> {
  const query = companySlug?.trim()
    ? `?company_slug=${encodeURIComponent(companySlug.trim())}`
    : ""
  const response = await fetchWithTimeout(buildUrl(`/api/v1/improve/submissions${query}`), {
    method: "GET",
    credentials: "include",
  })
  return parseResponse<ImproveSubmissionsResponse>(response)
}

export async function getDashboardSession(): Promise<DashboardAuthSessionResponse> {
  const response = await fetchWithTimeout(buildUrl("/api/v1/dashboard/auth/session"), {
    method: "GET",
    credentials: "include",
  })
  return parseResponse<DashboardAuthSessionResponse>(response)
}

export async function loginDashboard(email: string, password: string): Promise<DashboardAuthSessionResponse> {
  const response = await fetchWithTimeout(buildUrl("/api/v1/dashboard/auth/login"), {
    method: "POST",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ email, password }),
  })
  return parseResponse<DashboardAuthSessionResponse>(response)
}

export async function logoutDashboard(): Promise<DashboardAuthSessionResponse> {
  const response = await fetchWithTimeout(buildUrl("/api/v1/dashboard/auth/logout"), {
    method: "POST",
    credentials: "include",
  })
  return parseResponse<DashboardAuthSessionResponse>(response)
}

export async function fetchCandidateDashboard(): Promise<CandidateDashboardResponse> {
  const response = await fetchWithTimeout(buildUrl("/api/v1/candidate-dashboard"), {
    method: "GET",
    credentials: "include",
  })
  return parseResponse<CandidateDashboardResponse>(response)
}

export async function updateCandidateDashboardRow(
  candidateKey: string,
  payload: CandidateDashboardUpdateInput,
): Promise<CandidateDashboardRow> {
  const response = await fetchWithTimeout(buildUrl(`/api/v1/candidate-dashboard/${encodeURIComponent(candidateKey)}`), {
    method: "PUT",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  })
  return parseResponse<CandidateDashboardRow>(response)
}

export async function deleteCandidateDashboardRow(candidateKey: string): Promise<void> {
  const response = await fetchWithTimeout(buildUrl(`/api/v1/candidate-dashboard/${encodeURIComponent(candidateKey)}`), {
    method: "DELETE",
    credentials: "include",
  })
  await parseResponse<{ ok: boolean }>(response)
}

export async function uploadCandidateDashboardResume(
  candidateKey: string,
  resumeId: string,
  improvedResumeFile: File,
): Promise<CandidateDashboardRow> {
  const formData = new FormData()
  formData.append("resume_id", resumeId)
  formData.append("improved_resume_file", improvedResumeFile)

  const response = await fetchWithTimeout(buildUrl(`/api/v1/candidate-dashboard/${encodeURIComponent(candidateKey)}/enhanced-resume`), {
    method: "POST",
    credentials: "include",
    body: formData,
  })
  return parseResponse<CandidateDashboardRow>(response)
}

function resolveDownloadFilename(response: Response, fallback: string): string {
  const disposition = response.headers.get("content-disposition") || ""
  const match = disposition.match(/filename=\"?([^\";]+)\"?/)
  return match?.[1]?.trim() || fallback
}

async function downloadProtectedFile(url: string, fallbackName: string): Promise<void> {
  const response = await fetchWithTimeout(url, {
    method: "GET",
    credentials: "include",
  })

  if (!response.ok) {
    await parseResponse<never>(response)
  }

  const blob = await response.blob()
  const objectUrl = URL.createObjectURL(blob)
  const anchor = document.createElement("a")
  anchor.href = objectUrl
  anchor.download = resolveDownloadFilename(response, fallbackName)
  document.body.appendChild(anchor)
  anchor.click()
  anchor.remove()
  URL.revokeObjectURL(objectUrl)
}

export function buildImproveResumeUrl(
  candidateId: string,
  options?: {
    companySlug?: string
    inline?: boolean
    documentKey?: "resume" | "aadhar_card" | "pan_card" | "tenth-marksheet" | "twelfth-marksheet" | "university-marksheet"
  },
): string {
  const params = new URLSearchParams({ candidate_id: candidateId })
  if (options?.companySlug?.trim()) {
    params.set("company_slug", options.companySlug.trim())
  }
  if (options?.documentKey?.trim()) {
    params.set("document_key", options.documentKey.trim())
  }
  if (options?.inline) {
    params.set("inline", "true")
  }
  return buildUrl(`/api/v1/improve/download?${params.toString()}`)
}

export async function downloadEnhancementResume(
  candidateId: string,
  fallbackName: string,
  options?: { companySlug?: string },
): Promise<void> {
  const url = buildImproveResumeUrl(candidateId, options)
  await downloadProtectedFile(url, fallbackName)
}

export async function downloadAtsResume(submissionId: string, fallbackName: string): Promise<void> {
  const url = buildUrl(`/api/v1/ats/download?submission_id=${encodeURIComponent(submissionId)}`)
  await downloadProtectedFile(url, fallbackName)
}

export async function downloadImprovedResume(candidateKey: string, fallbackName: string): Promise<void> {
  const url = buildUrl(`/api/v1/candidate-dashboard/${encodeURIComponent(candidateKey)}/enhanced-resume`)
  await downloadProtectedFile(url, fallbackName)
}
