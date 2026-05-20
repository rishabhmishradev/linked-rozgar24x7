import { useEffect, useMemo, useState } from 'react';
import { useCompanyAuth } from '@/hooks/useCompanyAuth';
import { useImprove, Submission } from '@/hooks/useImprove';
import { StatsCard } from '@/components/improve/StatsCard';
import { ImproveCharts } from '@/components/improve/ImproveCharts';
import { SubmissionTable } from '@/components/improve/SubmissionTable';
import { exportToCSV } from '@/utils/improveHelpers';
import { getCompanyLogo } from '@/lib/companyLogos';
import { buildImproveResumeUrl, fetchImproveSubmissions } from '@/lib/api';
import { Users, Clock, CheckCircle2, XCircle, Activity, Sparkles, LogOut, Download, Building2 } from 'lucide-react';
import CompanyLogin from './CompanyLogin';

const DASHBOARD_UI_STATE_PREFIX = 'improve_dashboard_ui_state';

type DashboardStatus = 'pending' | 'approved' | 'denied';

interface DashboardUiState {
  deletedIds: string[];
  statuses: Record<string, DashboardStatus>;
}

function loadDashboardUiState(companySlug: string): DashboardUiState {
  if (typeof window === 'undefined' || !companySlug) {
    return { deletedIds: [], statuses: {} };
  }
  try {
    const raw = window.localStorage.getItem(`${DASHBOARD_UI_STATE_PREFIX}:${companySlug}`);
    if (!raw) {
      return { deletedIds: [], statuses: {} };
    }
    const parsed = JSON.parse(raw) as Partial<DashboardUiState>;
    return {
      deletedIds: Array.isArray(parsed.deletedIds) ? parsed.deletedIds.map(String) : [],
      statuses: parsed.statuses && typeof parsed.statuses === 'object' ? Object.fromEntries(
        Object.entries(parsed.statuses).filter(([, value]) => value === 'pending' || value === 'approved' || value === 'denied'),
      ) as Record<string, DashboardStatus> : {},
    };
  } catch {
    return { deletedIds: [], statuses: {} };
  }
}

function saveDashboardUiState(companySlug: string, state: DashboardUiState) {
  if (typeof window === 'undefined' || !companySlug) {
    return;
  }
  window.localStorage.setItem(`${DASHBOARD_UI_STATE_PREFIX}:${companySlug}`, JSON.stringify(state));
}

