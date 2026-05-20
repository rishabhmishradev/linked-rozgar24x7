import { useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Outlet, useLocation } from 'react-router-dom';
import { Toaster } from 'sonner';
import { AuthProvider } from '@/lib/auth-context';
import { deriveRouteGroup, extractCompanySlug, trackEngagementEvent } from '@/lib/engagement';
import { ThemeProvider } from '@/components/theme-provider';

// Import pages
import HomePage from '@/app/page';
import AtsAnalysisPage from '@/app/ats-analysis/page';
import CandidateDashboardPage from '@/app/candidate-dashboard/page';
import PricingPage from '@/app/pricing/page'; // keep if needed
import AboutPage from '@/app/about/page';
import LinkedinOptimizerPage from '@/app/linkedin-optimizer/page';

// Layouts
import DashboardLayout from '@/app/dashboard/layout';

// Profile content
import ProfilePage from '@/app/profile/page';

// Improve feature
import UploadPage from '@/app/improve/UploadPage';
import CompanyDashboard from '@/app/improve/CompanyDashboard';
import AdminDashboard from '@/app/improve/AdminDashboard';
import { CompanyAuthProvider } from '@/hooks/useCompanyAuth';

// Layout Wrapper
function DashboardLayoutWrapper() {
  return (
    <DashboardLayout>
      <Outlet />
    </DashboardLayout>
  );
}

function AnalyticsRouteTracker() {
  const location = useLocation();

  useEffect(() => {
    trackEngagementEvent({
      eventName: "page_view",
      pagePath: location.pathname,
      routeGroup: deriveRouteGroup(location.pathname),
      companySlug: extractCompanySlug(location.pathname),
      metadata: {
        has_query: Boolean(location.search),
      },
    });
  }, [location.pathname, location.search]);

  return null;
}

function ScrollToTop() {
  const location = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [location.pathname]);
  return null;
}

import WadhwaniPortfolioPage from '@/app/wadhwanifoundationportfolio/page';


export default function App() {
  return (
    <ThemeProvider defaultTheme="dark" storageKey="vite-ui-theme">
      <AuthProvider>
        <Router>
        <ScrollToTop />
        <AnalyticsRouteTracker />
        <Routes>

          {/* Public Routes */}
          <Route path="/" element={<HomePage />} />
          <Route path="/ats-analysis" element={<AtsAnalysisPage />} />
          <Route path="/candidate-dashboard" element={<CandidateDashboardPage />} />
          <Route path="/pricing" element={<PricingPage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="/linkedin-optimizer" element={<LinkedinOptimizerPage />} />
          
          <Route path="/wadhwanifoundationportfolio" element={<WadhwaniPortfolioPage />} />

          {/* Authenticated App Routes */}
          <Route element={<DashboardLayoutWrapper />}>
            <Route path="/profile" element={<ProfilePage />} />
          </Route>

          {/* Improve Feature Routes */}
          <Route path="/improve/admin" element={<AdminDashboard />} />

          {/* Company Protected Routes */}
          <Route element={<CompanyAuthProvider><Outlet /></CompanyAuthProvider>}>
            <Route path="/improve/dashboard" element={<CompanyDashboard />} />
          </Route>

          {/* Dynamic Upload Page */}
          <Route path="/improve/:companySlug" element={<UploadPage />} />

          {/* 404 Fallback */}
          <Route path="*" element={<div>404 Not Found</div>} />

        </Routes>
      </Router>

        <Toaster
          position="bottom-right"
          toastOptions={{ className: 'border shadow-lg text-foreground bg-background' }}
        />
      </AuthProvider>
    </ThemeProvider>
  );
}
