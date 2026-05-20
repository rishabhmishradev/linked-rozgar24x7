import { type CSSProperties, useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import {
  ArrowUpDown,
  ArrowUp,
  ArrowDown,
  CalendarDays,
  CheckSquare,
  ChevronLeft,
  ChevronRight,
  Download,
  Eye,
  Loader2,
  Lock,
  LogOut,
  Search,
  Trash2,
  Upload,
  X,
} from "lucide-react";
import SEO from "@/components/SEO";
import {
  type CandidateDashboardResponse,
  type CandidateDashboardRow,
  downloadAtsResume,
  deleteCandidateDashboardRow,
  downloadEnhancementResume,
  downloadImprovedResume,
  fetchCandidateDashboard,
  getDashboardSession,
  loginDashboard,
  logoutDashboard,
  updateCandidateDashboardRow,
  uploadCandidateDashboardResume,
} from "../../lib/api";

// ─── Constants ───────────────────────────────────────────────────────────────

const emptyCell = "-";

const cellCls =
  "px-2 py-3 border-b border-r border-slate-100 last:border-r-0 whitespace-nowrap align-middle text-xs leading-relaxed text-slate-700";

  const inputCls =
    "w-full rounded-lg border border-transparent bg-transparent px-2 py-2 text-xs text-slate-700 outline-none transition hover:border-slate-300 focus:border-indigo-400 focus:bg-white focus:ring-2 focus:ring-indigo-100 placeholder:text-slate-300";

const defaultStats: CandidateDashboardResponse["stats"] = {
  total_ats_records: 0,
  ats_submitted_today: 0,
  total_enhancement_records: 0,
  enhancement_resumes_submitted: 0,
};
const REMARK_SAVE_DEBOUNCE_MS = 1000;

// ─── Types ───────────────────────────────────────────────────────────────────

type SortDirection = "asc" | "desc" | null;
type SortKey = keyof CandidateDashboardRow | null;
type StickyStyle = CSSProperties & { "--sticky-bg-base": string };
type FrozenColumnLabel = "Name" | "Mob No.";
type ColumnConfig = { label: string; key: SortKey; frozen?: boolean; minW: string; flexible?: boolean };

// ─── Helpers ─────────────────────────────────────────────────────────────────

function isLocalDashboardBypass(): boolean {
  return false;
}

function isDateWithinRange(value: string, startDate: string, endDate: string): boolean {
  if (!value) return !startDate && !endDate;
  const target = value.slice(0, 10);
  if (startDate && target < startDate) return false;
  if (endDate && target > endDate) return false;
  return true;
}

function truncateWords(text: string, wordCount = 7): { truncated: string; isTruncated: boolean } {
  if (!text || text === emptyCell) return { truncated: text, isTruncated: false };
  const words = text.trim().split(/\s+/);
  if (words.length <= wordCount) return { truncated: text, isTruncated: false };
  return { truncated: words.slice(0, wordCount).join(" ") + "…", isTruncated: true };
}

function prettifyJobDescriptionKey(key: string): string {
  return key
    .replace(/[_-]+/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

function indentBlock(text: string, spaces = 2): string {
  const prefix = " ".repeat(spaces);
  return text
    .split("\n")
    .map((line) => (line ? `${prefix}${line}` : line))
    .join("\n");
}

function formatStructuredJobDescription(value: unknown): string {
  if (value == null) return "";

  if (Array.isArray(value)) {
    return value
      .map((item) => {
        if (item && typeof item === "object") {
          return `- ${indentBlock(formatStructuredJobDescription(item)).trimStart()}`;
        }
        return `- ${String(item ?? "").trim()}`;
      })
      .join("\n");
  }

  if (typeof value === "object") {
    return Object.entries(value as Record<string, unknown>)
      .map(([key, nestedValue]) => {
        const label = prettifyJobDescriptionKey(key);
        if (Array.isArray(nestedValue) || (nestedValue && typeof nestedValue === "object")) {
          return `${label}\n${indentBlock(formatStructuredJobDescription(nestedValue))}`;
        }
        return `${label}: ${String(nestedValue ?? "").trim()}`;
      })
      .join("\n\n");
  }

  return String(value).trim();
}

function normalizePlainJobDescription(text: string): string {
  return text
    .replace(/\r\n/g, "\n")
    .replace(/\r/g, "\n")
    .replace(/[ \t]{2,}/g, " ")
    .replace(
      /\b(Role Description|Responsibilities|Required Qualifications|Desired Qualifications|Requirements|Skills|Benefits|About the Role|About You|Qualifications|Experience|Location|Compensation)\b\s*:?\s*/gi,
      "\n\n$1\n",
    )
    .replace(/\. (?=[A-Z][a-z])/g, ".\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

function formatJobDescription(text: string): string {
  if (!text || text === emptyCell) return text;
  const trimmed = text.trim();
  const parseCandidates = [trimmed];

  if (!trimmed.startsWith("{") && !trimmed.startsWith("[") && trimmed.includes('":')) {
    parseCandidates.push(`{${trimmed}}`);
  }

  for (const candidate of parseCandidates) {
    try {
      const parsed = JSON.parse(candidate);
      const formatted = formatStructuredJobDescription(parsed).trim();
      if (formatted) return formatted;
    } catch {
      // Fall back to plain-text normalization below.
    }
  }

  return normalizePlainJobDescription(trimmed);
}

function sortRows(rows: CandidateDashboardRow[], key: SortKey, direction: SortDirection) {
  if (!key || !direction) return rows;
  return [...rows].sort((a, b) => {
    const av = (a[key] as string | number) ?? "";
    const bv = (b[key] as string | number) ?? "";
    const cmp = String(av).localeCompare(String(bv), undefined, { numeric: true });
    return direction === "asc" ? cmp : -cmp;
  });
}

function csvEscape(value: unknown): string {
  const text = String(value ?? "");
  if (/[",\n]/.test(text)) {
    return `"${text.replace(/"/g, '""')}"`;
  }
  return text;
}

function parseDateInput(value: string): Date | null {
  if (!value) return null;
  const [year, month, day] = value.split("-").map(Number);
  if (!year || !month || !day) return null;
  return new Date(year, month - 1, day);
}

function formatDateInput(date: Date): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function formatDateDisplay(value: string): string {
  if (!value) return "dd-mm-yyyy";
  const [year, month, day] = value.split("-");
  if (!year || !month || !day) return "dd-mm-yyyy";
  return `${day}-${month}-${year}`;
}

function toDateInputValue(value: string): string {
  return value ? value.slice(0, 10) : "";
}

// ─── Sub-components ──────────────────────────────────────────────────────────

function StatCard({ label, value, accent }: { label: string; value: number; accent?: string }) {
  return (
      <div className="relative overflow-hidden rounded-2xl border border-slate-200/80 bg-white/90 p-5 shadow-[0_10px_30px_rgba(15,23,42,0.06)] transition hover:-translate-y-0.5 hover:border-slate-300 hover:shadow-[0_16px_40px_rgba(15,23,42,0.08)]">
        <p className="text-[11px] font-bold uppercase tracking-[0.2em] text-slate-400">{label}</p>
      <p className="mt-3 text-[2.2rem] font-bold tracking-tight text-slate-900">{value}</p>
      </div>
  );
}

function SortIcon({ direction }: { direction: SortDirection }) {
  if (direction === "asc") return <ArrowUp className="ml-1 inline h-3 w-3 text-indigo-500" />;
  if (direction === "desc") return <ArrowDown className="ml-1 inline h-3 w-3 text-indigo-500" />;
  return <ArrowUpDown className="ml-1 inline h-3 w-3 text-slate-300 group-hover:text-slate-400" />;
}

function DescriptionCell({ text }: { text: string }) {
  const [open, setOpen] = useState(false);
  const [panelStyle, setPanelStyle] = useState<CSSProperties | null>(null);
  const triggerRef = useRef<HTMLButtonElement | null>(null);
  const formattedText = formatJobDescription(text);
  const previewText = formattedText.replace(/\s+/g, " ").trim();
  const { truncated, isTruncated } = truncateWords(previewText, 7);
  if (!text || text === emptyCell) return <span className="text-slate-400">{emptyCell}</span>;

  const openPanel = () => {
    const viewportPadding = 16;
    const panelWidth = Math.min(680, window.innerWidth - viewportPadding * 2);

    setPanelStyle({
      position: "fixed",
      top: "50%",
      left: "50%",
      width: panelWidth,
      maxHeight: "72vh",
      transform: "translate(-50%, -50%)",
    });

    setOpen(true);
  };

  return (
    <div className="min-w-0">
      <span className="text-slate-700">{truncated}</span>
      {isTruncated && (
        <>
          <button
            ref={triggerRef}
            className="ml-1.5 inline-flex items-center gap-0.5 rounded-md bg-indigo-50 px-1.5 py-0.5 text-[10px] font-semibold text-indigo-600 transition hover:bg-indigo-100"
            onClick={openPanel}
          >
            <Eye className="h-2.5 w-2.5" />
            View
          </button>
          {open && createPortal(
            <div className="fixed inset-0 z-[100] bg-black/40" onClick={() => setOpen(false)}>
              <div
                className="absolute overflow-y-auto rounded-2xl bg-white p-8 shadow-2xl"
                style={panelStyle ?? undefined}
                onClick={(e) => e.stopPropagation()}
              >
                <button
                  className="absolute right-4 top-4 rounded-full p-1 text-slate-400 transition hover:bg-slate-100 hover:text-slate-600"
                  onClick={() => setOpen(false)}
                >
                  <X className="h-5 w-5" />
                </button>
                <h3 className="mb-4 text-sm font-bold uppercase tracking-widest text-slate-400">Job Description</h3>
                <p className="whitespace-pre-wrap break-words text-sm leading-relaxed text-slate-700">{formattedText}</p>
              </div>
            </div>,
            document.body
          )}
        </>
      )}
    </div>
  );
}

function DatePickerPopover({
  value,
  onChange,
  visibleMonth,
  onMonthChange,
}: {
  value: string;
  onChange: (value: string) => void;
  visibleMonth: Date;
  onMonthChange: (date: Date) => void;
}) {
  const selectedDate = parseDateInput(value);
  const monthStart = new Date(visibleMonth.getFullYear(), visibleMonth.getMonth(), 1);
  const monthLabel = monthStart.toLocaleString("en-US", { month: "long", year: "numeric" });
  const firstWeekDay = (monthStart.getDay() + 6) % 7;
  const gridStart = new Date(monthStart);
  gridStart.setDate(monthStart.getDate() - firstWeekDay);
  const days = Array.from({ length: 42 }, (_, index) => {
    const date = new Date(gridStart);
    date.setDate(gridStart.getDate() + index);
    return date;
  });
  const weekDays = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"];

  return (
    <div className="absolute left-0 top-full z-[90] mt-3 w-[28rem] rounded-2xl border border-slate-200 bg-white p-5 shadow-[0_24px_60px_rgba(15,23,42,0.18)]">
      <div className="mb-4 flex items-center justify-between">
        <button
          type="button"
          className="flex h-11 w-11 items-center justify-center rounded-xl border border-slate-200 text-slate-500 transition hover:bg-slate-50 hover:text-slate-700"
          onClick={() => onMonthChange(new Date(visibleMonth.getFullYear(), visibleMonth.getMonth() - 1, 1))}
        >
          <ChevronLeft className="h-5 w-5" />
        </button>
        <div className="text-xl font-semibold text-slate-800">{monthLabel}</div>
        <button
          type="button"
          className="flex h-11 w-11 items-center justify-center rounded-xl border border-slate-200 text-slate-500 transition hover:bg-slate-50 hover:text-slate-700"
          onClick={() => onMonthChange(new Date(visibleMonth.getFullYear(), visibleMonth.getMonth() + 1, 1))}
        >
          <ChevronRight className="h-5 w-5" />
        </button>
      </div>

      <div className="grid grid-cols-7 gap-2 text-center">
        {weekDays.map((day) => (
          <div key={day} className="pb-2 text-sm font-bold uppercase tracking-wide text-slate-400">
            {day}
          </div>
        ))}
        {days.map((day) => {
          const isCurrentMonth = day.getMonth() === visibleMonth.getMonth();
          const isSelected =
            selectedDate &&
            selectedDate.getFullYear() === day.getFullYear() &&
            selectedDate.getMonth() === day.getMonth() &&
            selectedDate.getDate() === day.getDate();

          return (
            <button
              key={day.toISOString()}
              type="button"
              className={`flex h-12 w-12 items-center justify-center rounded-xl text-lg font-medium transition ${
                isSelected
                  ? "bg-indigo-600 text-white shadow-sm"
                  : isCurrentMonth
                    ? "text-slate-700 hover:bg-indigo-50 hover:text-indigo-700"
                    : "text-slate-300 hover:bg-slate-50"
              }`}
              onClick={() => onChange(formatDateInput(day))}
            >
              {day.getDate()}
            </button>
          );
        })}
      </div>

      <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-4">
        <button
          type="button"
          className="text-sm font-semibold text-slate-400 transition hover:text-slate-600"
          onClick={() => onChange("")}
        >
          Clear
        </button>
        <button
          type="button"
          className="text-sm font-semibold text-indigo-600 transition hover:text-indigo-700"
          onClick={() => onChange(formatDateInput(new Date()))}
        >
          Today
        </button>
      </div>
    </div>
  );
}

// ─── Main Component ───────────────────────────────────────────────────────────

export default function Dashboard() {
  const localBypass = isLocalDashboardBypass();
  const uploadRefs = useRef<Record<string, HTMLInputElement | null>>({});
  const startDatePickerRef = useRef<HTMLDivElement>(null);
  const endDatePickerRef = useRef<HTMLDivElement>(null);

  // Auth
  const [authChecked, setAuthChecked] = useState(localBypass);
  const [authenticated, setAuthenticated] = useState(localBypass);
  const [authEmail, setAuthEmail] = useState(localBypass ? "Local Dashboard Access" : "");
  const [loginEmail, setLoginEmail] = useState("");
  const [loginPassword, setLoginPassword] = useState("");
  const [loginError, setLoginError] = useState("");
  const [loggingIn, setLoggingIn] = useState(false);

  // Data
  const [stats, setStats] = useState(defaultStats);
  const [rows, setRows] = useState<CandidateDashboardRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [savingKey, setSavingKey] = useState("");
  const [uploadingKey, setUploadingKey] = useState("");
  const rowsRef = useRef<CandidateDashboardRow[]>([]);
  const rowSaveTimeoutsRef = useRef<Record<string, number>>({});

  // Filters & search
  const [search, setSearch] = useState("");
  const [filterStartDate, setFilterStartDate] = useState("");
  const [filterEndDate, setFilterEndDate] = useState("");
  const [dateFilterColumn, setDateFilterColumn] = useState<"old_resume_submitted_at" | "enhanced_resume_uploaded_date_display">("old_resume_submitted_at");
  const [activeDatePicker, setActiveDatePicker] = useState<"start" | "end" | null>(null);
  const [visibleMonth, setVisibleMonth] = useState(() => new Date());

  // Column visibility: label → visible
  const [visibleColumns, setVisibleColumns] = useState<Set<string>>(new Set([
    "Select", "UID", "Resume ID", "Name", "Mob No.", "Job Role", "Email ID", "Job Description",
    "User Status", "ATS Analysis Count", "Last Score", "Last Resume Submitted", "Last Resume Date",
    "Max Score", "Enhanced Resume", "Enhancement Date", "Mail", "WhatsApp",
    "Call By", "Payment", "Plan", "Amount Paid", "Resume Sent", "Call Stage", "Remark", "Actions"
  ]));
  const [colFilterOpen, setColFilterOpen] = useState(false);
  const colFilterRef = useRef<HTMLDivElement>(null);
  const [isScrolled, setIsScrolled] = useState(false);

  // Close col filter on outside click
  useEffect(() => {
    if (!colFilterOpen) return;
    const handler = (e: MouseEvent) => {
      if (colFilterRef.current && !colFilterRef.current.contains(e.target as Node)) {
        setColFilterOpen(false);
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, [colFilterOpen]);

  useEffect(() => {
    if (!activeDatePicker) return;
    const handler = (event: MouseEvent) => {
      const target = event.target as Node;
      const activeRef = activeDatePicker === "start" ? startDatePickerRef.current : endDatePickerRef.current;
      if (activeRef && !activeRef.contains(target)) {
        setActiveDatePicker(null);
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, [activeDatePicker]);

  // Sort
  const [sortKey, setSortKey] = useState<SortKey>(null);
  const [sortDir, setSortDir] = useState<SortDirection>(null);

  // Row selection
  const [selectedKeys, setSelectedKeys] = useState<Set<string>>(new Set());
  const [hoveredRowKey, setHoveredRowKey] = useState("");
  const [deleteConfirmation, setDeleteConfirmation] = useState<{ isOpen: boolean; type: "single" | "bulk" | null; candidateKey?: string }>({ isOpen: false, type: null });

  useEffect(() => {
    const preventZoomKey = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && ["-", "_", "0"].includes(event.key)) {
        event.preventDefault();
      }
    };

    const preventZoomWheel = (event: WheelEvent) => {
      if (event.ctrlKey && event.deltaY > 0) {
        event.preventDefault();
      }
    };

    window.addEventListener("keydown", preventZoomKey, { passive: false });
    window.addEventListener("wheel", preventZoomWheel, { passive: false });

    return () => {
      window.removeEventListener("keydown", preventZoomKey);
      window.removeEventListener("wheel", preventZoomWheel);
    };
  }, []);

  useEffect(() => {
    const html = document.documentElement;
    const body = document.body;
    const prevHtmlOverflowX = html.style.overflowX;
    const prevBodyOverflowX = body.style.overflowX;
    const prevHtmlWidth = html.style.width;
    const prevBodyWidth = body.style.width;

    html.style.overflowX = "hidden";
    body.style.overflowX = "hidden";
    html.style.width = "100%";
    body.style.width = "100%";

    return () => {
      html.style.overflowX = prevHtmlOverflowX;
      body.style.overflowX = prevBodyOverflowX;
      html.style.width = prevHtmlWidth;
      body.style.width = prevBodyWidth;
    };
  }, []);

  // ── Session check ──────────────────────────────────────────────────────────

  useEffect(() => {
    if (localBypass) return;
    let active = true;
    void (async () => {
      try {
        const session = await getDashboardSession();
        if (!active) return;
        setAuthenticated(session.authenticated);
        setAuthEmail(session.email || "");
      } catch {
        if (!active) return;
        setAuthenticated(false);
      } finally {
        if (active) setAuthChecked(true);
      }
    })();
    return () => { active = false; };
  }, [localBypass]);

  // ── Data fetch ─────────────────────────────────────────────────────────────

  useEffect(() => {
    if (!authenticated) { setLoading(false); return; }
    let active = true;
    setLoading(true);
    setLoadError("");
    void (async () => {
      try {
        const payload = await fetchCandidateDashboard();
        if (!active) return;
        setStats(payload.stats);
        setRows(payload.rows);
      } catch (error) {
        if (!active) return;
        setLoadError(error instanceof Error ? error.message : "Unable to load candidate dashboard.");
      } finally {
        if (active) setLoading(false);
      }
    })();
    return () => { active = false; };
  }, [authenticated]);

  useEffect(() => {
    rowsRef.current = rows;
  }, [rows]);

  useEffect(() => {
    return () => {
      Object.values(rowSaveTimeoutsRef.current).forEach((timeoutId) => {
        window.clearTimeout(timeoutId);
      });
      rowSaveTimeoutsRef.current = {};
    };
  }, []);

  // ── Derived data ───────────────────────────────────────────────────────────

  const filteredRows = sortRows(
    rows.filter((row) => {
      const query = search.trim().toLowerCase();
      const matchesQuery =
        !query ||
        [row.uid, row.resume_id, row.name, row.email, row.phone, row.job_role, row.job_description].some(
          (v) => v?.toLowerCase().includes(query)
        );
      const dateVal = dateFilterColumn === "enhanced_resume_uploaded_date_display"
        ? (row.enhanced_resume_uploaded_date_display || "")
        : row.old_resume_submitted_at;
      return matchesQuery && isDateWithinRange(dateVal, filterStartDate, filterEndDate);
    }),
    sortKey,
    sortDir
  );

  // ── Helpers ────────────────────────────────────────────────────────────────

  const mergeRow = (candidateKey: string, patch: Partial<CandidateDashboardRow>): CandidateDashboardRow | null => {
    const currentRow = rows.find((r) => r.candidate_key === candidateKey);
    if (!currentRow) return null;
    const nextRow = { ...currentRow, ...patch };
    setRows((prev) => prev.map((r) => (r.candidate_key === candidateKey ? nextRow : r)));
    return nextRow;
  };

  const refreshDashboard = async () => {
    const payload = await fetchCandidateDashboard();
    setStats(payload.stats);
    setRows(payload.rows);
  };

  const persistRow = async (row: CandidateDashboardRow) => {
    setSavingKey(row.candidate_key);
    setLoadError("");
    try {
      await updateCandidateDashboardRow(row.candidate_key, {
        resume_id: row.resume_id,
        uid: row.uid,
        name: row.name,
        email: row.email,
        phone: row.phone,
        job_role: row.job_role,
        job_description: row.job_description,
        maximum_score: row.maximum_score,
        enhanced_resume_uploaded_at: row.enhanced_resume_uploaded_at,
        mail_status: row.mail_status,
        whatsapp_status: row.whatsapp_status,
        call_by: row.call_by,
        payment_status: row.payment_status,
        plan: row.plan,
        amount_paid: row.amount_paid,
        resume_sent: row.resume_sent,
        call_status: row.call_status,
        remark: row.remark,
      });
      await refreshDashboard();
    } catch (error) {
      setLoadError(error instanceof Error ? error.message : "Unable to save dashboard changes.");
    } finally {
      setSavingKey("");
    }
  };

  const handleInstantUpdate = async (candidateKey: string, patch: Partial<CandidateDashboardRow>) => {
    const nextRow = mergeRow(candidateKey, patch);
    if (nextRow) await persistRow(nextRow);
  };

  const flushRowSave = async (candidateKey: string) => {
    const timeoutId = rowSaveTimeoutsRef.current[candidateKey];
    if (timeoutId) {
      window.clearTimeout(timeoutId);
      delete rowSaveTimeoutsRef.current[candidateKey];
    }
    const latestRow = rowsRef.current.find((row) => row.candidate_key === candidateKey);
    if (latestRow) {
      await persistRow(latestRow);
    }
  };

  const scheduleRowSave = (candidateKey: string, patch: Partial<CandidateDashboardRow>) => {
    mergeRow(candidateKey, patch);
    const existingTimeoutId = rowSaveTimeoutsRef.current[candidateKey];
    if (existingTimeoutId) {
      window.clearTimeout(existingTimeoutId);
    }
    rowSaveTimeoutsRef.current[candidateKey] = window.setTimeout(() => {
      delete rowSaveTimeoutsRef.current[candidateKey];
      const latestRow = rowsRef.current.find((row) => row.candidate_key === candidateKey);
      if (latestRow) {
        void persistRow(latestRow);
      }
    }, REMARK_SAVE_DEBOUNCE_MS);
  };

  const handleEnhancedUpload = async (row: CandidateDashboardRow, file: File | null) => {
    if (!file) return;
    setUploadingKey(row.candidate_key);
    setLoadError("");
    try {
      await uploadCandidateDashboardResume(row.candidate_key, row.resume_id, file);
      await refreshDashboard();
    } catch (error) {
      setLoadError(error instanceof Error ? error.message : "Unable to upload improved resume.");
    } finally {
      setUploadingKey("");
      const input = uploadRefs.current[row.candidate_key];
      if (input) input.value = "";
    }
  };

  const handleLastResumeDownload = async (row: CandidateDashboardRow) => {
    const fallbackName = row.old_resume_name || "resume.pdf";
    const downloadId = row.old_resume_download_id || row.old_resume_candidate_id;
    if (!downloadId) return;
    if (row.old_resume_source === "ats") { await downloadAtsResume(downloadId, fallbackName); return; }
    await downloadEnhancementResume(downloadId, fallbackName);
  };

  const handleLogin = async () => {
    setLoggingIn(true);
    setLoginError("");
    try {


      const session = await loginDashboard(loginEmail, loginPassword);
      setAuthenticated(session.authenticated);
      setAuthEmail(session.email || "");
    } catch (error) {
      setLoginError(error instanceof Error ? error.message : "Unable to log in right now.");
    } finally {
      setLoggingIn(false);
    }
  };

  const handleLogout = async () => {
    try {
      if (!localBypass) {
        await logoutDashboard();
      }
    } finally {
      setAuthenticated(false);
      setAuthEmail("");
      setRows([]);
      setStats(defaultStats);
    }
  };

  // Sort toggle
  const handleSort = (key: SortKey) => {
    if (sortKey !== key) { setSortKey(key); setSortDir("asc"); return; }
    if (sortDir === "asc") { setSortDir("desc"); return; }
    setSortKey(null); setSortDir(null);
  };

  // Selection
  const toggleSelect = (key: string) => {
    setSelectedKeys((prev) => {
      const next = new Set(prev);
      next.has(key) ? next.delete(key) : next.add(key);
      return next;
    });
  };

  const toggleSelectAll = () => {
    if (selectedKeys.size === filteredRows.length) {
      setSelectedKeys(new Set());
    } else {
      setSelectedKeys(new Set(filteredRows.map((r) => r.candidate_key)));
    }
  };

  const handleDeleteSelected = () => {
    if (selectedKeys.size === 0) return;
    setDeleteConfirmation({ isOpen: true, type: "bulk" });
  };

  const executeDelete = () => {
    if (deleteConfirmation.type === "bulk") {
      void (async () => {
        setSavingKey("__bulk_delete__");
        setLoadError("");
        try {
          for (const candidateKey of selectedKeys) {
            await deleteCandidateDashboardRow(candidateKey);
          }
          setSelectedKeys(new Set());
          await refreshDashboard();
        } catch (error) {
          setLoadError(error instanceof Error ? error.message : "Unable to delete selected rows.");
        } finally {
          setSavingKey("");
          setDeleteConfirmation({ isOpen: false, type: null });
        }
      })();
    } else if (deleteConfirmation.type === "single" && deleteConfirmation.candidateKey) {
      void (async () => {
        setSavingKey(deleteConfirmation.candidateKey!);
        setLoadError("");
        try {
          await deleteCandidateDashboardRow(deleteConfirmation.candidateKey!);
          setSelectedKeys((prev) => {
            const next = new Set(prev);
            next.delete(deleteConfirmation.candidateKey!);
            return next;
          });
          await refreshDashboard();
        } catch (error) {
          setLoadError(error instanceof Error ? error.message : "Unable to delete candidate row.");
        } finally {
          setSavingKey("");
          setDeleteConfirmation({ isOpen: false, type: null });
        }
      })();
    }
  };

  const handleExportCsv = () => {
    const exportableHeaders = headers.filter((header) =>
      visibleColumns.has(header.label) && !["Select", "Actions"].includes(header.label)
    );

    const headerLine = exportableHeaders.map((header) => csvEscape(header.label)).join(",");
    const bodyLines = filteredRows.map((row) => {
      const values = exportableHeaders.map((header) => {
        switch (header.label) {
          case "UID":
            return row.uid || emptyCell;
          case "Resume ID":
            return row.resume_id || emptyCell;
          case "Name":
            return row.name || emptyCell;
          case "Mob No.":
            return row.phone || emptyCell;
          case "Email ID":
            return row.email || emptyCell;
          case "Job Role":
            return row.job_role || emptyCell;
          case "Job Description":
            return row.job_description || emptyCell;
          case "User Status":
            return row.status || "ATS Checking";
          case "ATS Analysis Count":
            return row.ats_analysis_count ?? 0;
          case "Last Score":
            return row.last_score ?? emptyCell;
          case "Last Resume Submitted":
            return row.old_resume_name || emptyCell;
          case "Last Resume Date":
            return row.old_resume_submitted_date_display || emptyCell;
          case "Max Score":
            return row.maximum_score || emptyCell;
          case "Enhanced Resume":
            return row.enhanced_resume_name || emptyCell;
          case "Enhancement Date":
            return row.enhanced_resume_uploaded_date_display || emptyCell;
          case "Mail":
            return row.mail_status || emptyCell;
          case "WhatsApp":
            return row.whatsapp_status || emptyCell;
          case "Call By":
            return row.call_by || emptyCell;
          case "Payment":
            return row.payment_status || emptyCell;
          case "Plan":
            return row.plan || emptyCell;
          case "Amount Paid":
            return row.amount_paid || emptyCell;
          case "Resume Sent":
            return row.resume_sent ? "Yes" : "No";
          case "Call Stage":
            return row.call_status || emptyCell;
          case "Remark":
            return row.remark || emptyCell;
          default:
            return emptyCell;
        }
      });

      return values.map(csvEscape).join(",");
    });

    const csvContent = [headerLine, ...bodyLines].join("\n");
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    const stamp = new Date().toISOString().slice(0, 10);
    link.href = url;
    link.download = `candidate-dashboard-${stamp}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  };

  // Column visibility helper
  const showCol = (label: string) => visibleColumns.has(label);

  const openDatePicker = (type: "start" | "end") => {
    const currentValue = type === "start" ? filterStartDate : filterEndDate;
    setVisibleMonth(parseDateInput(currentValue) ?? new Date());
    setActiveDatePicker(type);
  };

  const handleDateSelect = (type: "start" | "end", value: string) => {
    if (type === "start") {
      setFilterStartDate(value);
    } else {
      setFilterEndDate(value);
    }
    if (value) {
      const selected = parseDateInput(value);
      if (selected) {
        setVisibleMonth(selected);
      }
    }
    setActiveDatePicker(null);
  };

  // ── Column headers ─────────────────────────────────────────────────────────

  const headers: ColumnConfig[] = [
    { label: "Select",       key: null,                                                          minW: "48px"  },
    { label: "UID",          key: "uid",                                                         minW: "160px", flexible: true },
    { label: "Resume ID",    key: "resume_id",                                                   minW: "170px", flexible: true },
    { label: "Name",         key: "name",          frozen: true,                                 minW: "220px", flexible: true },
    { label: "Mob No.",      key: "phone",         frozen: true,                                 minW: "170px" },
    { label: "Job Role",     key: "job_role",                                                    minW: "190px" },
    { label: "Email ID",     key: "email",                                                       minW: "300px", flexible: true },
    { label: "Job Description", key: "job_description",                                          minW: "300px", flexible: true },
    { label: "User Status",  key: "status",                                                      minW: "220px" },
    { label: "ATS Analysis Count", key: "ats_analysis_count",                                   minW: "240px" },
    { label: "Last Score",   key: "last_score",                                                  minW: "160px" },
    { label: "Last Resume Submitted", key: "old_resume_name",                                   minW: "280px" },
    { label: "Last Resume Date", key: "old_resume_submitted_at",                                minW: "210px" },
    { label: "Max Score",    key: "maximum_score",                                               minW: "160px" },
    { label: "Enhanced Resume", key: "enhanced_resume_name",                                    minW: "250px" },
    { label: "Enhancement Date", key: "enhanced_resume_uploaded_date_display",                  minW: "220px" },
    { label: "Mail",         key: "mail_status",                                                 minW: "160px" },
    { label: "WhatsApp",     key: "whatsapp_status",                                             minW: "170px" },
    { label: "Call By",      key: "call_by",                                                     minW: "170px" },
    { label: "Payment",      key: "payment_status",                                              minW: "170px" },
    { label: "Plan",         key: "plan",                                                        minW: "150px", flexible: true },
    { label: "Amount Paid",  key: "amount_paid",                                                 minW: "190px" },
    { label: "Resume Sent",  key: "resume_sent",                                                 minW: "170px" },
    { label: "Call Stage",   key: "call_status",                                                 minW: "220px" },
    { label: "Remark",       key: "remark",                                                      minW: "250px" },
    { label: "Actions",      key: null,                                                          minW: "80px" },
  ];

  // Frozen columns stay together as one left-side sticky block.
  // This avoids gaps/overlap because sticky columns must be contiguous from the left.

  // ── Sticky column positioning ──────────────────────────────────────────────
  // Fixed sticky anchors for the left frozen block
  const getColumnConfig = (label: string) => headers.find((header) => header.label === label);
  const getColumnWidth = (label: string) =>
    Number.parseInt(getColumnConfig(label)?.minW.replace("px", "") ?? "0", 10);
  const getColumnSizingStyle = (label: string): CSSProperties => {
    const header = getColumnConfig(label);
    if (!header) return {};
    if (header.flexible) {
      return {
        minWidth: header.minW,
      };
    }
    return {
      width: header.minW,
      minWidth: header.minW,
      maxWidth: header.minW,
    };
  };

  const selectColumnWidth = getColumnWidth("Select");
  const nameHeaderCellRef = useRef<HTMLTableCellElement | null>(null);
  const [measuredNameColumnWidth, setMeasuredNameColumnWidth] = useState(getColumnWidth("Name"));
  const nameColumnWidth = showCol("Name") ? measuredNameColumnWidth : 0;
  const frozenColumnOrder: FrozenColumnLabel[] = ["Name", "Mob No."];
  const frozenColumnSet = new Set<FrozenColumnLabel>(frozenColumnOrder);
  const frozenColumnLeft: Record<FrozenColumnLabel, number> = {
    Name:      selectColumnWidth,
    "Mob No.": selectColumnWidth + nameColumnWidth,
  };
  const stickyBodyBgFallback = "#ffffff";
  const stickyHeadBg = "#f8f9ff";
  const getFrozenColumnZIndex = (label: FrozenColumnLabel, base: number) =>
    base + (frozenColumnOrder.length - frozenColumnOrder.indexOf(label));
  const getStickyColumnStyle = (
    label: string,
    left: number,
    zIndex: number,
    baseBackground = stickyBodyBgFallback,
  ): StickyStyle => ({
    ...getColumnSizingStyle(label),
    left,
    zIndex,
    background: baseBackground,
    "--sticky-bg-base": baseBackground,
  });

  useEffect(() => {
    const node = nameHeaderCellRef.current;
    if (!showCol("Name")) {
      setMeasuredNameColumnWidth(0);
      return;
    }
    if (!node) {
      setMeasuredNameColumnWidth(getColumnWidth("Name"));
      return;
    }

    const updateWidth = () => {
      const nextWidth = Math.max(getColumnWidth("Name"), Math.round(node.getBoundingClientRect().width));
      setMeasuredNameColumnWidth(nextWidth);
    };

    updateWidth();
    if (typeof ResizeObserver === "undefined") {
      return;
    }

    const observer = new ResizeObserver(() => updateWidth());
    observer.observe(node);
    return () => observer.disconnect();
  }, [visibleColumns]);

  // ── Loading screen ─────────────────────────────────────────────────────────

  if (!authChecked) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-slate-50 to-indigo-50">
        <Loader2 className="h-8 w-8 animate-spin text-indigo-400" />
      </div>
    );
  }

  // ── Login screen ───────────────────────────────────────────────────────────

  if (!authenticated) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 px-4">
        {/* Decorative blobs */}
        <div className="pointer-events-none absolute inset-0 overflow-hidden">
          <div className="absolute -left-32 -top-32 h-96 w-96 rounded-full bg-indigo-500/20 blur-[120px]" />
          <div className="absolute -bottom-32 -right-32 h-96 w-96 rounded-full bg-cyan-400/15 blur-[120px]" />
        </div>

        <div className="relative z-10 w-full max-w-md overflow-hidden rounded-3xl shadow-[0_32px_96px_rgba(0,0,0,0.5)] bg-white">
            <div className="flex flex-col justify-center p-10">
              <div className="w-full">
                <div className="mb-8 flex flex-col items-center justify-center text-center">
                  <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-[#0f1629] to-[#1e3a8a] shadow-lg">
                    <img src="/assets/logo.PNG" alt="Rozgar24x7" className="h-10 w-10 rounded-xl object-cover" />
                  </div>
                  <h1 className="text-2xl font-bold text-slate-900">Rozgar24x7 Portal</h1>
                  <p className="mt-1 text-sm text-slate-500">Sign in to access the candidate dashboard</p>
                </div>

                <div className="space-y-5">
                  <div>
                    <label className="mb-1.5 block text-xs font-semibold uppercase tracking-widest text-slate-500">Email</label>
                    <input
                      type="email"
                      name="email"
                      autoComplete="email"
                      className="w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-indigo-400 focus:bg-white focus:ring-3 focus:ring-indigo-100"
                      value={loginEmail}
                      onChange={(e) => setLoginEmail(e.target.value)}
                      onKeyDown={(e) => e.key === "Enter" && void handleLogin()}
                    />
                  </div>
                  <div>
                    <label className="mb-1.5 block text-xs font-semibold uppercase tracking-widest text-slate-500">Password</label>
                    <input
                      type="password"
                      name="password"
                      autoComplete="current-password"
                      className="w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-indigo-400 focus:bg-white focus:ring-3 focus:ring-indigo-100"
                      value={loginPassword}
                      onChange={(e) => setLoginPassword(e.target.value)}
                      onKeyDown={(e) => e.key === "Enter" && void handleLogin()}
                    />
                  </div>

                  {loginError && (
                    <div className="flex items-start gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-600">
                      <X className="mt-0.5 h-4 w-4 shrink-0" />
                      {loginError}
                    </div>
                  )}

                  <button
                    className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-indigo-700 px-6 py-3.5 text-sm font-semibold text-white shadow-[0_4px_16px_rgba(99,102,241,0.35)] transition hover:from-indigo-700 hover:to-indigo-800 hover:shadow-[0_6px_20px_rgba(99,102,241,0.45)] disabled:cursor-not-allowed disabled:opacity-60"
                    onClick={() => void handleLogin()}
                    disabled={loggingIn}
                  >
                    {loggingIn ? <Loader2 className="h-4 w-4 animate-spin" /> : "Sign In"}
                  </button>
                </div>
              </div>
            </div>
        </div>
      </div>
    );
  }

  // ── Dashboard ──────────────────────────────────────────────────────────────

  const dashboardSchema = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    itemListElement: [
      { "@type": "ListItem", position: 1, name: "Home", item: "https://www.rozgar24x7.com" },
      { "@type": "ListItem", position: 2, name: "Dashboard", item: "https://www.rozgar24x7.com/candidate-dashboard" },
    ],
  };

  return (
    <>
      <SEO
        title="Candidate Dashboard | ROZGAR 24X7"
        description="Track your resume submissions, ATS scores, and job applications all in one place."
        keywords="job dashboard, application tracker, resume submissions"
        url="https://www.rozgar24x7.com/candidate-dashboard"
        image="https://www.rozgar24x7.com/og-image.png"
        jsonLd={[dashboardSchema]}
      />

      <div className="min-h-screen w-full overflow-x-clip bg-[radial-gradient(circle_at_top,_#f8fbff_0%,_#eef2ff_38%,_#f8fafc_100%)] font-sans text-slate-900">
        {/* Top accent bar */}
        <div className="h-1 w-full bg-gradient-to-r from-indigo-500 via-violet-500 to-cyan-400" />

        {/* Header */}
        <header className="border-b border-slate-200/80 bg-white/90 px-5 py-3 shadow-[0_10px_30px_rgba(15,23,42,0.04)] backdrop-blur-md sm:px-6 lg:px-8">
          <div className="mx-auto flex w-full max-w-none items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-indigo-700 shadow-md">
                <img src="/assets/logo.PNG" alt="Rozgar24x7" className="h-9 w-9 rounded-lg object-cover" />
              </div>
              <div>
                <div className="text-xl font-bold text-slate-900">Rozgar24x7</div>
              </div>
            </div>

            <button
              className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-600 shadow-sm transition hover:border-rose-200 hover:bg-rose-50 hover:text-rose-600"
              onClick={() => void handleLogout()}
            >
              <LogOut className="h-4 w-4" />
              Log Out
            </button>
          </div>
        </header>

        <div className="mx-auto w-full max-w-none px-6 py-6 sm:px-7 lg:px-8">
          {/* Page title */}
            <div className="mb-4">
              <h1 className="text-[1.65rem] font-bold tracking-tight text-slate-900">Resume Dashboard</h1>
              <p className="mt-1 text-sm text-slate-500">Manage and track all candidate submissions</p>
            </div>

          {/* Stats */}
            <div className="mb-6 grid gap-4 md:grid-cols-2 2xl:grid-cols-4">
            <StatCard label="Total ATS Records" value={stats.total_ats_records} accent="#6366f1" />
            <StatCard label="ATS Submitted Today" value={stats.ats_submitted_today} accent="#0ea5e9" />
            <StatCard label="Total Enhancement Records" value={stats.total_enhancement_records} accent="#8b5cf6" />
            <StatCard label="Enhancement Resumes Submitted" value={stats.enhancement_resumes_submitted} accent="#10b981" />
          </div>

          {/* Search / Filters */}
            <div className="relative z-40 mb-5 flex flex-nowrap items-center gap-2 overflow-visible rounded-2xl border border-slate-200/80 bg-white/95 p-2.5 shadow-[0_12px_30px_rgba(15,23,42,0.05)] backdrop-blur-sm">
              <div className="relative min-w-0 flex-[1_1_520px]">
                <Search className="pointer-events-none absolute left-3.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-400" />
                <input
                  className="h-10 w-full rounded-xl border border-slate-200 bg-slate-50/80 py-2 pl-10 pr-4 text-[11px] text-slate-900 outline-none transition focus:border-indigo-400 focus:bg-white focus:ring-2 focus:ring-indigo-100 placeholder:text-slate-400"
                placeholder="Search by name, email, phone, or ID…"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>

            {/* Date column selector */}
              <div className="flex h-10 shrink-0 items-center gap-2 rounded-xl border border-slate-200 bg-slate-50/80 px-3 py-2">
                <span className="text-[8px] font-bold uppercase tracking-wider text-slate-400">Date on</span>
                <select
                  className="min-w-[140px] border-0 bg-transparent text-[11px] font-semibold text-slate-700 outline-none cursor-pointer"
                value={dateFilterColumn}
                onChange={(e) => setDateFilterColumn(e.target.value as typeof dateFilterColumn)}
              >
                <option value="old_resume_submitted_at">Last Resume Date</option>
                <option value="enhanced_resume_uploaded_date_display">Enhancement Date</option>
              </select>
            </div>

              <div ref={startDatePickerRef} className="relative flex w-[190px] shrink-0 items-center gap-2">
                <span className="text-[8px] font-bold uppercase tracking-wider text-slate-400">From</span>
                <button
                  type="button"
                  className="flex h-10 w-full items-center justify-between rounded-xl border border-slate-200 bg-slate-50/80 px-3.5 py-2 text-left text-[11px] text-slate-700 outline-none transition focus:border-indigo-400 focus:bg-white focus:ring-2 focus:ring-indigo-100"
                onClick={() => openDatePicker("start")}
              >
                <span className={filterStartDate ? "text-slate-700" : "text-slate-400"}>{formatDateDisplay(filterStartDate)}</span>
                  <CalendarDays className="h-3 w-3 text-slate-400" />
              </button>
              {activeDatePicker === "start" && (
                <DatePickerPopover
                  value={filterStartDate}
                  visibleMonth={visibleMonth}
                  onMonthChange={setVisibleMonth}
                  onChange={(value) => handleDateSelect("start", value)}
                />
              )}
            </div>
              <div ref={endDatePickerRef} className="relative flex w-[190px] shrink-0 items-center gap-2">
                <span className="text-[8px] font-bold uppercase tracking-wider text-slate-400">To</span>
                <button
                  type="button"
                  className="flex h-10 w-full items-center justify-between rounded-xl border border-slate-200 bg-slate-50/80 px-3.5 py-2 text-left text-[11px] text-slate-700 outline-none transition focus:border-indigo-400 focus:bg-white focus:ring-2 focus:ring-indigo-100"
                onClick={() => openDatePicker("end")}
              >
                <span className={filterEndDate ? "text-slate-700" : "text-slate-400"}>{formatDateDisplay(filterEndDate)}</span>
                  <CalendarDays className="h-3 w-3 text-slate-400" />
              </button>
              {activeDatePicker === "end" && (
                <DatePickerPopover
                  value={filterEndDate}
                  visibleMonth={visibleMonth}
                  onMonthChange={setVisibleMonth}
                  onChange={(value) => handleDateSelect("end", value)}
                />
              )}
            </div>
            {(filterStartDate || filterEndDate) && (
              <button
                onClick={() => { setFilterStartDate(""); setFilterEndDate(""); }}
                className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white px-2.5 py-2 text-xs font-medium text-slate-500 transition hover:border-rose-200 hover:bg-rose-50 hover:text-rose-500"
              >
                <X className="h-3 w-3" /> Clear dates
              </button>
            )}

            {/* Column filter */}
            <div className="relative shrink-0" ref={colFilterRef}>
              <button
                onClick={() => setColFilterOpen((v) => !v)}
                className="flex h-10 min-w-[132px] items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-[11px] font-semibold text-slate-600 shadow-sm transition hover:border-indigo-200 hover:bg-indigo-50 hover:text-indigo-600"
              >
                  <svg xmlns="http://www.w3.org/2000/svg" className="h-3 w-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="3" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="16" y2="12"/><line x1="11" y1="18" x2="13" y2="18"/></svg>
                Columns
                <span className="rounded-md bg-indigo-100 px-2 py-0.5 text-xs font-bold text-indigo-600">{visibleColumns.size}</span>
              </button>
              {colFilterOpen && (
                <div className="absolute right-0 top-full z-[80] mt-3 w-[560px] overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-[0_24px_60px_rgba(15,23,42,0.18)] ring-1 ring-slate-100">
                  <div className="flex items-center justify-between border-b border-slate-100 px-6 py-4">
                    <span className="text-sm font-bold uppercase tracking-[0.18em] text-slate-400">Show / Hide Columns</span>
                    <button onClick={() => setColFilterOpen(false)} className="rounded-md p-2 text-slate-400 hover:bg-slate-100 hover:text-slate-600"><X className="h-5 w-5" /></button>
                  </div>
                  <div className="max-h-[640px] overflow-y-auto py-3">
                    {headers.filter(h => h.label !== "Select" && h.label !== "Actions").map(h => (
                      <label key={h.label} className="flex cursor-pointer items-center gap-3 px-5 py-2.5 text-xs text-slate-700 hover:bg-slate-50">
                        <input
                          type="checkbox"
                          className="h-4 w-4 cursor-pointer rounded-sm border-slate-300 accent-indigo-600"
                          checked={visibleColumns.has(h.label)}
                          onChange={() => {
                            setVisibleColumns(prev => {
                              const next = new Set(prev);
                              next.has(h.label) ? next.delete(h.label) : next.add(h.label);
                              return next;
                            });
                          }}
                        />
                        {h.label}
                      </label>
                    ))}
                  </div>
                  <div className="flex gap-4 border-t border-slate-100 px-6 py-4">
                    <button onClick={() => setVisibleColumns(new Set(headers.map(h => h.label)))} className="text-sm font-semibold text-indigo-500 hover:text-indigo-700">Show all</button>
                    <span className="text-slate-300">·</span>
                    <button onClick={() => setVisibleColumns(new Set(["Select", "Name", "Mob No.", "Actions"]))} className="text-sm font-semibold text-slate-400 hover:text-slate-600">Essential only</button>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Candidates data section */}
          <div className="w-full max-w-full overflow-hidden rounded-[24px] border border-slate-200/80 bg-white/95 shadow-[0_18px_50px_rgba(15,23,42,0.08)] backdrop-blur-sm">
            {/* Table toolbar */}
              <div className="flex items-start justify-between border-b border-slate-100 px-5 py-4">
                <div />
              <div className="flex items-center gap-3">
                <button
                  className="flex min-w-[132px] items-center justify-center gap-2 rounded-none border border-black bg-black px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-white hover:text-black focus:bg-white focus:text-black active:bg-white active:text-black"
                  onClick={handleExportCsv}
                >
                  <Download className="h-3.5 w-3.5" />
                  CSV
                </button>
                {(savingKey || uploadingKey) && (
                  <div className="flex items-center gap-2 rounded-lg bg-amber-50 px-3 py-1.5 text-sm font-medium text-amber-600">
                    <Loader2 className="h-3.5 w-3.5 animate-spin" />
                    {uploadingKey ? "Uploading…" : "Saving…"}
                  </div>
                )}
                {selectedKeys.size > 0 && (
                  <button
                    className="flex items-center gap-1.5 rounded-xl border border-rose-200 bg-rose-50 px-3 py-2 text-sm font-semibold text-rose-600 transition hover:bg-rose-100"
                    onClick={handleDeleteSelected}
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                    Delete {selectedKeys.size} selected
                  </button>
                )}
              </div>
            </div>

            {loadError && (
                <div className="mx-5 mt-4 flex items-start gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-600">
                <X className="mt-0.5 h-4 w-4 shrink-0" />
                {loadError}
              </div>
            )}

            {/* Table wrapper — sticky scrollbar at bottom */}
            {loading ? (
              <div className="flex min-h-[300px] items-center justify-center">
                <Loader2 className="h-8 w-8 animate-spin text-indigo-400" />
              </div>
            ) : (
              <div
                className="w-full max-w-full"
                style={{ position: "relative" }}
              >
                {/* Single scroll container — must NOT be nested inside another overflow-x:auto */}
                <style>{`
                  .table-scroll-wrap {
                    overflow-x: auto;
                    overflow-y: clip;
                    overscroll-behavior-x: contain;
                    scrollbar-gutter: stable both-edges;
                  }
                  .table-scroll-wrap::-webkit-scrollbar {
                    height: 8px;
                  }
                  .table-scroll-wrap::-webkit-scrollbar-track {
                    background: #f1f5f9;
                  }
                  .table-scroll-wrap::-webkit-scrollbar-thumb {
                    background: #c7d2fe;
                    border-radius: 99px;
                  }
                  .table-scroll-wrap::-webkit-scrollbar-thumb:hover {
                    background: #818cf8;
                  }
                  .sticky-col {
                    position: sticky;
                    z-index: 2;
                    background: var(--sticky-bg, var(--sticky-bg-base, #ffffff));
                    background-clip: padding-box;
                    box-shadow: inset -1px 0 0 rgba(226, 232, 240, 0.9);
                  }
                  .sticky-col-head {
                    position: sticky;
                    z-index: 3;
                    background: var(--sticky-bg, var(--sticky-bg-base, #f8f9ff));
                    background-clip: padding-box;
                    box-shadow: inset -1px 0 0 rgba(226, 232, 240, 0.95);
                  }
                  /* Only the last frozen col gets the scroll boundary shadow when scrolled */
                  .is-scrolled [data-frozen-last="true"] {
                    box-shadow: inset -1px 0 0 rgba(226, 232, 240, 0.9), 8px 0 16px -4px rgba(15,23,42,0.18) !important;
                  }
                  .is-scrolled [data-frozen-last-head="true"] {
                    box-shadow: inset -1px 0 0 rgba(226, 232, 240, 0.95), 8px 0 16px -4px rgba(15,23,42,0.14) !important;
                  }
                `}</style>

                <div
                  className={`table-scroll-wrap w-full max-w-full pr-8 ${isScrolled ? 'is-scrolled' : ''}`}
                  onScroll={(e) => setIsScrolled(e.currentTarget.scrollLeft > 0)}
                >
                  <table className="w-max min-w-full table-fixed border-separate border-spacing-0 border border-slate-200 bg-white">
                    <thead>
                      <tr className="bg-[#f8f9ff]">
                        {/* Select all */}
                        <th
                            className="sticky left-0 z-10 border-b border-r border-slate-200 bg-[#f8f9ff] px-3 py-3 text-center"
                          style={{ width: 48, minWidth: 48 }}
                        >
                          <input
                            type="checkbox"
                            className="h-4 w-4 cursor-pointer rounded border-slate-300 accent-indigo-600"
                            checked={selectedKeys.size === filteredRows.length && filteredRows.length > 0}
                            onChange={toggleSelectAll}
                          />
                        </th>

                        {headers.slice(1).filter(h => visibleColumns.has(h.label)).map((h) => {
                          const isFrozen = frozenColumnSet.has(h.label as FrozenColumnLabel);
                          const frozenLabel = isFrozen ? (h.label as FrozenColumnLabel) : null;
                          const isLastFrozen = h.label === "Mob No.";
                          return (
                            <th
                              key={h.label}
                              ref={h.label === "Name" ? nameHeaderCellRef : undefined}
                              data-frozen={isFrozen ? "true" : undefined}
                              data-frozen-last-head={isLastFrozen ? "true" : undefined}
                              data-col={h.label}
                                className={`table-header-cell relative whitespace-nowrap border-b border-r border-slate-200 bg-[#f8f9ff] px-3 py-3 text-center last:border-r-0 ${isFrozen ? "sticky-col-head" : ""}`}
                              style={{
                                ...getColumnSizingStyle(h.label),
                                left: frozenLabel ? frozenColumnLeft[frozenLabel] : undefined,
                                zIndex: frozenLabel ? getFrozenColumnZIndex(frozenLabel, 5) : undefined,
                                background: stickyHeadBg,
                                "--sticky-bg-base": stickyHeadBg,
                              } as StickyStyle}
                              onClick={() => h.key && handleSort(h.key)}
                            >
                                <span className={`table-header-label group relative z-[1] text-[10px] font-bold uppercase tracking-[0.12em] text-slate-500 ${h.key ? "cursor-pointer select-none hover:text-indigo-600" : ""}`}>
                                {h.label}
                                {h.key && <SortIcon direction={sortKey === h.key ? sortDir : null} />}
                              </span>
                            </th>
                          );
                        })}
                      </tr>
                    </thead>

                    <tbody>
                      {filteredRows.length === 0 ? (
                        <tr>
                          <td colSpan={headers.length} className="px-6 py-14 text-center text-sm text-slate-400">
                            No candidates found.
                          </td>
                        </tr>
                      ) : (
                        filteredRows.map((row, rowIdx) => {
                          const isSelected = selectedKeys.has(row.candidate_key);
                          const isHovered = hoveredRowKey === row.candidate_key;
                          const rowBackground = isSelected
                            ? "#eef2ff"
                            : isHovered
                              ? "#ede9fe"
                              : rowIdx % 2 === 0
                                ? "white"
                                : "#fafafa";
                          return (
                            <tr
                              key={row.candidate_key}
                              className={`transition ${isSelected ? "bg-indigo-50/60" : rowIdx % 2 === 0 ? "bg-white" : "bg-slate-50/40"} hover:bg-indigo-50/50`}
                              onMouseEnter={() => setHoveredRowKey(row.candidate_key)}
                              onMouseLeave={() => setHoveredRowKey((current) => (current === row.candidate_key ? "" : current))}
                            >
                              {/* Checkbox */}
                              <td className="sticky left-0 z-[1] border-b border-r border-slate-100 px-3 py-2.5"
                                style={{ width: 48, minWidth: 48, background: rowBackground }}>
                                <input
                                  type="checkbox"
                                  className="h-4 w-4 cursor-pointer rounded border-slate-300 accent-indigo-600"
                                  checked={isSelected}
                                  onChange={() => toggleSelect(row.candidate_key)}
                                />
                              </td>

                              {/* UID — normal scrolling column */}
                              {showCol("UID") && (
                                <td
                                  className={`${cellCls} font-mono text-[10px] text-slate-400`}
                                  style={getColumnSizingStyle("UID")}
                                  title={row.uid}
                                >
                                  {row.uid || emptyCell}
                                </td>
                            )}

                              {/* Resume ID — normal scrolling column */}
                              {showCol("Resume ID") && (
                                <td
                                  className={`${cellCls} text-[10px] text-slate-500`}
                                  style={getColumnSizingStyle("Resume ID")}
                                >
                                  {row.resume_id || emptyCell}
                                </td>
                            )}

                              {/* Name — sticky frozen */}
                              {showCol("Name") && (
                              <td
                                className={`${cellCls} sticky-col font-medium`}
                                style={getStickyColumnStyle("Name", frozenColumnLeft.Name, getFrozenColumnZIndex("Name", 1), rowBackground)}
                                data-frozen-name="true"
                              >
                                {row.name || emptyCell}
                              </td>
                            )}

                              {/* Mob No. — sticky frozen (last) */}
                              {showCol("Mob No.") && (
                              <td
                                className={`${cellCls} sticky-col`}
                                style={getStickyColumnStyle("Mob No.", frozenColumnLeft["Mob No."], getFrozenColumnZIndex("Mob No.", 1), rowBackground)}
                                data-frozen-phone="true"
                                data-frozen-last="true"
                              >
                                {row.phone || emptyCell}
                              </td>
                            )}

                              {/* Job Role */}
                              {showCol("Job Role") && (
                              <td className={cellCls} style={getColumnSizingStyle("Job Role")}>{row.job_role || emptyCell}</td>
                            )}

                              {/* Email */}
                              {showCol("Email ID") && (
                              <td className={cellCls} style={getColumnSizingStyle("Email ID")}>{row.email || emptyCell}</td>
                            )}

                              {/* Job Description — truncated */}
                              {showCol("Job Description") && (
                              <td className={cellCls} style={getColumnSizingStyle("Job Description")}>
                                <DescriptionCell text={row.job_description || emptyCell} />
                              </td>
                            )}

                              {/* User Status */}
                              {showCol("User Status") && (
                              <td className={`${cellCls} text-center`} style={getColumnSizingStyle("User Status")}>
                                <span
                                  className={`inline-flex items-center justify-center rounded-full px-2.5 py-0.5 text-[10px] font-bold ${
                                    row.status === "ATS Enhancement"
                                      ? "bg-emerald-50 text-emerald-700"
                                      : "bg-slate-100 text-slate-700"
                                  }`}
                                >
                                  {row.status || "ATS Checking"}
                                </span>
                              </td>
                            )}

                                {/* ATS Analysis Count */}
                                {showCol("ATS Analysis Count") && (
                                <td className={`${cellCls} text-center`} style={getColumnSizingStyle("ATS Analysis Count")}>
                                  <span className="inline-flex items-center justify-center rounded-full bg-indigo-50 px-2.5 py-0.5 text-[10px] font-bold text-indigo-600">
                                    {row.ats_analysis_count ?? 0}
                                  </span>
                                </td>
                              )}

                              {/* Last Score */}
                              {showCol("Last Score") && (
                              <td className={`${cellCls} text-center font-semibold text-slate-700`} style={getColumnSizingStyle("Last Score")}>{row.last_score ?? emptyCell}</td>
                            )}

                              {/* Last Resume Submitted */}
                              {showCol("Last Resume Submitted") && (
                              <td className={cellCls} style={getColumnSizingStyle("Last Resume Submitted")}>
                                {(row.old_resume_download_id || row.old_resume_candidate_id) ? (
                                  <div className="flex items-center">
                                    <button
                                      className="inline-flex items-center gap-1 rounded-sm border border-slate-200 bg-white px-2 py-1 text-[10px] font-medium text-slate-600 shadow-sm transition hover:bg-slate-50"
                                      onClick={() => void handleLastResumeDownload(row)}
                                    >
                                      <Download className="h-3 w-3" />
                                      Download
                                    </button>
                                  </div>
                                ) : <span className="text-slate-400">{emptyCell}</span>}
                              </td>
                            )}

                              {/* Last Resume Date */}
                              {showCol("Last Resume Date") && (
                              <td className={`${cellCls} text-[10px] text-slate-500`} style={getColumnSizingStyle("Last Resume Date")}>{row.old_resume_submitted_date_display || emptyCell}</td>
                            )}

                              {/* Max Score */}
                              {showCol("Max Score") && (
                              <td className={cellCls} style={getColumnSizingStyle("Max Score")}>
                                <input
                                  className={`${inputCls} text-center`}
                                  value={row.maximum_score}
                                  onChange={(e) => void mergeRow(row.candidate_key, { maximum_score: e.target.value })}
                                  onBlur={() => { const r = rows.find((x) => x.candidate_key === row.candidate_key); if (r) void persistRow(r); }}
                                  placeholder="0"
                                />
                              </td>
                            )}

                              {/* Enhanced Resume */}
                              {showCol("Enhanced Resume") && (
                              <td className={cellCls} style={getColumnSizingStyle("Enhanced Resume")}>
                                <div className="flex flex-wrap items-center gap-1.5">
                                  <input
                                    ref={(el) => { uploadRefs.current[row.candidate_key] = el; }}
                                    type="file"
                                    className="hidden"
                                    accept=".pdf,.doc,.docx,.txt,.rtf,.md"
                                    onChange={(e) => void handleEnhancedUpload(row, e.target.files?.[0] || null)}
                                  />
                                  <button
                                    className="inline-flex items-center gap-1 rounded-sm border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-600 shadow-sm transition hover:bg-slate-50"
                                    onClick={() => uploadRefs.current[row.candidate_key]?.click()}
                                  >
                                    <Upload className="h-3.5 w-3.5" />
                                    Upload
                                  </button>
                                  {row.enhanced_resume_name && (
                                    <button
                                      className="inline-flex items-center gap-1 rounded-sm border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-medium text-indigo-600 shadow-sm transition hover:bg-indigo-100"
                                      onClick={() => void downloadImprovedResume(row.candidate_key, row.enhanced_resume_name || "improved-resume.pdf")}
                                    >
                                      <Download className="h-3.5 w-3.5" />
                                      Download
                                    </button>
                                  )}
                                </div>
                              </td>
                            )}

                              {/* Enhancement Date */}
                              {showCol("Enhancement Date") && (
                              <td className={cellCls} style={getColumnSizingStyle("Enhancement Date")}>
                                <input
                                  type="date"
                                  className={`${inputCls} text-slate-500`}
                                  value={toDateInputValue(row.enhanced_resume_uploaded_at)}
                                  onChange={(e) => scheduleRowSave(row.candidate_key, { enhanced_resume_uploaded_at: e.target.value })}
                                  onBlur={() => void flushRowSave(row.candidate_key)}
                                />
                              </td>
                            )}

                              {/* Mail */}
                              {showCol("Mail") && (
                              <td className={cellCls} style={getColumnSizingStyle("Mail")}>
                                <select
                                  className={`w-full rounded-sm border px-2 py-1.5 text-[10px] font-semibold outline-none transition ${row.mail_status === "sent" ? "border-emerald-200 bg-emerald-50 text-emerald-700" : "border-slate-200 bg-slate-50 text-slate-600"}`}
                                  value={row.mail_status}
                                  onChange={(e) => void handleInstantUpdate(row.candidate_key, { mail_status: e.target.value })}
                                >
                                  <option value="not sent">Not Sent</option>
                                  <option value="sent">Sent</option>
                                </select>
                              </td>
                            )}

                              {/* WhatsApp */}
                              {showCol("WhatsApp") && (
                              <td className={cellCls} style={getColumnSizingStyle("WhatsApp")}>
                                <select
                                  className={`w-full rounded-sm border px-2 py-1.5 text-[10px] font-semibold outline-none transition ${row.whatsapp_status === "sent" ? "border-emerald-200 bg-emerald-50 text-emerald-700" : "border-slate-200 bg-slate-50 text-slate-600"}`}
                                  value={row.whatsapp_status}
                                  onChange={(e) => void handleInstantUpdate(row.candidate_key, { whatsapp_status: e.target.value })}
                                >
                                  <option value="not sent">Not Sent</option>
                                  <option value="sent">Sent</option>
                                </select>
                              </td>
                            )}

                              {/* Call By */}
                              {showCol("Call By") && (
                              <td className={cellCls} style={getColumnSizingStyle("Call By")}>
                                <input
                                  className={inputCls}
                                  value={row.call_by}
                                  onChange={(e) => scheduleRowSave(row.candidate_key, { call_by: e.target.value })}
                                  onBlur={() => void flushRowSave(row.candidate_key)}
                                  placeholder="Call By"
                                />
                              </td>
                            )}

                              {/* Payment */}
                              {showCol("Payment") && (
                              <td className={cellCls} style={getColumnSizingStyle("Payment")}>
                                <select
                                  className={`w-full rounded-sm border px-2 py-1.5 text-[10px] font-semibold outline-none transition ${row.payment_status === "done" ? "border-emerald-200 bg-emerald-50 text-emerald-700" : "border-amber-200 bg-amber-50 text-amber-700"}`}
                                  value={row.payment_status}
                                  onChange={(e) => void handleInstantUpdate(row.candidate_key, { payment_status: e.target.value })}
                                >
                                  <option value="not received">Not Received</option>
                                  <option value="done">Done</option>
                                </select>
                              </td>
                            )}

                              {/* Plan */}
                              {showCol("Plan") && (
                              <td className={cellCls} style={getColumnSizingStyle("Plan")}>
                                <input
                                  className={inputCls}
                                  value={row.plan}
                                  onChange={(e) => scheduleRowSave(row.candidate_key, { plan: e.target.value })}
                                  onBlur={() => void flushRowSave(row.candidate_key)}
                                  placeholder="Plan"
                                />
                              </td>
                            )}

                              {/* Amount Paid */}
                              {showCol("Amount Paid") && (
                              <td className={cellCls} style={getColumnSizingStyle("Amount Paid")}>
                                <input
                                  className={`${inputCls} text-right`}
                                  value={row.amount_paid}
                                  onChange={(e) => scheduleRowSave(row.candidate_key, { amount_paid: e.target.value })}
                                  onBlur={() => void flushRowSave(row.candidate_key)}
                                  placeholder="₹0"
                                />
                              </td>
                            )}

                              {/* Resume Sent */}
                              {showCol("Resume Sent") && (
                              <td className={`${cellCls} text-center`} style={getColumnSizingStyle("Resume Sent")}>
                                <input
                                  type="checkbox"
                                  className="h-4 w-4 cursor-pointer rounded border-slate-300 accent-indigo-600"
                                  checked={row.resume_sent}
                                  onChange={(e) => void handleInstantUpdate(row.candidate_key, { resume_sent: e.target.checked })}
                                />
                              </td>
                            )}

                              {/* Call Stage */}
                              {showCol("Call Stage") && (
                              <td className={cellCls} style={getColumnSizingStyle("Call Stage")}>
                                <select
                                  className={`w-full rounded-sm border px-2 py-1.5 text-[10px] font-semibold outline-none transition cursor-pointer ${
                                    row.call_status === "Closed"
                                      ? "border-emerald-200 bg-emerald-50 text-emerald-700"
                                      : row.call_status === "Promise to Pay"
                                        ? "border-amber-200 bg-amber-50 text-amber-700"
                                        : ["Not interested", "Invalid/Drunk Details"].includes(row.call_status)
                                          ? "border-rose-200 bg-rose-50 text-rose-700"
                                          : ["RNR", "Call disconnected", "Not connected"].includes(row.call_status)
                                            ? "border-indigo-200 bg-indigo-50 text-indigo-700"
                                            : "border-slate-200 bg-slate-50 text-slate-600 hover:border-slate-300 focus:border-indigo-400 focus:bg-white focus:ring-2 focus:ring-indigo-100"
                                  }`}
                                  value={row.call_status || ""}
                                  onChange={(e) => void handleInstantUpdate(row.candidate_key, { call_status: e.target.value })}
                                >
                                  <option value="" className="bg-white text-slate-600">Select Stage</option>
                                  <option value="RNR" className="bg-white text-slate-600">RNR (ringing not response)</option>
                                  <option value="Call disconnected" className="bg-white text-slate-600">Call disconnected</option>
                                  <option value="Not connected" className="bg-white text-slate-600">Not connected</option>
                                  <option value="Invalid/Drunk Details" className="bg-white text-slate-600">Invalid/Drunk Details</option>
                                  <option value="Not interested" className="bg-white text-slate-600">Not interested</option>
                                  <option value="Promise to Pay" className="bg-white text-slate-600">Promise to Pay</option>
                                  <option value="Closed" className="bg-white text-slate-600">Closed</option>
                                </select>
                              </td>
                            )}

                              {/* Remark */}
                              {showCol("Remark") && (
                              <td className={cellCls} style={getColumnSizingStyle("Remark")}>
                                <input
                                  className={inputCls}
                                  value={row.remark || ""}
                                  onChange={(e) => scheduleRowSave(row.candidate_key, { remark: e.target.value })}
                                  onBlur={() => void flushRowSave(row.candidate_key)}
                                  placeholder="Add remark..."
                                />
                              </td>
                            )}

                              {/* Actions */}
                              {showCol("Actions") && (
                              <td className={`${cellCls} pr-6`} style={getColumnSizingStyle("Actions")}>
                                <div className="flex items-center gap-1.5">
                                  <button
                                    title="Delete row"
                                    className="flex h-7 w-7 items-center justify-center rounded-sm border border-slate-200 bg-white text-slate-400 transition hover:border-rose-200 hover:bg-rose-50 hover:text-rose-500"
                                    onClick={() => setDeleteConfirmation({ isOpen: true, type: "single", candidateKey: row.candidate_key })}
                                  >
                                    <Trash2 className="h-3.5 w-3.5" />
                                  </button>
                                </div>
                              </td>
                            )}
                            </tr>
                          );
                        })
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* Footer */}
            <div className="border-t border-slate-100 px-5 py-3">
              <p className="text-right text-xs text-slate-400">
                Showing {filteredRows.length} of {rows.length} candidates
                {selectedKeys.size > 0 && <span className="ml-2 text-indigo-500">· {selectedKeys.size} selected</span>}
              </p>
            </div>
          </div>
        </div>
      </div>

      {deleteConfirmation.isOpen && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center bg-slate-900/40 backdrop-blur-sm p-4">
          <div className="w-full max-w-sm overflow-hidden rounded-2xl bg-white shadow-2xl">
            <div className="p-6">
              <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-rose-100">
                <Trash2 className="h-6 w-6 text-rose-600" />
              </div>
              <h3 className="text-lg font-bold text-slate-900">
                {deleteConfirmation.type === "bulk" ? `Remove ${selectedKeys.size} rows from dashboard?` : "Remove row from dashboard?"}
              </h3>
              <p className="mt-2 text-sm text-slate-500">
                {deleteConfirmation.type === "bulk"
                  ? "These rows will be marked as deleted in the database and hidden from the dashboard UI."
                  : "This row will be marked as deleted in the database and hidden from the dashboard UI."}
              </p>
            </div>
            <div className="flex items-center justify-end gap-3 bg-slate-50 px-6 py-4">
              <button
                className="rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-slate-600 transition hover:bg-slate-50 hover:text-slate-800"
                onClick={() => setDeleteConfirmation({ isOpen: false, type: null })}
              >
                Cancel
              </button>
              <button
                className="rounded-xl bg-rose-600 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-rose-700"
                onClick={executeDelete}
              >
                Yes, Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
