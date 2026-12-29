const root = document.documentElement;
const page = document.body.dataset.page;
const form = document.querySelector('#form');
const statusLine = document.querySelector('#status');
const manual = document.querySelector('#manual');

function setLanguage(lang) {
  root.lang = lang;
  try { localStorage.setItem('globos-language', lang); } catch {}
  const title = page === 'contact' ? ['사업 문의', 'Contact us'] : ['사이트맵', 'Site map'];
  document.title = title[lang === 'ko' ? 0 : 1] + ' | Globos Holdings';
  for (const a of document.querySelectorAll('a[href*="?lang="]:not([hreflang])')) {
    a.search = '?lang=' + lang;
  }
  if (form) {
    statusLine.textContent = '';
    manual.hidden = true;
    manual.value = '';
    form.elements.strategic_intent.setCustomValidity('');
  }
}

if (page === 'contact' || page === 'site-map') {
  const requested = new URLSearchParams(location.search).get('lang');
  let saved;
  try { saved = localStorage.getItem('globos-language'); } catch {}
  setLanguage((requested || saved) === 'en' ? 'en' : 'ko');
  for (const link of document.querySelectorAll('a[hreflang]')) {
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      setLanguage(link.hreflang);
      history.replaceState(null, '', link.search + location.hash);
    });
  }
} else {
  try { localStorage.setItem('globos-language', root.lang); } catch {}
}

if (form) {
  const field = form.elements.strategic_intent;
  const text = (ko, en) => root.lang === 'ko' ? ko : en;
  function draft() {
    field.setCustomValidity(field.value.trim() ? '' : text('문의 내용을 입력해 주세요.', 'Please enter your inquiry.'));
    if (!form.reportValidity()) return '';
    return [...form.querySelectorAll('label')].map(label => {
      const name = label.querySelector('[lang="' + root.lang + '"]').textContent;
      return name + ': ' + label.control.value.trim();
    }).join('\r\n');
  }
  form.addEventListener('input', () => {
    field.setCustomValidity('');
    statusLine.textContent = '';
    manual.hidden = true;
    manual.value = '';
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const body = draft();
    if (!body) return;
    const subject = text('글로보스 사업 문의', 'Globos business inquiry');
    statusLine.textContent = text('메일 앱에서 발송을 완료해 주세요.', 'Finish sending in your email app.');
    // Keep the draft and copy action available even if the browser blocks mail handlers.
    const link = document.createElement('a');
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.href = 'mailto:contact@globos.world?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    link.click();
  });
  document.querySelector('#copy').addEventListener('click', async () => {
    const body = draft();
    if (!body) return;
    try {
      await navigator.clipboard.writeText(body);
      statusLine.textContent = text('문의 내용을 복사했습니다.', 'Inquiry copied.');
    } catch {
      manual.hidden = false;
      manual.value = body;
      manual.select();
      statusLine.textContent = text('선택된 내용을 직접 복사해 주세요.', 'Copy the selected text below.');
    }
  });
}
