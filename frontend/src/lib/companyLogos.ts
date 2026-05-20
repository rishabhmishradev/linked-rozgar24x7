import inttrvu_logo from '@/components/improve/inttrvu_logo.png';
import tcs_logo from '@/components/improve/tcs_logo.png';
import Cipher_Schools_logo from '@/components/improve/Cipher_Schools_logo.png';
import innovit_technologies_logo from '@/components/improve/Innovit_technologies_logo.png';
import iitp_logo from '@/components/improve/iitp-logo-2.png';
import iiitb_logo from '@/components/improve/iiitb_logo.png';
import krutanic_logo from '@/components/improve/krutanic_logo.png';

// Map of company slug -> imported logo URL
// Add new company slugs here when onboarding new clients
export const companyLogoMap: Record<string, string> = {
  inttrvu: inttrvu_logo,
  iitp: iitp_logo,
  tcs: tcs_logo,
  cipher_school: Cipher_Schools_logo,
  innovit_technologies: innovit_technologies_logo,
  iiitb: iiitb_logo,
  krutanic: krutanic_logo,
};

export function getCompanyLogo(slug: string): string | null {
  return companyLogoMap[slug.toLowerCase()] ?? null;
}
