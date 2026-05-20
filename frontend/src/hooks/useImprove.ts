import { useState, useEffect } from 'react';
import { mockCompanies, mockSubmissions } from '@/lib/mockImproveData';
import { submitEnhancementResume } from '@/lib/api';

// Types
export interface Company {
  id: string;
  name: string;
  slug: string;
  logoUrl?: string;
  dashPassword?: string;
  email: string;
  emailDomain?: string;
  createdAt: string;
  isActive: boolean;
}

export interface Submission {
  id: string;
  candidateId?: string;
  companyId: string;
  companyName: string;
  companySlug: string;
  candidateName: string;
  email: string;
  phone: string;
  linkedinProfile?: string;
  resumeUrl: string;
  fileName: string;
  fileType: string;
  fileSize: number;

  jobRole?: string;
  hiredPosition?: string;
  currentCtc?: string;
  skillMatchingPercentage?: number;
  experienceMatchingPercentage?: number;
  linkedinProfileStatus?: string;
  linkedinProfileFetchedAt?: string;
  linkedinProfileError?: string;
  linkedinProfileData?: Record<string, unknown>;

  submittedAt: string;
  status: string;
  atsScore: number | null;
  isImproved: boolean;
  flaggedAs: string | null;

  // IIITB specific fields
  aadharCard?: string;
  aadharCardFileUrl?: string;
  aadharCardFileName?: string;
  passportNo?: string;
  panCard?: string;
  panCardFileUrl?: string;
  panCardFileName?: string;
  tenthMarksheetUrl?: string;
  tenthMarksheetFileName?: string;
  twelfthMarksheetUrl?: string;
  twelfthMarksheetFileName?: string;
  universityMarksheetUrl?: string;
  universityMarksheetFileName?: string;
  resumeViewUrl?: string;
  resumeDownloadUrl?: string;
}

interface SubmitResumeInput extends Omit<Submission, 'id' | 'submittedAt' | 'status' | 'atsScore' | 'isImproved' | 'flaggedAs' | 'reviewNotes' | 'reviewedBy' | 'reviewedAt' | 'tenthMarksheetUrl' | 'tenthMarksheetFileName' | 'twelfthMarksheetUrl' | 'twelfthMarksheetFileName' | 'universityMarksheetUrl' | 'universityMarksheetFileName' | 'aadharCardFileUrl' | 'aadharCardFileName' | 'panCardFileUrl' | 'panCardFileName'> {
  file: File;
  candidateUid?: string;
  tenthMarksheetFile?: File | null;
  twelfthMarksheetFile?: File | null;
  universityMarksheetFile?: File | null;
  aadharCardFile?: File | null;
  panCardFile?: File | null;
}

// In-memory state for the session to simulate DB mutability
const SUBMISSIONS_STORAGE_KEY = 'mock_submissions';
let currentSubmissions: Submission[] = [];
try {
  const stored = localStorage.getItem(SUBMISSIONS_STORAGE_KEY);
  if (stored) {
    currentSubmissions = JSON.parse(stored);
  } else {
    currentSubmissions = [...mockSubmissions];
  }
} catch (e) {
  currentSubmissions = [...mockSubmissions];
}

const COMPANIES_STORAGE_KEY = 'mock_companies';
let currentCompanies: Company[] = [];
const mergeCompaniesWithDefaults = (storedCompanies: Company[]): Company[] => {
  const bySlug = new Map(storedCompanies.map((company) => [company.slug.toLowerCase(), company]));
  for (const company of mockCompanies) {
    if (!bySlug.has(company.slug.toLowerCase())) {
      bySlug.set(company.slug.toLowerCase(), company);
    }
  }
  return Array.from(bySlug.values());
};
try {
  const stored = localStorage.getItem(COMPANIES_STORAGE_KEY);
  if (stored) {
    currentCompanies = mergeCompaniesWithDefaults(JSON.parse(stored));
  } else {
    currentCompanies = [...mockCompanies];
  }
} catch (e) {
  currentCompanies = [...mockCompanies];
}

const saveSubmissions = () => {
  try {
    localStorage.setItem(SUBMISSIONS_STORAGE_KEY, JSON.stringify(currentSubmissions));
  } catch (e) {}
};

const saveCompanies = () => {
  try {
    localStorage.setItem(COMPANIES_STORAGE_KEY, JSON.stringify(currentCompanies));
  } catch (e) {}
};

