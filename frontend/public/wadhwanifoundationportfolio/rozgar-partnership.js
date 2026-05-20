lucide.createIcons();

// ============================================================
// CASE STUDIES DATA & LOGIC
// ============================================================
const candidates = [
  {
    id: 'vg',
    name: 'Vishal Gawade',
    role: 'Operations Analytics / Data Analyst Transition',
    scoreBefore: 45,
    scoreAfter: 90,
    gain: 45,
    avatar: 'VG',
    highlight: 'Repositioned from ops generalist to analytics with SQL, EDA, and dashboard projects.',
    images: {
      compare: 'assets/resumes/vishal_comparision.jpeg',
      before: 'assets/resumes/Vishal_before.jpeg', 
      after: 'assets/resumes/Vishal_after.jpeg',
      download: 'assets/resumes/Vishal_Gawade_Resume.pdf'
    }
  },
  {
    id: 'skp',
    name: 'Sanjiv Kumar Pandey',
    role: 'Backend Engineering / Oracle APEX Specialist',
    scoreBefore: 40,
    scoreAfter: 85,
    gain: 45,
    avatar: 'SK',
    highlight: 'Transformed responsibility bullets to action verbs (Lead, Designed, Built).',
    images: {
      compare: 'assets/resumes/sanjiv_comparision.jpeg',
      before: 'assets/resumes/Sanjiv_before.jpeg', 
      after: 'assets/resumes/Sanjiv_after.jpeg',
      download: 'assets/resumes/Sanjiv_Enhanced_Resume.pdf'
    }
  },
  {
    id: 'ds',
    name: 'Dhiraj Shisat',
    role: 'Engineering Manager / Analytics Repositioning',
    scoreBefore: 48,
    scoreAfter: 86,
    gain: 38,
    avatar: 'DS',
    highlight: 'Repositioned from cloud/cybersecurity (Zero Trust, IAM) to analytics.',
    images: {
      compare: 'assets/resumes/Dhiraj_comparision.jpeg',
      before: 'assets/resumes/Dhiraj_previous.jpeg',
      after: 'assets/resumes/Dhiraj_after.jpeg',
      download: 'assets/resumes/Dhiraj_Enhanced_Resume.pdf'
    }
  }
];

const csContainer = document.getElementById('cs-container');
if(csContainer) {
  candidates.forEach((c) => {
    const html = `
      <div class="cs-card">
        <div class="cs-header">
          <div class="cs-avatar">${c.avatar}</div>
          <div class="cs-meta">
            <h4>${c.name}</h4>
            <p>${c.role}</p>
          </div>
        </div>
        
        <div class="cs-impact-statement">
          ${c.highlight}
        </div>

        <div class="cs-elegant-score">
          <div class="cs-score-block">
            <span class="lbl">Before</span>
            <span class="val">${c.scoreBefore}</span>
          </div>
          
          <div class="cs-score-arrow">
            <i data-lucide="arrow-right" width="20" height="20"></i>
          </div>
          
          <div class="cs-score-block" style="text-align: right;">
            <span class="lbl">After</span>
            <span class="val cs-gain">${c.scoreAfter} <span style="font-size: 12px; font-weight: normal; opacity: 0.8;">(+${c.gain})</span></span>
          </div>
        </div>

        <button class="cs-view-btn cs-image-trigger" data-img="${c.images.compare}">
          <i data-lucide="scan-line" width="14" height="14"></i>
          View Transformation
        </button>
      </div>
    `;
    csContainer.insertAdjacentHTML('beforeend', html);
  });

  lucide.createIcons();

  // Lightbox Logic
  const lb = document.getElementById('cs-lightbox');
  const lbImg = document.getElementById('cs-lb-img');
  const lbClose = document.getElementById('cs-lb-close');
  
  document.querySelectorAll('.cs-image-trigger').forEach(btn => {
    btn.addEventListener('click', () => { 
      lbImg.src = btn.dataset.img; 
      lb.classList.add('open'); 
    });
  });
  
  lbClose.addEventListener('click', () => lb.classList.remove('open'));
  lb.addEventListener('click', e => { if(e.target === lb) lb.classList.remove('open'); });
}