export default function CompanyDashboard() {
  const { companyId, companyName, isLoading: authLoading, logout } = useCompanyAuth();
  const { getCompanySubmissions, getCompanyById } = useImprove();

  const [baseSubmissions, setBaseSubmissions] = useState<Submission[]>([]);
  const [companyData, setCompanyData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState('');
  const [uiState, setUiState] = useState<DashboardUiState>({ deletedIds: [], statuses: {} });

  const fetchData = async () => {
    if (!companyId) return;
    setLoading(true);
    setLoadError('');
    try {
      const comp = await getCompanyById(companyId);
      setCompanyData(comp);
      if (!comp) {
        setBaseSubmissions([]);
        setLoading(false);
        return;
      }

    let subs: Submission[] = [];
    if (comp.slug === 'iiitb' || comp.slug === 'krutanic') {
      const payload = await fetchImproveSubmissions(comp.slug);
      subs = payload.candidates.map((candidate) => ({
        id: candidate.candidate_id,
        candidateId: candidate.candidate_id,
        companyId: comp.id,
          companyName: comp.name,
          companySlug: comp.slug,
          candidateName: candidate.candidate_name,
          email: candidate.candidate_email_address,
          phone: candidate.phone_number,
          resumeUrl: candidate.resume_link,
          resumeViewUrl: buildImproveResumeUrl(candidate.candidate_id, { companySlug: comp.slug, inline: true }),
          resumeDownloadUrl: buildImproveResumeUrl(candidate.candidate_id, { companySlug: comp.slug }),
          fileName: candidate.s3_key.split('/').pop() || 'resume',
        fileType: '',
        fileSize: candidate.resume_file_size_bytes ?? 0,
        jobRole: candidate.job_role,
        linkedinProfile: candidate.linkedin_profile_link || '',
        linkedinProfileStatus: candidate.linkedin_profile_status || '',
        linkedinProfileFetchedAt: candidate.linkedin_profile_fetched_at || '',
        linkedinProfileError: candidate.linkedin_profile_error || '',
        linkedinProfileData: candidate.linkedin_profile_data || {},
        submittedAt: candidate.candidate_submitted_date,
        status: 'pending',
        atsScore: candidate.ats_score ?? null,
        isImproved: false,
        flaggedAs: null,
        aadharCard: candidate.aadhar_card_no,
        panCard: candidate.pan_card_no,
        passportNo: candidate.passport_no,
        aadharCardFileUrl: comp.slug === 'iiitb' ? buildImproveResumeUrl(candidate.candidate_id, { companySlug: comp.slug, inline: true, documentKey: 'aadhar_card' }) : undefined,
        panCardFileUrl: comp.slug === 'iiitb' ? buildImproveResumeUrl(candidate.candidate_id, { companySlug: comp.slug, inline: true, documentKey: 'pan_card' }) : undefined,
        tenthMarksheetUrl: comp.slug === 'iiitb' ? buildImproveResumeUrl(candidate.candidate_id, { companySlug: comp.slug, inline: true, documentKey: 'tenth-marksheet' }) : undefined,
        twelfthMarksheetUrl: comp.slug === 'iiitb' ? buildImproveResumeUrl(candidate.candidate_id, { companySlug: comp.slug, inline: true, documentKey: 'twelfth-marksheet' }) : undefined,
        universityMarksheetUrl: comp.slug === 'iiitb' ? buildImproveResumeUrl(candidate.candidate_id, { companySlug: comp.slug, inline: true, documentKey: 'university-marksheet' }) : undefined,
        aadharCardFileName: 'Aadhar Card',
        panCardFileName: 'PAN Card',
        tenthMarksheetFileName: '10th Marksheet',
          twelfthMarksheetFileName: '12th Marksheet',
          universityMarksheetFileName: 'University Marksheet',
        }));
      } else {
        subs = await getCompanySubmissions(companyId);
      }
      setBaseSubmissions(subs);
    } catch (error) {
      setBaseSubmissions([]);
      setLoadError(error instanceof Error ? error.message : 'Unable to load the company dashboard.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (companyId) {
      fetchData();
    }
  }, [companyId]);

  useEffect(() => {
    if (!companyData?.slug) {
      setUiState({ deletedIds: [], statuses: {} });
      return;
    }
    setUiState(loadDashboardUiState(companyData.slug));
  }, [companyData?.slug]);

  const submissions = useMemo(() => {
    return baseSubmissions
      .filter((submission) => !uiState.deletedIds.includes(submission.id))
      .map((submission) => ({
        ...submission,
        status: uiState.statuses[submission.id] || submission.status || 'pending',
      }));
  }, [baseSubmissions, uiState]);

  const handleExport = () => {
    const csvRows = submissions.map((submission) => ({
      candidate_name: submission.candidateName,
      email: submission.email,
      phone: submission.phone,
      linkedin_profile: submission.linkedinProfile || '',
      job_role: submission.jobRole || '',
      submitted_at: submission.submittedAt,
      ats_score: submission.atsScore ?? '',
      status: submission.status,
      aadhar_card_no: submission.aadharCard || '',
      pan_card_no: submission.panCard || '',
      passport_no: submission.passportNo || '',
      resume_link: submission.resumeViewUrl || submission.resumeUrl || '',
      aadhar_card_link: submission.aadharCardFileUrl || '',
      pan_card_link: submission.panCardFileUrl || '',
      tenth_marksheet_link: submission.tenthMarksheetUrl || '',
      twelfth_marksheet_link: submission.twelfthMarksheetUrl || '',
      university_marksheet_link: submission.universityMarksheetUrl || '',
    }));
    exportToCSV(csvRows, `${companyName}-candidates`);
  };

  const companyLogo = companyData ? companyData.logoUrl || getCompanyLogo(companyData.slug) : null;

  if (authLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-zinc-50">
        <div className="w-12 h-12 border-4 border-teal-500 border-t-transparent rounded-full animate-spin"></div>
      </div>
    );
  }

  if (!companyId) {
    return <CompanyLogin />;
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-zinc-50">
        <div className="w-12 h-12 border-4 border-teal-500 border-t-transparent rounded-full animate-spin"></div>
      </div>
    );
  }

  if (loadError) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-zinc-50 px-6">
        <div className="w-full max-w-xl rounded-2xl border border-red-200 bg-white p-8 text-center shadow-sm">
          <h2 className="text-xl font-bold text-zinc-900">Dashboard Unavailable</h2>
          <p className="mt-3 text-sm text-zinc-600">{loadError}</p>
          <button
            onClick={() => void fetchData()}
            className="mt-6 rounded-xl bg-teal-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-teal-700"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  const kpis = {
    total: submissions.length,
    pending: submissions.filter(s => s.status === 'pending').length,
    approved: submissions.filter(s => s.status === 'approved').length,
    denied: submissions.filter(s => s.status === 'denied').length,
    scanned: submissions.filter(s => s.atsScore !== null).length,
    improved: 0,
  };

  const updateStatus = (id: string, status: DashboardStatus) => {
    const nextState: DashboardUiState = {
      ...uiState,
      statuses: {
        ...uiState.statuses,
        [id]: status,
      },
    };
    setUiState(nextState);
    if (companyData?.slug) {
      saveDashboardUiState(companyData.slug, nextState);
    }
  };

  const hideSubmission = (id: string) => {
    const nextState: DashboardUiState = {
      ...uiState,
      deletedIds: uiState.deletedIds.includes(id) ? uiState.deletedIds : [...uiState.deletedIds, id],
    };
    setUiState(nextState);
    if (companyData?.slug) {
      saveDashboardUiState(companyData.slug, nextState);
    }
  };

  return (
    <div className="min-h-screen bg-zinc-50 text-zinc-900 transition-colors selection:bg-teal-500/30">
      {/* Sidebar/Nav */}
      <nav className="fixed top-0 w-full z-50 bg-white/80 backdrop-blur-xl border-b border-zinc-200 px-4 sm:px-8 lg:px-12 py-4 flex items-center justify-between">
        <div className="flex items-center gap-4">
          {companyLogo ? (
            <div className="flex items-center gap-4">
              <img
                src={companyLogo}
                alt={companyName || 'Company'}
                className="h-12 w-12 object-contain shrink-0"
              />
              <div className="min-w-0">
                <p className="font-bold text-lg sm:text-2xl text-[#0b4f8c] leading-tight">{companyName}</p>
                <p className="text-xs sm:text-sm text-slate-500">Personalized Dashboard</p>
              </div>
            </div>
          ) : (
            <span className="font-bold text-xl text-teal-800 flex items-center gap-2">
              <Building2 className="w-5 h-5" /> {companyName}
            </span>
          )}
          <span className="text-zinc-400 font-normal text-sm hidden sm:block">| Dashboard</span>
        </div>
        
        <div className="flex items-center gap-4">
          <button onClick={logout} className="flex items-center gap-2 text-sm text-zinc-600 hover:text-teal-600 font-medium transition-colors">
            <span className="hidden sm:block">Logout</span>
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </nav>

      <main className="pt-24 pb-12 px-6 max-w-7xl mx-auto space-y-8">
        {/* KPIs */}
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
           {/* Teal styled cards matching the prompt logic from admin dashboard */}
          <StatsCard title="Total Submitted" value={kpis.total} icon={<Users className="w-6 h-6" />} delay={0.1} />
          <StatsCard title="Pending Review" value={kpis.pending} icon={<Clock className="w-6 h-6" />} delay={0.2} />
          <StatsCard title="Approved" value={kpis.approved} icon={<CheckCircle2 className="w-6 h-6" />} delay={0.3} />
          <StatsCard title="Denied" value={kpis.denied} icon={<XCircle className="w-6 h-6" />} delay={0.4} />
          <StatsCard title="ATS Scanned" value={kpis.scanned} icon={<Activity className="w-6 h-6" />} delay={0.5} />
          <StatsCard title="Improved" value={kpis.improved} icon={<Sparkles className="w-6 h-6" />} delay={0.6} />
        </div>

        {/* Charts */}
        <section>
          <ImproveCharts submissions={submissions} />
        </section>

        {/* Table */}
        <section className="bg-white/90 p-6 rounded-2xl border border-zinc-200 shadow-sm backdrop-blur-xl">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 gap-4">
            <h3 className="text-xl font-bold">Candidates</h3>
            <button onClick={handleExport} className="flex items-center gap-2 px-4 py-2 bg-zinc-100 hover:bg-zinc-200 rounded-xl text-sm font-medium transition-colors text-zinc-800">
              <Download className="w-4 h-4" /> Export CSV
            </button>
          </div>
          <SubmissionTable 
            submissions={submissions}
            variant={companyData?.slug === 'krutanic' ? 'krutanic' : 'default'}
            onApprove={async (id) => {
              updateStatus(id, 'approved');
            }}
            onDeny={async (id) => {
              updateStatus(id, 'denied');
            }}
            onDelete={async (id) => {
              if(window.confirm('Are you sure you want to delete this submission?')) {
                hideSubmission(id);
              }
            }}
          />
        </section>
      </main>

      <footer className="w-full pb-8 text-center text-sm text-zinc-500">
        Powered by Rozgar24x7
      </footer>
    </div>
  );
}