export function useImprove() {
  const [loading, setLoading] = useState(false);

  // Fetch company by slug
  const getCompanyBySlug = async (slug: string): Promise<Company | null> => {
    setLoading(true);
    return new Promise((resolve) => {
      setTimeout(() => {
        const company = currentCompanies.find(c => c.slug.toLowerCase() === slug.toLowerCase() && c.isActive);
        setLoading(false);
        resolve(company || null);
      }, 500);
    });
  };

  const getCompanyById = async (id: string): Promise<Company | null> => {
    setLoading(true);
    return new Promise((resolve) => {
      setTimeout(() => {
        const company = currentCompanies.find(c => c.id === id);
        setLoading(false);
        resolve(company || null);
      }, 500);
    });
  }

  // Submit candidate resume
  const submitResume = async (data: SubmitResumeInput): Promise<{ success: boolean, error?: string }> => {
    setLoading(true);
    try {
      const { file, tenthMarksheetFile, twelfthMarksheetFile, universityMarksheetFile, aadharCardFile, panCardFile, ...submissionData } = data;

      const persisted = await submitEnhancementResume({
        candidateName: submissionData.candidateName,
        candidateEmailAddress: submissionData.email,
        phoneNumber: submissionData.phone,
        jobRole: submissionData.jobRole,
        linkedinProfileLink: submissionData.linkedinProfile,
        candidateUid: submissionData.candidateUid,
        resumeFile: file,
        companySlug: submissionData.companySlug,
        aadharCardNumber: submissionData.aadharCard,
        panCardNumber: submissionData.panCard,
        passportNumber: submissionData.passportNo,
        aadharCardFile,
        panCardFile,
        tenthMarksheetFile,
        twelfthMarksheetFile,
        universityMarksheetFile,
      });

      const newSubmission: Submission = {
        ...submissionData,
        id: persisted.candidate_id || `sub-${Date.now()}`,
        submittedAt: persisted.candidate_submitted_date || new Date().toISOString(),
        linkedinProfileStatus: persisted.linkedin_profile_status || '',
        linkedinProfileError: persisted.linkedin_profile_error || '',
        status: 'pending',
        atsScore: submissionData.companySlug === 'iiitb' ? null : Math.floor(Math.random() * (60 - 40 + 1)) + 40,
        isImproved: false,
        flaggedAs: null,

        tenthMarksheetUrl: tenthMarksheetFile ? URL.createObjectURL(tenthMarksheetFile) : undefined,
        tenthMarksheetFileName: tenthMarksheetFile?.name,
        twelfthMarksheetUrl: twelfthMarksheetFile ? URL.createObjectURL(twelfthMarksheetFile) : undefined,
        twelfthMarksheetFileName: twelfthMarksheetFile?.name,
        universityMarksheetUrl: universityMarksheetFile ? URL.createObjectURL(universityMarksheetFile) : undefined,
        universityMarksheetFileName: universityMarksheetFile?.name,
        aadharCardFileUrl: aadharCardFile ? URL.createObjectURL(aadharCardFile) : undefined,
        aadharCardFileName: aadharCardFile?.name,
        panCardFileUrl: panCardFile ? URL.createObjectURL(panCardFile) : undefined,
        panCardFileName: panCardFile?.name,
      };

      currentSubmissions = [newSubmission, ...currentSubmissions];
      saveSubmissions();
      return { success: true };
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Failed to submit resume.',
      };
    } finally {
      setLoading(false);
    }
  };

  // Get submissions for a company (Company Dashboard)
  const getCompanySubmissions = async (companyId: string): Promise<Submission[]> => {
    setLoading(true);
    return new Promise((resolve) => {
      setTimeout(() => {
        setLoading(false);
        resolve(currentSubmissions.filter(sub => sub.companyId === companyId));
      }, 800);
    });
  };

  // Get all submissions globally (Admin Dashboard)
  const getAllSubmissions = async (): Promise<Submission[]> => {
    setLoading(true);
    return new Promise((resolve) => {
      setTimeout(() => {
        setLoading(false);
        resolve([...currentSubmissions]);
      }, 800);
    });
  };

  // Get all companies globally
  const getAllCompanies = async (): Promise<Company[]> => {
    setLoading(true);
    return new Promise((resolve) => {
      setTimeout(() => {
        setLoading(false);
        resolve([...currentCompanies]);
      }, 500);
    });
  };

  const updateSubmissionStatus = async (id: string, updates: Partial<Submission>): Promise<boolean> => {
    setLoading(true);
    return new Promise((resolve) => {
      setTimeout(() => {
        currentSubmissions = currentSubmissions.map(sub =>
          sub.id === id ? ({ ...sub, ...updates } as Submission) : sub
        );
        saveSubmissions();
        setLoading(false);
        resolve(true);
      }, 300);
    });
  };

  const deleteSubmission = async (id: string): Promise<boolean> => {
    setLoading(true);
    return new Promise((resolve) => {
      setTimeout(() => {
        currentSubmissions = currentSubmissions.filter(sub => sub.id !== id);
        saveSubmissions();
        setLoading(false);
        resolve(true);
      }, 300);
    });
  };

  const createCompany = async (data: Omit<Company, 'id' | 'createdAt' | 'isActive'>): Promise<boolean> => {
    setLoading(true);
    return new Promise((resolve) => {
      setTimeout(() => {
        const newCompany: Company = {
          ...data,
          id: `comp-${Date.now()}`,
          createdAt: new Date().toISOString(),
          isActive: true,
        };
        currentCompanies = [newCompany, ...currentCompanies];
        saveCompanies();
        setLoading(false);
        resolve(true);
      }, 500);
    });
  };

  return {
    loading,
    getCompanyBySlug,
    getCompanyById,
    submitResume,
    getCompanySubmissions,
    getAllSubmissions,
    getAllCompanies,
    updateSubmissionStatus,
    deleteSubmission,
    createCompany,
  };
}