// ============================================================
// RESULTS SECTION — Before/After Tabs + Popup
// ============================================================
(function() {
  const resData = {
    ds: { name:'Dhiraj Shisat', role:'Engineering Manager / Analytics', scoreBefore:48, scoreAfter:86, gain:38,
      imgBefore:'assets/resumes/Dhiraj_previous.jpeg', imgAfter:'assets/resumes/Dhiraj_after.jpeg',
      dlBefore:'assets/resumes/Dhiraj_Shisat_resume_Before.pdf', dlAfter:'assets/resumes/Dhiraj_Enhanced_Resume.pdf',
      problems:['Cloud & cybersecurity focus','General management bullets','No specific analytics tools listed'],
      improvements:['Dedicated analytics projects added','Clear KPI reporting metrics','A/B testing methodologies'] },
    vg: { name:'Vishal Gawade', role:'Operations Analytics / Data Analyst Transition', scoreBefore:45, scoreAfter:90, gain:45,
      imgBefore:'assets/resumes/Vishal_before.jpeg', imgAfter:'assets/resumes/Vishal_after.jpeg', 
      dlBefore:'assets/resumes/VISHAL_before.pdf', dlAfter:'assets/resumes/Vishal_Gawade_Resume.pdf',
      problems:['Operations generalist focus','No data analytics projects','Missing SQL/Python keywords'],
      improvements:['Clear Data Analyst transition','Added Business Ops Dashboard','Added Data Cleaning Pipeline'] },
    skp: { name:'Sanjiv Kumar Pandey', role:'Backend Engineering / Oracle APEX', scoreBefore:40, scoreAfter:85, gain:45,
      imgBefore:'assets/resumes/Sanjiv_before.jpeg', imgAfter:'assets/resumes/Sanjiv_after.jpeg', 
      dlBefore:'assets/resumes/Sanjiv Kumar Pandey.pdf', dlAfter:'assets/resumes/Sanjiv_Enhanced_Resume.pdf',
      problems:['Passive responsibility bullets','Lacked quantifiable metrics','Missing core backend keywords'],
      improvements:['Action verbs (Lead, Built)','25% less debugging time','20% incident reduction'] }
  };

  let activeCandidate = 'ds';

  function renderResults(id) {
    const d = resData[id];
    if(!d) return;
    document.getElementById('res-score-before').textContent = 'ATS ' + d.scoreBefore;
    document.getElementById('res-score-after').textContent = 'ATS ' + d.scoreAfter;
    document.getElementById('res-lift-num').textContent = '+' + d.gain;
    document.getElementById('res-track-before').textContent = d.scoreBefore;
    document.getElementById('res-track-after').textContent = d.scoreAfter;
    document.getElementById('res-img-before').src = d.imgBefore;
    document.getElementById('res-img-after').src = d.imgAfter;
    document.getElementById('res-problems').innerHTML = d.problems.map(p=>`<div class="res-prob-item"><i data-lucide="x-circle" width="16" height="16"></i><span>${p}</span></div>`).join('');
    document.getElementById('res-improvements').innerHTML = d.improvements.map(i=>`<div class="res-impr-item"><i data-lucide="check-circle" width="16" height="16"></i><span>${i}</span></div>`).join('');
    const fillBefore = document.getElementById('res-fill-before');
    const fillAfter = document.getElementById('res-fill-after');
    fillBefore.style.setProperty('--tw', d.scoreBefore + '%');
    fillAfter.style.setProperty('--tw', d.gain + '%');
    const track = document.querySelector('.res-score-track-wrap');
    if(track){
      track.classList.remove('visible');
      void track.offsetWidth;
      track.classList.add('visible');
    }
    lucide.createIcons();
  }

  document.querySelectorAll('.res-tab').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.res-tab').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeCandidate = btn.dataset.candidate;
      renderResults(activeCandidate);
    });
  });

  const popup = document.getElementById('res-popup');
  const popupImg = document.getElementById('res-popup-img');
  const popupTag = document.getElementById('res-popup-tag');
  const popupName = document.getElementById('res-popup-name');
  const popupRole = document.getElementById('res-popup-role');
  const popupDl = document.getElementById('res-popup-dl');
  const popupClose = document.getElementById('res-popup-close');

  function openPopup(type) {
    const d = resData[activeCandidate];
    const isBefore = type === 'before';
    popupImg.src = isBefore ? d.imgBefore : d.imgAfter;
    popupTag.textContent = isBefore ? 'BEFORE' : 'AFTER';
    popupTag.className = 'res-popup-tag ' + (isBefore ? 'tag-before' : 'tag-after');
    popupName.textContent = d.name;
    popupRole.textContent = d.role;
    popupDl.href = isBefore ? d.dlBefore : d.dlAfter;
    popup.classList.add('open');
    document.body.style.overflow = 'hidden';
    lucide.createIcons();
  }

  function closePopup() {
    popup.classList.remove('open');
    document.body.style.overflow = '';
    setTimeout(() => { popupImg.src = ''; }, 300);
  }

  const tb = document.getElementById('res-thumb-before');
  const ta = document.getElementById('res-thumb-after');
  if(tb && ta) {
    tb.addEventListener('click', () => openPopup('before'));
    ta.addEventListener('click', () => openPopup('after'));
  }
  if(popupClose) popupClose.addEventListener('click', closePopup);
  if(popup) popup.addEventListener('click', e => { if(e.target === popup) closePopup(); });
  document.addEventListener('keydown', e => { if(e.key === 'Escape') closePopup(); });

  const trackWrap = document.querySelector('.res-score-track-wrap');
  if(trackWrap) {
    new IntersectionObserver(entries => {
      entries.forEach(e => { if(e.isIntersecting){ e.target.classList.add('visible'); } });
    }, { threshold: 0.4 }).observe(trackWrap);
  }

  renderResults('ds');
})();

