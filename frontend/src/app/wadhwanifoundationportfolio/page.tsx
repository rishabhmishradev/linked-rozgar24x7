import React, { useEffect, useState } from 'react';

export default function WadhwaniPortfolioPage() {
  const [htmlContent, setHtmlContent] = useState('');

  useEffect(() => {
    // Fetch the raw HTML content from the text file to avoid server routing conflicts
    fetch('/wadhwanifoundationportfolio/wadhwani-template.txt')
      .then(response => response.text())
      .then(html => {
        // Patch anchor links to prevent iframe navigation glitches
        const patchedHtml = html.replace('</body>', `
          <script>
            document.querySelectorAll('a[href^="#"]').forEach(anchor => {
              anchor.addEventListener('click', function (e) {
                e.preventDefault();
                const targetId = this.getAttribute('href').substring(1);
                const targetEl = document.getElementById(targetId);
                if(targetEl) {
                  targetEl.scrollIntoView({ behavior: 'smooth' });
                }
              });
            });
          </script>
        </body>`);
        setHtmlContent(patchedHtml);
      })
      .catch(err => console.error("Failed to load portfolio template:", err));
  }, []);

  if (!htmlContent) {
    return <div style={{ height: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>Loading...</div>;
  }

  return (
    <iframe
      title="Wadhwani Foundation Portfolio"
      srcDoc={htmlContent}
      style={{
        width: '100%',
        height: '100%',
        border: 'none',
        display: 'block',
        margin: 0,
        padding: 0,
        overflow: 'hidden',
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        zIndex: 9999
      }}
    />
  );
}
