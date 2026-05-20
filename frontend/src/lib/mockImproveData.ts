// These interfaces are duplicated here to avoid circular imports;
// the canonical definitions live in useImprove.ts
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
  submittedAt: string;
  status: string;
  atsScore: number | null;
  isImproved: boolean;
  flaggedAs: string | null;
}

export const mockCompanies: Company[] = [
  {
    id: "comp-1",
    name: "Cipher School",
    slug: "cipher_school",
    logoUrl: "",
    dashPassword: "password123",
    email: "hr@cipherschool.com",
    createdAt: new Date().toISOString(),
    isActive: true,
  },
  {
    id: "comp-3",
    name: "Inttrvu",
    slug: "inttrvu",
    logoUrl: "",
    dashPassword: "password123",
    email: "hr@inttrvu.com",
    createdAt: new Date().toISOString(),
    isActive: true,
  },
  {
    id: "comp-5",
    name: "Indian Institute of Technology Patna",
    slug: "iitp",
    logoUrl: "",
    dashPassword: "password123",
    email: "hr@iitp.ac.in",
    emailDomain: "iitp.ac.in",
    createdAt: new Date().toISOString(),
    isActive: true,
  },
  {
    id: "comp-2",
    name: "TCS",
    slug: "tcs",
    logoUrl: "",
    dashPassword: "password123",
    email: "hr@tcs.com",
    createdAt: new Date().toISOString(),
    isActive: true,
  },
  {
    id: "comp-4",
    name: "Innovit Technologies",
    slug: "innovit_technologies",
    logoUrl: "",
    dashPassword: "password123",
    email: "hr@innovit.com",
    createdAt: new Date().toISOString(),
    isActive: true,
  },
  {
    id: "comp-6",
    name: "Indian Institute of Information Technology Bhopal",
    slug: "iiitb",
    logoUrl: "",
    dashPassword: "password123",
    email: "hr@iiitb.ac.in",
    emailDomain: "iiitb.ac.in",
    createdAt: new Date().toISOString(),
    isActive: true,
  },
  {
    id: "comp-7",
    name: "Krutanic",
    slug: "krutanic",
    logoUrl: "",
    dashPassword: "Krutanic@123",
    email: "shanthi_hr@krutanic.com",
    emailDomain: "krutanic.com",
    createdAt: new Date().toISOString(),
    isActive: true,
  },
  {
    id: "comp-general",
    name: "Improve",
    slug: "for_all",
    logoUrl: "",
    dashPassword: "general-access",
    email: "support@rozgar24x7.com",
    createdAt: new Date().toISOString(),
    isActive: true,
  }
  
];

