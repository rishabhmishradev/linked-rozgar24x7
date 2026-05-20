type EngagementEventName =
  | "page_view"
  | "ats_analyze_success"
  | "ats_fix_success"
  | "resume_improve_submit_success"
  | "linkedin_profile_fetch_success"

interface EngagementPayload {
  eventName: EngagementEventName
  pagePath: string
  routeGroup?: string
  companySlug?: string | null
  referrer?: string
  metadata?: Record<string, string | number | boolean | null | undefined>
}

const rawApiBaseUrl = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.trim()
const API_BASE_URL = rawApiBaseUrl ? rawApiBaseUrl.replace(/\/$/, "") : ""
const SESSION_STORAGE_KEY = "resume_builder_engagement_session_id"

let lastEventKey = ""
let lastEventTimestamp = 0

function buildUrl(path: string): string {
  if (!path.startsWith("/")) {
    return `${API_BASE_URL}/${path}`
  }
  return `${API_BASE_URL}${path}`
}

function nowIsoString(): string {
  return new Date().toISOString()
}

function getSessionId(): string {
  if (typeof window === "undefined") {
    return "server-render"
  }

  try {
    const existing = window.sessionStorage.getItem(SESSION_STORAGE_KEY)
    if (existing) {
      return existing
    }

    const generated =
      typeof crypto !== "undefined" && "randomUUID" in crypto
        ? crypto.randomUUID()
        : `session-${Date.now()}-${Math.random().toString(16).slice(2)}`
    window.sessionStorage.setItem(SESSION_STORAGE_KEY, generated)
    return generated
  } catch {
    return `session-${Date.now()}-${Math.random().toString(16).slice(2)}`
  }
}

function normalizeMetadata(
  metadata: Record<string, string | number | boolean | null | undefined> | undefined,
): Record<string, string | number | boolean | null> {
  if (!metadata) {
    return {}
  }

  const entries = Object.entries(metadata)
    .filter(([, value]) => value !== undefined)
    .slice(0, 12)

  return Object.fromEntries(entries) as Record<string, string | number | boolean | null>
}

function shouldSkipDuplicate(eventName: string, pagePath: string): boolean {
  const eventKey = `${eventName}:${pagePath}`
  const timestamp = Date.now()
  if (eventKey === lastEventKey && timestamp - lastEventTimestamp < 1500) {
    return true
  }

  lastEventKey = eventKey
  lastEventTimestamp = timestamp
  return false
}

export function deriveRouteGroup(pathname: string): string {
  if (!pathname || pathname === "/") {
    return "/"
  }
  if (pathname.startsWith("/improve/") && pathname !== "/improve/admin" && pathname !== "/improve/dashboard") {
    return "/improve/:companySlug"
  }
  return pathname
}

export function extractCompanySlug(pathname: string): string | null {
  if (!pathname.startsWith("/improve/")) {
    return null
  }

  const slug = pathname.split("/")[2]?.trim() || ""
  if (!slug || slug === "admin" || slug === "dashboard") {
    return null
  }
  return slug
}

export function trackEngagementEvent(payload: EngagementPayload): void {
  if (typeof window === "undefined") {
    return
  }

  const pagePath = payload.pagePath || window.location.pathname || "/"
  if (shouldSkipDuplicate(payload.eventName, pagePath)) {
    return
  }

  const requestPayload = {
    event_name: payload.eventName,
    page_path: pagePath,
    route_group: payload.routeGroup || deriveRouteGroup(pagePath),
    occurred_at: nowIsoString(),
    session_id: getSessionId(),
    company_slug: payload.companySlug ?? extractCompanySlug(pagePath),
    referrer: payload.referrer || document.referrer || "",
    metadata: normalizeMetadata(payload.metadata),
  }

  const url = buildUrl("/api/v1/analytics/engagement")
  const body = JSON.stringify(requestPayload)

  try {
    if (navigator.sendBeacon) {
      const sent = navigator.sendBeacon(url, new Blob([body], { type: "application/json" }))
      if (sent) {
        return
      }
    }
  } catch {
    // Fall through to fetch when sendBeacon is unavailable or rejects the payload.
  }

  void fetch(url, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body,
    keepalive: true,
  }).catch(() => {
    // Best-effort analytics should never interrupt user flows.
  })
}
