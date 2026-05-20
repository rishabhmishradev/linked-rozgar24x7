import { Helmet } from 'react-helmet-async';

interface SEOProps {
  title: string;
  description: string;
  keywords: string;
  url: string;
  image: string;
  author?: string;
  type?: 'website' | 'article';
  jsonLd?: {
    [key: string]: any;
  }[];
}

const SEO = ({
  title,
  description,
  keywords,
  url,
  image,
  author = 'ROZGAR 24X7',
  type = 'website',
  jsonLd = [],
}: SEOProps) => {
  const canonicalUrl = url.startsWith('http') ? url : `https://www.rozgar24x7.com${url}`;
  const imageUrl = image.startsWith('http') ? image : `https://www.rozgar24x7.com${image}`;

  return (
    <Helmet>
      {/* ──────────────────────────────────────────────────── */}
      {/* CORE META TAGS */}
      {/* ──────────────────────────────────────────────────── */}
      <title>{title}</title>
      <meta name="description" content={description} />
      <meta name="keywords" content={keywords} />
      <link rel="canonical" href={canonicalUrl} />
      <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
      <meta name="author" content={author} />
      <meta name="language" content="English, Hindi" />
      <meta name="revisit-after" content="7 days" />
      <meta name="rating" content="general" />
      <meta name="distribution" content="global" />
      
      {/* Geographic Meta Tags - India focused */}
      <meta name="geo.region" content="IN" />
      <meta name="geo.placename" content="India" />
      <meta name="ICBM" content="20.5937, 78.9629" />
      
      {/* Additional SEO Meta Tags */}
      <meta name="format-detection" content="telephone=no" />
      <meta httpEquiv="X-UA-Compatible" content="IE=edge" />
      <meta name="apple-mobile-web-app-capable" content="yes" />
      <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />

      {/* ──────────────────────────────────────────────────── */}
      {/* OPEN GRAPH (FACEBOOK, LINKEDIN, WHATSAPP) */}
      {/* ──────────────────────────────────────────────────── */}
      <meta property="og:type" content={type} />
      <meta property="og:url" content={canonicalUrl} />
      <meta property="og:title" content={title} />
      <meta property="og:description" content={description} />
      <meta property="og:image" content={imageUrl} />
      <meta property="og:image:width" content="1200" />
      <meta property="og:image:height" content="630" />
      <meta property="og:image:type" content="image/png" />
      <meta property="og:site_name" content="ROZGAR 24X7" />
      <meta property="og:locale" content="en_IN" />
      
      {/* ──────────────────────────────────────────────────── */}
      {/* TWITTER CARD */}
      {/* ──────────────────────────────────────────────────── */}
      <meta name="twitter:card" content="summary_large_image" />
      <meta name="twitter:site" content="@rozgar24x7" />
      <meta name="twitter:creator" content="@rozgar24x7" />
      <meta name="twitter:title" content={title} />
      <meta name="twitter:description" content={description} />
      <meta name="twitter:image" content={imageUrl} />
      <meta name="twitter:domain" content="www.rozgar24x7.com" />

      {/* ──────────────────────────────────────────────────── */}
      {/* MOBILE & APP META TAGS */}
      {/* ──────────────────────────────────────────────────── */}
      <meta name="mobile-web-app-capable" content="yes" />
      <meta name="apple-mobile-web-app-capable" content="yes" />
      <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
      <meta name="apple-mobile-web-app-title" content="Rozgar24x7" />
      <meta name="theme-color" content="#2563EB" />
      <meta name="msapplication-TileColor" content="#2563EB" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />

      {/* ──────────────────────────────────────────────────── */}
      {/* STRUCTURED DATA (JSON-LD) */}
      {/* ──────────────────────────────────────────────────── */}
      {jsonLd.map((schema, index) => (
        <script
          key={index}
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify(schema),
          }}
        />
      ))}
    </Helmet>
  );
};

export default SEO;
