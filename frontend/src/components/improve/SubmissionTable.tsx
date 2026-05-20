import { useState } from 'react';
import { Submission } from '@/hooks/useImprove';
import { StatusBadge } from './StatusBadge';
import {
    Download,
    ExternalLink,
    Activity,
    Check,
    X,
    Flag,
    Search,
    ChevronLeft,
    ChevronRight,
    Trash2,
    FileText,
} from 'lucide-react';

interface SubmissionTableProps {
    submissions: Submission[];
    isAdmin?: boolean;
    variant?: 'default' | 'krutanic';
    onApprove?: (id: string) => void;
    onDeny?: (id: string) => void;
    onFlag?: (id: string, reason: string) => void;
    onMarkImproved?: (id: string) => void;
    onRunAts?: (id: string) => void;
    onDelete?: (id: string) => void;
}

export function SubmissionTable({
    submissions,
    isAdmin = false,
    variant = 'default',
    onApprove,
    onDeny,
    onFlag,
    onMarkImproved,
    onRunAts,
    onDelete,
}: SubmissionTableProps) {
    const [currentPage, setCurrentPage] = useState(1);
    const [searchTerm, setSearchTerm] = useState('');
    const [selectedDocsSub, setSelectedDocsSub] = useState<Submission | null>(null);

    const itemsPerPage = 20;

    const filtered = submissions.filter(
        (s) =>
            s.candidateName
                .toLowerCase()
                .includes(searchTerm.toLowerCase()) ||
            s.email
                .toLowerCase()
                .includes(searchTerm.toLowerCase()) ||
            s.linkedinProfile
                ?.toLowerCase()
                .includes(searchTerm.toLowerCase()) ||
            (isAdmin &&
                s.companyName
                    .toLowerCase()
                    .includes(searchTerm.toLowerCase()))
    );

    const emptyStateColSpan = isAdmin
        ? variant === 'krutanic' ? 11 : 10
        : variant === 'krutanic' ? 10 : 9;

    const totalPages = Math.ceil(
        filtered.length / itemsPerPage
    );

    const currentData = filtered.slice(
        (currentPage - 1) * itemsPerPage,
        currentPage * itemsPerPage
    );

    const openDocumentModal = (submission: Submission) => {
        setSelectedDocsSub(submission);
    };

    const hasDocumentLinks = (submission: Submission) =>
        Boolean(
            submission.resumeViewUrl ||
            submission.resumeUrl ||
            submission.aadharCardFileUrl ||
            submission.panCardFileUrl ||
            submission.tenthMarksheetUrl ||
            submission.twelfthMarksheetUrl ||
            submission.universityMarksheetUrl
        );

    const formatSubmittedDate = (value: string) => {
        const parsed = new Date(value);
        if (Number.isNaN(parsed.getTime())) {
            return value || '-';
        }
        return parsed.toLocaleDateString('en-IN', {
            timeZone: 'Asia/Kolkata',
            day: '2-digit',
            month: 'short',
            year: 'numeric',
        });
    };

    const linkedinIcon = (
        <svg viewBox="0 0 24 24" aria-hidden="true" className="w-4 h-4 fill-current">
            <path d="M6.94 8.5H3.56V20h3.38V8.5ZM5.25 3A1.97 1.97 0 0 0 3.28 4.97 1.97 1.97 0 0 0 5.25 6.94a1.97 1.97 0 0 0 1.97-1.97A1.97 1.97 0 0 0 5.25 3ZM20 12.86c0-3.46-1.85-5.07-4.32-5.07-1.99 0-2.88 1.09-3.38 1.86V8.5H8.94V20h3.37v-6.04c0-1.59.3-3.13 2.27-3.13 1.94 0 1.97 1.81 1.97 3.23V20H20v-7.14Z" />
        </svg>
    );

    return (
        <div className="w-full space-y-4">

            {/* Modal for IIITB Docs */}
            {variant !== 'krutanic' && selectedDocsSub && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
                    <div className="bg-white rounded-2xl shadow-xl w-full max-w-md overflow-hidden border border-zinc-200">
                        <div className="p-6">
                            <div className="flex justify-between items-center mb-6">
                                <h3 className="text-xl font-bold text-zinc-900">Candidate Documents</h3>
                                <button onClick={() => setSelectedDocsSub(null)} className="p-2 hover:bg-zinc-100 rounded-lg transition-colors">
                                    <X className="w-5 h-5 text-zinc-500" />
                                </button>
                            </div>
                            <div className="space-y-4">
                                <div>
                                    <p className="text-sm font-medium text-zinc-500">Aadhar Card No.</p>
                                    <p className="text-base text-zinc-900 font-semibold">{selectedDocsSub.aadharCard || 'N/A'}</p>
                                </div>
                                <div>
                                    <p className="text-sm font-medium text-zinc-500">PAN Card No.</p>
                                    <p className="text-base text-zinc-900 font-semibold">{selectedDocsSub.panCard || 'N/A'}</p>
                                </div>
                                <div>
                                    <p className="text-sm font-medium text-zinc-500">Passport No.</p>
                                    <p className="text-base text-zinc-900 font-semibold">{selectedDocsSub.passportNo || 'N/A'}</p>
                                </div>
                                <div className="pt-4 border-t border-zinc-100">
                                    <p className="text-sm font-medium text-zinc-500 mb-2">Attached Files</p>
                                    <div className="space-y-2">
                                        {selectedDocsSub.resumeViewUrl || selectedDocsSub.resumeUrl ? (
                                            <a href={selectedDocsSub.resumeViewUrl || selectedDocsSub.resumeUrl} target="_blank" rel="noreferrer" className="flex items-center gap-2 text-teal-600 hover:underline text-sm font-medium">
                                                <FileText className="w-4 h-4" /> Resume
                                            </a>
                                        ) : <p className="text-sm text-zinc-400">No resume uploaded</p>}
                                        {selectedDocsSub.aadharCardFileUrl ? (
                                            <a href={selectedDocsSub.aadharCardFileUrl} target="_blank" rel="noreferrer" className="flex items-center gap-2 text-teal-600 hover:underline text-sm font-medium">
                                                <FileText className="w-4 h-4" /> Aadhar Card
                                            </a>
                                        ) : <p className="text-sm text-zinc-400">No Aadhar Card uploaded</p>}
                                        {selectedDocsSub.panCardFileUrl ? (
                                            <a href={selectedDocsSub.panCardFileUrl} target="_blank" rel="noreferrer" className="flex items-center gap-2 text-teal-600 hover:underline text-sm font-medium">
                                                <FileText className="w-4 h-4" /> PAN Card
                                            </a>
                                        ) : <p className="text-sm text-zinc-400">No PAN Card uploaded</p>}
                                        {selectedDocsSub.tenthMarksheetUrl ? (
                                            <a href={selectedDocsSub.tenthMarksheetUrl} target="_blank" rel="noreferrer" className="flex items-center gap-2 text-teal-600 hover:underline text-sm font-medium">
                                                <FileText className="w-4 h-4" /> 10th Marksheet
                                            </a>
                                        ) : <p className="text-sm text-zinc-400">No 10th Marksheet uploaded</p>}
                                        {selectedDocsSub.twelfthMarksheetUrl ? (
                                            <a href={selectedDocsSub.twelfthMarksheetUrl} target="_blank" rel="noreferrer" className="flex items-center gap-2 text-teal-600 hover:underline text-sm font-medium">
                                                <FileText className="w-4 h-4" /> 12th Marksheet
                                            </a>
                                        ) : <p className="text-sm text-zinc-400">No 12th Marksheet uploaded</p>}
                                        {selectedDocsSub.universityMarksheetUrl ? (
                                            <a href={selectedDocsSub.universityMarksheetUrl} target="_blank" rel="noreferrer" className="flex items-center gap-2 text-teal-600 hover:underline text-sm font-medium">
                                                <FileText className="w-4 h-4" /> University Marksheet
                                            </a>
                                        ) : <p className="text-sm text-zinc-400">No University Marksheet uploaded</p>}
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* Top Search Bar */}
            <div className="flex justify-between items-center bg-white/50 p-4 rounded-xl border border-zinc-200">

                <div className="relative w-72">
                    <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-zinc-400" />

                    <input
                        type="text"
                        placeholder="Search candidates..."
                        value={searchTerm}
                        onChange={(e) =>
                            setSearchTerm(e.target.value)
                        }
                        className="w-full pl-9 pr-4 py-2 rounded-lg border border-zinc-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-teal-500/50"
                    />
                </div>

                <div className="text-sm text-zinc-500">
                    Total: {filtered.length} candidates
                </div>

            </div>

            {/* Table */}
            <div className="bg-white/50 border border-zinc-200 rounded-xl overflow-x-auto">

                <table className="w-full text-sm text-left">

                    {/* Header */}
                    <thead className="text-xs text-zinc-500 uppercase bg-zinc-50 border-b border-zinc-200">

                        <tr>

                            <th className="px-6 py-4 rounded-tl-xl">
                                Candidate Details
                            </th>

                            {isAdmin && (
                                <th className="px-6 py-4 text-center">
                                    Company
                                </th>
                            )}

                            <th className="px-6 py-4 text-center">
                                Mobile No.
                            </th>

                            <th className="px-6 py-4 text-center">
                                Mail
                            </th>

                            <th className="px-6 py-4 text-center">
                                Job Role
                            </th>

                            {variant === 'krutanic' && (
                                <th className="px-6 py-4 text-center">
                                    Linkedin
                                </th>
                            )}

                            <th className="px-6 py-4 text-center">
                                Submitted At
                            </th>

                            <th className="px-6 py-4 text-center">
                                ATS Score
                            </th>

                            <th className="px-6 py-4 text-center">
                                Status
                            </th>

                            <th className="px-6 py-4 text-center">
                                Improved
                            </th>

                            <th className="px-6 py-4 text-right rounded-tr-xl">
                                Actions
                            </th>

                        </tr>

                    </thead>

                    {/* Body */}
                    <tbody>

                        {currentData.length > 0 ? (
                            currentData.map((sub) => (

                                <tr
                                    key={sub.id}
                                    className="border-b border-zinc-100 hover:bg-zinc-50 transition-colors"
                                >

                                    {/* Candidate */}
                                    <td className="px-6 py-4 min-w-[260px]">

                                        {variant === 'krutanic' ? (
                                            <div className="space-y-1">
                                                <span className="font-semibold text-zinc-900 block">
                                                    {sub.candidateName || '-'}
                                                </span>
                                                {typeof sub.linkedinProfileData?.headline === 'string' && sub.linkedinProfileData.headline ? (
                                                    <span className="block text-xs text-zinc-500 max-w-[280px] truncate">
                                                        {sub.linkedinProfileData.headline}
                                                    </span>
                                                ) : sub.linkedinProfileStatus === 'failed' ? (
                                                    <span className="block text-xs text-amber-600">
                                                        LinkedIn fetch unavailable
                                                    </span>
                                                ) : null}
                                            </div>
                                        ) : (
                                            <button
                                                type="button"
                                                onClick={() => openDocumentModal(sub)}
                                                disabled={!hasDocumentLinks(sub) && !sub.aadharCard && !sub.panCard && !sub.passportNo}
                                                className="font-semibold text-zinc-900 text-left hover:text-blue-600 transition-colors disabled:hover:text-zinc-900 disabled:cursor-default"
                                            >
                                                {sub.candidateName || '-'}
                                            </button>
                                        )}

                                    </td>

                                    {/* Company */}
                                    {isAdmin && (
                                        <td className="px-6 py-4 text-center whitespace-nowrap">

                                            <span className="font-medium text-zinc-700">
                                                {sub.companyName || '-'}
                                            </span>

                                        </td>
                                    )}

                                    {/* Mobile No. */}
                                    <td className="px-6 py-4 text-center whitespace-nowrap">

                                        <span className="font-medium text-zinc-600">
                                            {sub.phone || '-'}
                                        </span>

                                    </td>

                                    {/* Mail */}
                                    <td className="px-6 py-4 text-center whitespace-nowrap">

                                        <span className="font-medium text-zinc-600">
                                            {sub.email || '-'}
                                        </span>

                                    </td>

                                    {/* Job Role */}
                                    <td className="px-6 py-4 text-center whitespace-nowrap">

                                        <span className="font-medium text-blue-600">
                                            {sub.jobRole || '-'}
                                        </span>

                                    </td>

                                    {/* Linkedin */}
                                    {variant === 'krutanic' && (
                                        <td className="px-6 py-4 text-center whitespace-nowrap">
                                            {sub.linkedinProfile ? (
                                                <a
                                                    href={sub.linkedinProfile}
                                                    target="_blank"
                                                    rel="noreferrer"
                                                    className="font-medium text-blue-600 hover:underline"
                                                >
                                                    LinkedIn
                                                </a>
                                            ) : (
                                                <span className="font-medium text-zinc-400">-</span>
                                            )}
                                        </td>
                                    )}

                                    {/* Submitted At */}
                                    <td className="px-6 py-4 text-center whitespace-nowrap">

                                        <span className="text-zinc-700 font-medium">
                                            {formatSubmittedDate(sub.submittedAt)}
                                        </span>

                                    </td>

                                    {/* ATS Score */}
                                    <td className="px-6 py-4 text-center whitespace-nowrap">

                                        {sub.atsScore === null ? (
                                            <span className="font-medium text-zinc-400">-</span>
                                        ) : (
                                            <span
                                                className={`font-bold ${sub.atsScore > 75
                                                        ? 'text-green-600'
                                                        : sub.atsScore > 50
                                                            ? 'text-amber-600'
                                                            : 'text-red-600'
                                                    }`}
                                            >
                                                {sub.atsScore}
                                            </span>
                                        )}

                                    </td>

                                    {/* Status */}
                                    <td className="px-6 py-4 text-center whitespace-nowrap">

                                        <StatusBadge
                                            status={
                                                (sub.status ||
                                                    'pending') as any
                                            }
                                            flaggedAs={sub.flaggedAs}
                                        />

                                    </td>

                                    {/* Improved */}
                                    <td className="px-6 py-4 text-center whitespace-nowrap">

                                        {sub.isImproved ? (
                                            <Check className="w-4 h-4 text-green-500 mx-auto" />
                                        ) : (
                                            <span className="text-zinc-400 font-medium">-</span>
                                        )}

                                    </td>

                                    {/* Actions */}
                                    <td className="px-6 py-4 text-right whitespace-nowrap">

                                        <div className="flex items-center justify-end gap-2">

                                            {/* View */}
                                            <a
                                                href={sub.resumeViewUrl || sub.resumeUrl || '#'}
                                                target="_blank"
                                                rel="noreferrer"
                                                title="View Resume"
                                                className="p-1.5 hover:bg-zinc-200 rounded-md text-zinc-600 transition-colors"
                                            >
                                                <ExternalLink className="w-4 h-4" />
                                            </a>

                                            {/* Download */}
                                            {!isAdmin && (
                                                <a
                                                    href={sub.resumeDownloadUrl || sub.resumeUrl || '#'}
                                                    download
                                                    title="Download"
                                                    className="p-1.5 hover:bg-zinc-200 rounded-md text-zinc-600 transition-colors"
                                                >
                                                    <Download className="w-4 h-4" />
                                                </a>
                                            )}

                                            {/* IIITB Docs View */}
                                            {variant !== 'krutanic' && (sub.companySlug === 'iiitb' || hasDocumentLinks(sub)) && (
                                                <button
                                                    onClick={() => openDocumentModal(sub)}
                                                    title="View IIITB Documents"
                                                    className="p-1.5 hover:bg-blue-100 text-blue-600 rounded-md transition-colors"
                                                >
                                                    <FileText className="w-4 h-4" />
                                                </button>
                                            )}

                                            {variant === 'krutanic' && sub.linkedinProfile && (
                                                <a
                                                    href={sub.linkedinProfile}
                                                    target="_blank"
                                                    rel="noreferrer"
                                                    title="Open LinkedIn"
                                                    className="p-1.5 hover:bg-blue-100 text-blue-600 rounded-md transition-colors"
                                                >
                                                    {linkedinIcon}
                                                </a>
                                            )}

                                            {/* Approve */}
                                            <button
                                                onClick={() =>
                                                    onApprove?.(sub.id)
                                                }
                                                title="Approve"
                                                className="p-1.5 hover:bg-green-100 text-green-600 rounded-md transition-colors"
                                            >
                                                <Check className="w-4 h-4" />
                                            </button>

                                            {/* Deny */}
                                            <button
                                                onClick={() =>
                                                    onDeny?.(sub.id)
                                                }
                                                title="Deny"
                                                className="p-1.5 hover:bg-red-100 text-red-600 rounded-md transition-colors"
                                            >
                                                <X className="w-4 h-4" />
                                            </button>

                                            {/* ATS */}
                                            {isAdmin && (
                                                <button
                                                    onClick={() =>
                                                        onRunAts?.(sub.id)
                                                    }
                                                    title="Run ATS Scan"
                                                    className="p-1.5 hover:bg-teal-100 text-teal-600 rounded-md transition-colors"
                                                >
                                                    <Activity className="w-4 h-4" />
                                                </button>
                                            )}

                                            {/* Flag */}
                                            {isAdmin && (
                                                <button
                                                    onClick={() =>
                                                        onFlag?.(
                                                            sub.id,
                                                            'Fake Resume'
                                                        )
                                                    }
                                                    title="Flag Resume"
                                                    className="p-1.5 hover:bg-rose-100 text-rose-600 rounded-md transition-colors"
                                                >
                                                    <Flag className="w-4 h-4" />
                                                </button>
                                            )}

                                            {/* Delete */}
                                            <button
                                                onClick={() =>
                                                    onDelete?.(sub.id)
                                                }
                                                title="Delete"
                                                className="p-1.5 hover:bg-red-100 text-red-600 rounded-md transition-colors ml-2"
                                            >
                                                <Trash2 className="w-4 h-4" />
                                            </button>

                                        </div>

                                    </td>

                                </tr>

                            ))
                        ) : (

                            <tr>

                                <td
                                    colSpan={emptyStateColSpan}
                                    className="px-6 py-8 text-center text-zinc-500"
                                >
                                    No submissions found
                                </td>

                            </tr>

                        )}

                    </tbody>

                </table>

            </div>

            {/* Pagination */}
            {totalPages > 1 && (

                <div className="flex items-center justify-between p-4 bg-white/50 rounded-xl border border-zinc-200">

                    <button
                        onClick={() =>
                            setCurrentPage((p) =>
                                Math.max(1, p - 1)
                            )
                        }
                        disabled={currentPage === 1}
                        className="p-2 rounded-lg border border-zinc-200 disabled:opacity-50 hover:bg-white transition-colors"
                    >
                        <ChevronLeft className="w-4 h-4" />
                    </button>

                    <span className="text-sm text-zinc-600">
                        Page {currentPage} of {totalPages}
                    </span>

                    <button
                        onClick={() =>
                            setCurrentPage((p) =>
                                Math.min(totalPages, p + 1)
                            )
                        }
                        disabled={currentPage === totalPages}
                        className="p-2 rounded-lg border border-zinc-200 disabled:opacity-50 hover:bg-white transition-colors"
                    >
                        <ChevronRight className="w-4 h-4" />
                    </button>

                </div>

            )}

        </div>
    );
}
