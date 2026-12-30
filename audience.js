// No cross-site identifier. Only consenting browsers remember a Toronto date.
(() => {
  const strings = {
    en: ['Visit preferences', 'Exclude this browser from visit and download counts', 'Help count first and returning browsers', 'Optional. Save the last visit date on this device to recognize a return within 30 days. Send only first or returning to GoatCounter once per Toronto day. No visitor ID. Clearing storage resets this choice.', 'Changes apply to future visits.'],
    fr: ['Préférences de visite', 'Exclure ce navigateur des visites et téléchargements', 'Compter les nouveaux navigateurs et ceux qui reviennent', 'Facultatif. La date enregistrée ici permet de reconnaître un retour sous 30 jours. Seule la catégorie est envoyée à GoatCounter une fois par jour (heure de Toronto), sans identifiant. Effacer les données réinitialise ce choix.', 'Les modifications concernent les prochaines visites.'],
    es: ['Preferencias de visitas', 'Excluir este navegador de las visitas y descargas', 'Ayudar a contar los navegadores nuevos y recurrentes', 'Opcional. Guarda aquí la fecha de la última visita para reconocer un regreso en 30 días. Solo se envía la categoría a GoatCounter una vez por día (hora de Toronto), sin identificador. Borrar los datos restablece esta opción.', 'Los cambios se aplican a futuras visitas.']
  }[document.documentElement.lang] || null;
  const pref = location.hash === '#visit-preferences';
  const robot = navigator.webdriver || /bot\b|spider|crawler|headless|lighthouse|pagespeed|facebookexternalhit|preview\b/i.test(navigator.userAgent);
  const read = k => { try { return localStorage.getItem(k); } catch { return null; } };
  const save = (k,v) => { try { if (v) localStorage.setItem(k,v); else localStorage.removeItem(k); return true; } catch { return false; } };
  const excluded = () => read('skipgc') === 't';
  const opted = () => read('ga-cohort') === 'yes';
  window.getteraidCounts = e => {
    if (robot || excluded() || !e.isTrusted) return false;
    try { if (window.goatcounter?.filter?.()) return false; } catch {}
    return true;
  };
  function cohort() {
    const gc = window.goatcounter;
    if (!opted() || excluded() || robot || !gc?.count || gc.filter?.() || document.hidden) return;
    const date = new Date().toLocaleDateString("sv-SE",{timeZone:"America/Toronto"}), last = read('ga-last');
    if (date === last) return;
    const age = (Date.parse(date)-Date.parse(last))/86400000;
    const kind = age > 0 && age <= 30 ? 'return' : 'first';
    if (save('ga-last',date)) gc.count({path:'ga-browser-'+kind, title:'Browser '+kind, event:true});
  }
  if (pref && strings) {
    const box = document.createElement('details');
    box.id = 'visit-preferences';
    box.style.cssText = 'max-width:640px;margin:22px auto 0;padding:0 22px;font-size:14px';
    const summary = document.createElement('summary');
    summary.textContent = strings[0];
    summary.style.cursor = 'pointer';
    box.append(summary);
    function control(label, checked) {
      const line = document.createElement('label'), input = document.createElement('input');
      line.style.cssText = 'display:block;margin:12px 0';
      input.type = 'checkbox';
      input.checked = checked;
      line.append(input,' '+label);
      box.append(line);
      return input;
    }
    const skip = control(strings[1],excluded()), consent = control(strings[2],opted());
    consent.disabled = skip.checked;
    const info = document.createElement('p');
    info.textContent = strings[3]+' '+strings[4];
    box.append(info);
    document.querySelector('footer').append(box);
    const sync = () => {
      skip.checked = excluded();
      consent.disabled = skip.checked;
      consent.checked = opted();
    };
    skip.onchange = () => {
      save('skipgc',skip.checked ? 't' : '');
      if (excluded()) { save('ga-cohort',''); save('ga-last',''); }
      sync();
    };
    consent.onchange = () => {
      save('ga-cohort',consent.checked ? 'yes' : '');
      if (!consent.checked) save('ga-last','');
      sync();
      cohort();
    };
    addEventListener('storage',sync);
    box.open = true;
    box.scrollIntoView();
  }
  if (robot || pref || excluded()) return;
  const script = document.createElement('script');
  script.dataset.goatcounter = 'https://getteraid.goatcounter.com/count';
  script.src = 'https://gc.zgo.at/count.js';
  script.onload = cohort;
  document.addEventListener('visibilitychange',cohort);
  document.head.append(script);
})();