// ============================================================
// LIVE ACTIVITY COUNTER (Hero small text)
// ============================================================
(function initLiveCounter() {
  const countEl = document.getElementById('dynamic-resume-count');
  if (!countEl) return;

  let currentCount = Math.floor(Math.random() * (24 - 12 + 1)) + 12;
  countEl.textContent = currentCount;
  
  setInterval(() => {
    if(Math.random() > 0.4) { 
      currentCount += Math.floor(Math.random() * 2) + 1; 
      countEl.textContent = currentCount;
      
      countEl.style.color = 'var(--primary)';
      countEl.style.transform = 'scale(1.2)';
      
      setTimeout(() => {
        countEl.style.color = '';
        countEl.style.transform = '';
      }, 400);
    }
  }, 8000); 
})();

// ============================================================
// LIVE ATS SCORE COUNTER (10,000+)
// ============================================================
(function initLiveAtsCounter() {
  const atsCountEl = document.getElementById('live-ats-count');
  if (!atsCountEl) return;

  let atsCount = 10042; 
  atsCountEl.textContent = atsCount.toLocaleString() + "+";
  
  setInterval(() => {
    if(Math.random() > 0.3) { 
      atsCount += Math.floor(Math.random() * 3) + 1; 
      atsCountEl.textContent = atsCount.toLocaleString() + "+";
      
      atsCountEl.style.color = 'var(--ring)';
      atsCountEl.style.transform = 'scale(1.05)';
      
      setTimeout(() => {
        atsCountEl.style.color = '';
        atsCountEl.style.transform = '';
      }, 300);
    }
  }, 4500); 
})();

// ============================================================
// DARK MODE TOGGLE
// ============================================================
const html = document.documentElement;
const toggleBtn = document.getElementById('theme-toggle');
const stored = localStorage.getItem('theme');

let dark = stored === 'dark' || (!stored && true); 

function applyTheme(){
  html.setAttribute('data-theme', dark ? 'dark' : 'light');
  if(toggleBtn) {
    toggleBtn.innerHTML = dark
      ? '<i data-lucide="sun" width="18" height="18"></i>'
      : '<i data-lucide="moon" width="18" height="18"></i>';
    lucide.createIcons(); 
  }
}
applyTheme();

if(toggleBtn) {
  toggleBtn.addEventListener('click',()=>{
    dark = !dark;
    localStorage.setItem('theme', dark ? 'dark' : 'light');
    applyTheme();
  });
}

// ============================================================
// HAMBURGER MENU
// ============================================================
const drawer = document.getElementById('mobile-drawer');
const ham = document.getElementById('hamburger-btn');
if(drawer && ham) {
  drawer.classList.add('show');
  ham.addEventListener('click',()=>{drawer.classList.toggle('open');ham.classList.toggle('active');});
  drawer.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{drawer.classList.remove('open');ham.classList.remove('active');}));
}

// ============================================================
// INTERSECTION OBSERVER — FADE-UP
// ============================================================
const observer = new IntersectionObserver((entries)=>{
  entries.forEach(e=>{
    if(e.isIntersecting){e.target.classList.add('visible');observer.unobserve(e.target);}
  });
},{threshold:0.12});
document.querySelectorAll('.animate').forEach(el=>observer.observe(el));