export const mockSubmissions: Submission[] = [
  {
    id: "sub-1",
    companyId: "comp-1",
    companyName: "Cipher_School",
    companySlug: "cipher_school",
    candidateName: "Rishab Tiwari",
    email: "Rishab.Tiv@example.com",
    phone: "9876543210",
    resumeUrl: "https://example.com/resume.pdf",
    fileName: "Rishab_Tiv_Resume.pdf",
    fileType: "application/pdf",
    fileSize: 1024 * 1024 * 2,
    submittedAt: new Date().toISOString(),
    status: "pending",
    atsScore: null,
    isImproved: false,
    flaggedAs: null,
  },
  {
    id: "sub-1-inttrvu",
    companyId: "comp-3",
    companyName: "Inttrvu",
    companySlug: "inttrvu",
    candidateName: "Amit Kumar",
    email: "amit.kumar@example.com",
    phone: "9876543210",
    resumeUrl: "https://example.com/resume.pdf",
    fileName: "Amit_Kumar_Resume.pdf",
    fileType: "application/pdf",
    fileSize: 1024 * 1024 * 2,
    submittedAt: new Date().toISOString(),
    status: "pending",
    atsScore: null,
    isImproved: false,
    flaggedAs: null,
  },
  {
    id: "sub-1-iitp",
    companyId: "comp-5",
    companyName: "Indian Institute of Technology Patna",
    companySlug: "iitp",
    candidateName: "Neha Singh",
    email: "neha.singh@example.com",
    phone: "9876501234",
    resumeUrl: "https://example.com/iitp-resume.pdf",
    fileName: "Neha_Singh_IITP_Resume.pdf",
    fileType: "application/pdf",
    fileSize: 1024 * 1024 * 2,
    submittedAt: new Date(Date.now() - 7200000).toISOString(),
    status: "pending",
    atsScore: 88,
    isImproved: true,
    flaggedAs: null,
  },
  {
    id: "sub-2",
    companyId: "comp-1",
    companyName: "Cipher_School",
    companySlug: "Cipher_School",
    candidateName: "Priya Sharma",
    email: "priya.sharma@example.com",
    phone: "8765432109",
    resumeUrl: "https://example.com/priya_sharma.pdf",
    fileName: "Priya_Sharma_Resume.pdf",
    fileType: "application/pdf",
    fileSize: 1024 * 500,
    submittedAt: new Date(Date.now() - 86400000).toISOString(),
    status: "approved",
    atsScore: 85,
    isImproved: true,
    flaggedAs: null,
  },
  {
    id: "sub-3",
    companyId: "comp-1",
    companyName: "Cipher_School",
    companySlug: "Cipher_School",
    candidateName: "Riya Singh",
    email: "Rija.S@example.com",
    phone: "7654321098",
    resumeUrl: "https://example.com/bob_resume.docx",
    fileName: "Bob_Resume_Final.docx",
    fileType: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    fileSize: 1024 * 1024 * 1.5,
    submittedAt: new Date(Date.now() - 86400000 * 2).toISOString(),
    status: "denied",
    atsScore: 45,
    isImproved: false,
    flaggedAs: "Fake Resume",
  },
  {
    id: "sub-1-innovit",
    companyId: "comp-4",
    companyName: "Innovit Technologies",
    companySlug: "innovit_technologies",
    candidateName: "Aarav Sharma",
    email: "aarav.sharma@example.com",
    phone: "9876543211",
    resumeUrl: "https://example.com/resume_aarav.pdf",
    fileName: "Aarav_Sharma_Resume.pdf",
    fileType: "application/pdf",
    fileSize: 1024 * 1024 * 1.5,
    submittedAt: new Date(Date.now() - 3600000).toISOString(),
    status: "approved",
    atsScore: 82,
    isImproved: true,
    flaggedAs: null,
  },
  {
    id: "sub-2-innovit",
    companyId: "comp-4",
    companyName: "Innovit Technologies",
    companySlug: "innovit_technologies",
    candidateName: "Diya Patel",
    email: "diya.patel@example.com",
    phone: "9876543212",
    resumeUrl: "https://example.com/resume_diya.pdf",
    fileName: "Diya_Patel_Resume.pdf",
    fileType: "application/pdf",
    fileSize: 1024 * 1024 * 2.1,
    submittedAt: new Date(Date.now() - 86400000).toISOString(),
    status: "pending",
    atsScore: null,
    isImproved: false,
    flaggedAs: null,
  },
  {
    id: "sub-3-innovit",
    companyId: "comp-4",
    companyName: "Innovit Technologies",
    companySlug: "innovit_technologies",
    candidateName: "Rohan Gupta",
    email: "rohan.gupta@example.com",
    phone: "9876543213",
    resumeUrl: "https://example.com/resume_rohan.pdf",
    fileName: "Rohan_Gupta_Resume.pdf",
    fileType: "application/pdf",
    fileSize: 1024 * 500,
    submittedAt: new Date(Date.now() - 172800000).toISOString(),
    status: "denied",
    atsScore: 40,
    isImproved: false,
    flaggedAs: "Low Score",
  },
  {
    id: "sub-4-innovit",
    companyId: "comp-4",
    companyName: "Innovit Technologies",
    companySlug: "innovit_technologies",
    candidateName: "Kavya Singh",
    email: "kavya.singh@example.com",
    phone: "9876543214",
    resumeUrl: "https://example.com/resume_kavya.pdf",
    fileName: "Kavya_Singh_CV.pdf",
    fileType: "application/pdf",
    fileSize: 1024 * 1024 * 1.8,
    submittedAt: new Date(Date.now() - 7200000).toISOString(),
    status: "approved",
    atsScore: 91,
    isImproved: true,
    flaggedAs: null,
  },
];

export const getCompanyByLoginEmail = async (email: string): Promise<Company | undefined> => {
  const normalizedEmail = email.trim().toLowerCase();
  return mockCompanies.find((company) => {
    if (!company.isActive) {
      return false;
    }

    const exactEmail = company.email.trim().toLowerCase();
    if (exactEmail === normalizedEmail) {
      return true;
    }

    const emailDomain = company.emailDomain?.trim().toLowerCase();
    return Boolean(emailDomain) && normalizedEmail.endsWith(`@${emailDomain}`);
  });
};
