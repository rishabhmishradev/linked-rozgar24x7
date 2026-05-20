import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, CheckCircle2, AlertCircle, X, Sparkles } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { useImprove, Company } from '@/hooks/useImprove';
import { useAuth } from '@/lib/auth-context';

export function ResumeUploadForm({ company }: { company: Company }) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [jobRole, setJobRole] = useState('');
  const [linkedinProfile, setLinkedinProfile] = useState('');
  const [file, setFile] = useState<File | null>(null);
  
  // IIITB Specific fields
  const [aadharCard, setAadharCard] = useState('');
  const [passportNo, setPassportNo] = useState('');
  const [panCard, setPanCard] = useState('');
  const [aadharFile, setAadharFile] = useState<File | null>(null);
  const [panFile, setPanFile] = useState<File | null>(null);
  const [tenthFile, setTenthFile] = useState<File | null>(null);
  const [twelfthFile, setTwelfthFile] = useState<File | null>(null);
  const [universityFile, setUniversityFile] = useState<File | null>(null);

  const { submitResume } = useImprove();
  const { user } = useAuth();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const requiresJobRole = company.slug === 'iiitb' || company.slug === 'krutanic';

  // Dropzone setup
  const onDrop = useCallback((acceptedFiles: File[], fileRejections: any[]) => {
    setError(null);
    if (fileRejections.length > 0) {
      const error = fileRejections[0].errors[0];
      if (error.code === 'file-too-large') {
        setError('File is too large. Maximum size is 5MB.');
      } else if (error.code === 'file-invalid-type') {
        setError('Invalid file type. Only PDF, DOC, and DOCX are allowed.');
      } else {
        setError(error.message);
      }
      return;
    }
    
    if (acceptedFiles.length > 0) {
      setFile(acceptedFiles[0]);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
    },
    maxSize: 5242880, // 5MB
    maxFiles: 1,
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name || !email || !phone || !file || (requiresJobRole && !jobRole.trim())) {
      setError('Please fill all fields and upload a resume.');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const res = await submitResume({
        companyId: company.id,
        companyName: company.name,
        companySlug: company.slug,
        candidateName: name,
        email,
        phone,
        jobRole,
        linkedinProfile,
        candidateUid: user?.uid,
        file,
        resumeUrl: URL.createObjectURL(file),
        fileName: file.name,
        fileType: file.type,
        fileSize: file.size,
        ...(company.slug === 'iiitb' && {
          aadharCard,
          aadharCardFile: aadharFile,
          passportNo,
          panCard,
          panCardFile: panFile,
          tenthMarksheetFile: tenthFile,
          twelfthMarksheetFile: twelfthFile,
          universityMarksheetFile: universityFile
        })
      });
      if (res.success) {
        setSuccess(true);
      } else {
        setError(res.error || 'Something went wrong while submitting.');
      }
    } catch (err) {
      setError('An unexpected error occurred. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  if (success) {
    return (
     <motion.div 
      initial={{ opacity: 0, scale: 0.95, y: 20 }}
      animate={{ opacity: 1, scale: 1, y: 0 }}
      transition={{ duration: 0.5, ease: "easeOut" }}
      className="w-full max-w-xl mx-auto rounded-[2rem] bg-white p-12 text-center shadow-[0_4px_24px_rgba(0,0,0,0.08)] relative overflow-hidden"
     >
      <div className="relative z-10 flex flex-col items-center">
       {/* Green circle with checkmark */}
       <motion.div
        initial={{ scale: 0 }}
        animate={{ scale: 1 }}
        transition={{ type: "spring", delay: 0.2, bounce: 0.45 }}
        className="w-20 h-20 rounded-full bg-[#2DD4A0] flex items-center justify-center mb-8 shadow-lg shadow-[#2DD4A0]/25"
       >
        <div className="w-10 h-10 rounded-full border-[2.5px] border-white flex items-center justify-center">
         <CheckCircle2 className="w-6 h-6 text-white" strokeWidth={2.5} />
        </div>
       </motion.div>

       <motion.div
        initial={{ y: 10, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.35 }}
       >
        <h2 className="text-2xl md:text-3xl font-extrabold text-zinc-900 mb-4 tracking-tight">
         Resume Submitted Successfully!
        </h2>
        <p className="text-zinc-500 text-base md:text-lg leading-relaxed max-w-md mx-auto">
         Our team at {company.name} will review your application and get back to you soon.
        </p>
       </motion.div>
      </div>
     </motion.div>
    );
  }

  return (
   <motion.div 
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    className="w-full max-w-xl mx-auto rounded-3xl border border-white/10 bg-white/50 backdrop-blur-2xl p-8 shadow-[0_8px_30px_rgb(0,0,0,0.12)]"
   >
    <h2 className="text-2xl font-bold text-zinc-900 mb-6">Candidate Details</h2>
    
    <form onSubmit={handleSubmit} className="space-y-5 flex flex-col">
     {/* Name */}
     <div>
      <label className="block text-sm font-medium text-zinc-700 mb-1">Full Name *</label>
      <input 
       type="text" 
       value={name}
       onChange={(e) => setName(e.target.value)}
       required
       placeholder="Name"
       className="w-full px-4 py-3 bg-white border border-zinc-200 rounded-xl focus:ring-2 focus:ring-teal-500 outline-none text-zinc-900 transition-all shadow-sm"
      />
     </div>

     {/* Email */}
     <div>
      <label className="block text-sm font-medium text-zinc-700 mb-1">Email Address *</label>
      <input 
       type="email" 
       value={email}
       onChange={(e) => setEmail(e.target.value)}
       required
       placeholder="Email"
       className="w-full px-4 py-3 bg-white border border-zinc-200 rounded-xl focus:ring-2 focus:ring-teal-500 outline-none text-zinc-900 transition-all shadow-sm"
      />
     </div>

     {/* Phone */}
     <div>
      <label className="block text-sm font-medium text-zinc-700 mb-1">Phone Number *</label>
      <input 
       type="tel" 
       value={phone}
       onChange={(e) => setPhone(e.target.value.replace(/\s+/g, ''))}
       required
       pattern="^(\+\d{1,3})?\d{10}$"
       title="Please enter exactly 10 digits, optionally preceded by a country code (e.g. 9876543210 or +919876543210)"
       placeholder="+911234567890"
       className="w-full px-4 py-3 bg-white border border-zinc-200 rounded-xl focus:ring-2 focus:ring-teal-500 outline-none text-zinc-900 transition-all shadow-sm"
      />
     </div>

     {requiresJobRole && (
      <div>
       <label className="block text-sm font-medium text-zinc-700 mb-1">Job Role <span className="text-red-500">*</span></label>
       <input
        type="text"
        value={jobRole}
        onChange={(e) => setJobRole(e.target.value)}
        required
        placeholder="Job Role"
        className="w-full px-4 py-3 bg-white border border-zinc-200 rounded-xl focus:ring-2 focus:ring-teal-500 outline-none text-zinc-900 transition-all shadow-sm"
       />
      </div>
     )}

     {company.slug === 'krutanic' && (
      <div>
       <label className="block text-sm font-medium text-zinc-700 mb-1">Linkedin Profile Link</label>
       <input
        type="url"
        value={linkedinProfile}
        onChange={(e) => setLinkedinProfile(e.target.value)}
        placeholder="https://www.linkedin.com/in/username"
        className="w-full px-4 py-3 bg-white border border-zinc-200 rounded-xl focus:ring-2 focus:ring-teal-500 outline-none text-zinc-900 transition-all shadow-sm"
       />
      </div>
     )}

     {company.slug === 'iiitb' && (
       <>
         <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
           <div>
            <label className="block text-sm font-medium text-zinc-700 mb-1">Aadhar Card No. <span className="text-red-500">*</span></label>
            <input 
             type="text" 
             value={aadharCard}
             onChange={(e) => setAadharCard(e.target.value)}
             placeholder="XXXX XXXX XXXX"
             className="w-full px-4 py-3 bg-white border border-zinc-200 rounded-xl focus:ring-2 focus:ring-teal-500 outline-none text-zinc-900 transition-all shadow-sm"
             required
            />
           </div>
           <div>
            <label className="block text-sm font-medium text-zinc-700 mb-1">Aadhar Card Upload <span className="text-red-500">*</span></label>
            <input 
             type="file" 
             onChange={(e) => setAadharFile(e.target.files?.[0] || null)}
             className="w-full px-4 py-3 bg-white border border-zinc-200 rounded-xl text-sm file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-teal-50 file:text-teal-700 hover:file:bg-teal-100 cursor-pointer"
             required
            />
           </div>
           <div>
            <label className="block text-sm font-medium text-zinc-700 mb-1">PAN Card No. <span className="text-red-500">*</span></label>
            <input 
             type="text" 
             value={panCard}
             onChange={(e) => setPanCard(e.target.value)}
             placeholder="ABCDE1234F"
             className="w-full px-4 py-3 bg-white border border-zinc-200 rounded-xl focus:ring-2 focus:ring-teal-500 outline-none text-zinc-900 transition-all shadow-sm"
             required
            />
           </div>
           <div>
            <label className="block text-sm font-medium text-zinc-700 mb-1">PAN Card Upload <span className="text-red-500">*</span></label>
            <input 
             type="file" 
             onChange={(e) => setPanFile(e.target.files?.[0] || null)}
             className="w-full px-4 py-3 bg-white border border-zinc-200 rounded-xl text-sm file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-teal-50 file:text-teal-700 hover:file:bg-teal-100 cursor-pointer"
             required
            />
           </div>
         </div>
         <div>
          <label className="block text-sm font-medium text-zinc-700 mb-1">Passport No. <span className="text-red-500">*</span></label>
          <input 
           type="text" 
           value={passportNo}
           onChange={(e) => setPassportNo(e.target.value)}
           placeholder="A1234567"
           className="w-full px-4 py-3 bg-white border border-zinc-200 rounded-xl focus:ring-2 focus:ring-teal-500 outline-none text-zinc-900 transition-all shadow-sm"
           required
          />
         </div>
         <div>
          <label className="block text-sm font-medium text-zinc-700 mb-1">10th Marksheet <span className="text-red-500">*</span></label>
          <input 
           type="file" 
           onChange={(e) => setTenthFile(e.target.files?.[0] || null)}
           className="w-full px-4 py-3 bg-white border border-zinc-200 rounded-xl text-sm file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-teal-50 file:text-teal-700 hover:file:bg-teal-100 cursor-pointer"
           required
          />
         </div>
         <div>
          <label className="block text-sm font-medium text-zinc-700 mb-1">12th Marksheet <span className="text-red-500">*</span></label>
          <input 
           type="file" 
           onChange={(e) => setTwelfthFile(e.target.files?.[0] || null)}
           className="w-full px-4 py-3 bg-white border border-zinc-200 rounded-xl text-sm file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-teal-50 file:text-teal-700 hover:file:bg-teal-100 cursor-pointer"
           required
          />
         </div>
         <div>
          <label className="block text-sm font-medium text-zinc-700 mb-1">University Marksheet <span className="text-red-500">*</span></label>
          <input 
           type="file" 
           onChange={(e) => setUniversityFile(e.target.files?.[0] || null)}
           className="w-full px-4 py-3 bg-white border border-zinc-200 rounded-xl text-sm file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-teal-50 file:text-teal-700 hover:file:bg-teal-100 cursor-pointer"
           required
          />
         </div>
       </>
     )}

     {/* Dropzone */}
     <div>
      <label className="block text-sm font-medium text-zinc-700 mb-1">Resume Upload * (Max 5MB)</label>
      <div 
       {...getRootProps()} 
       className={`mt-1 border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all ${
        isDragActive ? 'border-teal-500 bg-teal-500/5' : 'border-zinc-300 hover:border-teal-400 hover:bg-zinc-50 focus-within:bg-white/5'
       }`}
      >
       <input {...getInputProps()} />
       {file ? (
        <div className="flex flex-col items-center justify-center gap-3">
         <div className="p-3 bg-green-500/10 rounded-full">
          <FileText className="w-8 h-8 text-green-500" />
         </div>
         <div>
          <p className="text-sm font-medium text-zinc-900 ">{file.name}</p>
          <p className="text-xs text-zinc-500 mt-1">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
         </div>
         <button 
          type="button" 
          onClick={(e) => { e.stopPropagation(); setFile(null); }}
          className="mt-2 text-red-500 hover:text-red-600 text-sm font-medium hover:underline flex items-center justify-center gap-1"
         >
          <X className="w-3 h-3" /> Remove File
         </button>
        </div>
       ) : (
        <div className="flex flex-col items-center justify-center gap-3 text-zinc-500">
         <div className="p-4 bg-zinc-100 rounded-full">
          <Upload className="w-8 h-8 opacity-70" />
         </div>
         <p className="text-sm">
          <span className="font-semibold text-teal-600 ">Click to upload</span> or drag and drop
         </p>
         <p className="text-xs opacity-70">
          PDF, DOC, DOCX up to 5MB
         </p>
        </div>
       )}
      </div>
     </div>

     <AnimatePresence>
      {error && (
       <motion.div 
        initial={{ opacity: 0, height: 0 }}
        animate={{ opacity: 1, height: 'auto' }}
        exit={{ opacity: 0, height: 0 }}
        className="bg-red-50 border border-red-200 text-red-600 text-sm p-4 rounded-xl flex flex-row items-center gap-3 mt-4"
       >
        <AlertCircle className="w-5 h-5 shrink-0" />
        <span>{error}</span>
       </motion.div>
      )}
     </AnimatePresence>

     <button
      type="submit"
      disabled={loading || !file}
      className="w-full mt-6 py-4 bg-gradient-to-r from-teal-600 to-emerald-500 hover:from-teal-700 hover:to-emerald-600 text-white rounded-xl font-semibold shadow-lg shadow-teal-500/30 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
     >
      {loading ? (
       <div className="w-6 h-6 border-b-2 border-white rounded-full animate-spin"></div>
      ) : (
       'Submit My Resume →'
      )}
     </button>
    </form>
   </motion.div>
  );
}
