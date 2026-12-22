(function(){
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Mobile menu: About and FAQ stay reachable under 980px. Tap targets stay at least 44px.
  var nav = document.querySelector('.nav');
  var toggle = nav && nav.querySelector('.nav__toggle');
  var menu = document.getElementById('nav-menu');
  function setMenu(open){
    if (!nav || !toggle) return;
    nav.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    toggle.textContent = open ? 'Close' : 'Menu';
  }
  if (toggle && menu){
    toggle.addEventListener('click', function(){ setMenu(!nav.classList.contains('is-open')); });
    menu.addEventListener('click', function(ev){ if (ev.target.closest('a')) setMenu(false); });
    document.addEventListener('keydown', function(ev){ if (ev.key === 'Escape') setMenu(false); });
    document.addEventListener('click', function(ev){
      if (nav.classList.contains('is-open') && !nav.contains(ev.target)) setMenu(false);
    });
  }
  // stagger index for split words
  document.querySelectorAll('.hero__name, .titlecard__title, .pkhero__title').forEach(function(h){
    h.querySelectorAll('.w > span').forEach(function(s,i){ s.style.setProperty('--i', i); });
  });
  // scroll reveal
  var items = document.querySelectorAll('.reveal');
  if (!reduce && 'IntersectionObserver' in window){
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(e){ if (e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target); } });
    }, {rootMargin: '0px 0px -8% 0px', threshold: 0.01});
    items.forEach(function(el){ io.observe(el); });
  } else {
    items.forEach(function(el){ el.classList.add('in'); });
  }
  // smooth scroll for the scroll cue
  var cue = document.querySelector('.scrollcue');
  if (cue) cue.addEventListener('click', function(ev){
    var t = document.getElementById('work'); if (!t) return;
    ev.preventDefault(); t.scrollIntoView({behavior: reduce ? 'auto' : 'smooth'});
  });
  // in-page anchors on the home page scroll; other internal page links fade out first
  document.addEventListener('click', function(ev){
    var a = ev.target.closest('a[href]');
    if (!a || ev.metaKey || ev.ctrlKey || ev.shiftKey || a.target) return;
    var href = a.getAttribute('href');
    // internal page links: "./" (home), "./#work", "contact", "nswp" (or "nswp.html" in the preview).
    // Skip external/mailto links, same-page "#..." anchors and files such as .pdf or .webp.
    if (/^([a-z][a-z0-9+.-]*:|\/\/|#)/i.test(href)) return;
    if (/\.(?!html$)[a-z0-9]+$/i.test(href.split(/[?#]/)[0])) return;
    var onHome = document.body.classList.contains('page-home');
    if (onHome && /^(\.\/|index(\.html)?)#/.test(href)){
      var t = document.getElementById(href.split('#')[1]);
      if (t){ ev.preventDefault(); t.scrollIntoView({behavior: reduce ? 'auto' : 'smooth'}); }
      return;
    }
    if (reduce) return;
    ev.preventDefault();
    document.body.classList.add('leaving');
    setTimeout(function(){ location.href = a.href; }, 260);
  });
  // returning via back/forward cache: clear the fade-out state
  window.addEventListener('pageshow', function(){ document.body.classList.remove('leaving'); });
  // Hash jumps such as contact#book can land short if layout above the target is still settling.
  if (location.hash){
    var hashed = document.getElementById(location.hash.slice(1));
    if (hashed){
      var jump = function(){ hashed.scrollIntoView({behavior: 'auto', block: 'start'}); };
      window.addEventListener('load', jump);
      setTimeout(jump, 350);
    }
  }
})();
// contact form: posts to Formspree when the form has data-thanks (FORMSPREE_ID set in build.py),
// otherwise builds a mailto: link. Either way the visible email address stays as a fallback.
(function(){
  var form = document.getElementById('contact-form');
  if (!form) return;
  var status = document.getElementById('form-status');
  var btn = form.querySelector('button[type="submit"]');
  var TO = 'hello@madebyamar.co';
  var thanks = form.getAttribute('data-thanks');
  // Links from /marketing-packages carry ?package=<key>: preselect that package and tick "Monthly marketing support".
  var pkg = (location.search.match(/[?&]package=([\w-]+)/) || [])[1];
  var sel = document.getElementById('f-package');
  if (pkg && sel){
    var opt = sel.querySelector('option[data-key="' + pkg + '"]');
    if (opt){
      sel.value = opt.value;
      var box = form.querySelector('input[name="needs"][value="Monthly marketing support"]');
      if (box) box.checked = true;
    }
  }
  var banner = document.getElementById('pkg-banner');
  if (pkg && banner && sel){
    var chosen = sel.querySelector('option[data-key="' + pkg + '"]');
    if (chosen){
      banner.hidden = false;
      banner.textContent = 'Selected package: ' + chosen.value.replace(/\s*\(\$[\d,]+\/month\)\s*$/, '');
    }
  }
  function fail(msg){
    status.className = 'form__status err';
    // Built as text + one link, so an error message from the server can't inject markup.
    var a = document.createElement('a'); a.href = 'mailto:' + TO; a.textContent = TO;
    status.textContent = msg.trim() + ' You can also write to ';
    status.appendChild(a); status.appendChild(document.createTextNode('.'));
  }
  form.addEventListener('submit', function(ev){
    ev.preventDefault();
    var bad = null;
    ['f-name','f-email','f-msg'].forEach(function(id){
      var el = document.getElementById(id);
      var ok = el.value.trim() !== '' && (el.type !== 'email' || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(el.value.trim()));
      el.setAttribute('aria-invalid', ok ? 'false' : 'true');
      if (!ok && !bad) bad = el;
    });
    if (bad){ status.className = 'form__status err'; status.textContent = 'Please fill in your name, a valid email and a short message.'; bad.focus(); return; }
    var d = new FormData(form);
    var needs = d.getAll('needs');
    var subject = (d.get('package') ? 'New retainer inquiry (' + d.get('package') + ') from ' : 'New project inquiry from ') + d.get('name') + (d.get('organization') ? ' (' + d.get('organization') + ')' : '');
    if (thanks){
      if (d.get('_gotcha')){ location.href = thanks; return; }   // bot filled the honeypot
      d.set('_subject', subject);
      d.delete('needs'); d.set('needs', needs.join(', '));
      btn.disabled = true; status.className = 'form__status'; status.textContent = 'Sending\u2026';
      fetch(form.action, {method: 'POST', body: d, headers: {'Accept': 'application/json'}})
        .then(function(r){ return r.json().catch(function(){ return {}; }).then(function(j){ return {ok: r.ok, j: j}; }); })
        .then(function(res){
          if (res.ok){ location.href = thanks; return; }
          var errs = (res.j && res.j.errors || []).map(function(e){ return e.message; }).join(' ');
          btn.disabled = false; fail('Sorry, that didn\u2019t send. ' + (errs ? errs + ' ' : ''));
        })
        .catch(function(){ btn.disabled = false; fail('Sorry, that didn\u2019t send. Check your connection and try again.'); });
      return;
    }
    var body = 'Name: ' + d.get('name') + '\nEmail: ' + d.get('email') +
      (d.get('organization') ? '\nOrganization: ' + d.get('organization') : '') +
      (d.get('package') ? '\nPackage: ' + d.get('package') : '') +
      (needs.length ? '\nNeeds: ' + needs.join(', ') : '') +
      (d.get('budget') ? '\nBudget: ' + d.get('budget') : '') +
      (d.get('timeline') ? '\nTimeline: ' + d.get('timeline') : '') + '\n\n' + d.get('message');
    var href = 'mailto:' + TO + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    var a = document.createElement('a'); a.href = href; a.target = '_top'; a.rel = 'noopener';
    document.body.appendChild(a); a.click(); a.remove();
    status.className = 'form__status';
    status.innerHTML = 'Your email app should open with the message ready to send. Nothing happened? <a target="_top" href="' + href.replace(/"/g,'&quot;') + '">Open it here</a> or write to <a href="mailto:' + TO + '">' + TO + '</a>.';
  });
})();

// Calendly booking embed: a plain iframe, created only when the section nears the viewport
// so the contact page stays fast. Without JS the fallback link inside .book__frame shows.
(function(){
  var box = document.querySelector('[data-calendly]');
  if (!box) return;
  function load(){
    if (box.classList.contains('loaded') || box.classList.contains('loading')) return;
    box.classList.add('loading');
    var u = box.getAttribute('data-calendly');
    var f = document.createElement('iframe');
    f.src = u + (u.indexOf('?') < 0 ? '?' : '&') + 'embed_type=Inline&embed_domain=' + encodeURIComponent(location.hostname || 'localhost');
    f.title = 'Book a free 30-minute call with Amar on Calendly';
    f.loading = 'lazy';
    f.onload = function(){
      box.classList.add('loaded');
      box.classList.remove('loading');
      // Calendly Basic ignores embed colour params, so the iframe stays light.
      // Invert it; hue-rotate keeps hues, and CSS lighten lifts the black onto #232323.
      box.classList.add('book__frame--invert');
    };
    box.appendChild(f);
  }
  // A finished booking goes to /booked, so bookings count as page views in analytics.
  var booked = box.getAttribute('data-booked');
  window.addEventListener('message', function(ev){
    if (!booked || !/(^|\.)calendly\.com$/.test((ev.origin || '').replace(/^https?:\/\//, ''))) return;
    if (ev.data && ev.data.event === 'calendly.event_scheduled') setTimeout(function(){ location.href = booked; }, 1500);
  });
  if ('IntersectionObserver' in window){
    var io = new IntersectionObserver(function(es){
      if (es.some(function(e){ return e.isIntersecting; })){ io.disconnect(); load(); }
    }, {rootMargin: '600px 0px'});
    io.observe(box);
  } else load();
})();

// Sticky "Book a call" pill on home, packages and case studies (CSS shows it on narrow screens only).
// Hidden while a section that already has a booking button is on screen.
(function(){
  var pill = document.querySelector('.stickycta');
  if (!pill || !('IntersectionObserver' in window)) return;
  var vis = {};
  var watch = ['.titlecard', '.hero', '.pitch', '.endcta', '.footer'].map(function(s){ return document.querySelector(s); }).filter(Boolean);
  var io = new IntersectionObserver(function(es){
    es.forEach(function(e){ vis[e.target.className.split(' ')[0]] = e.isIntersecting; });
    var on = !Object.keys(vis).some(function(k){ return vis[k]; });
    pill.classList.toggle('show', on);
    pill.setAttribute('aria-hidden', on ? 'false' : 'true');
    pill.tabIndex = on ? 0 : -1;
  });
  watch.forEach(function(el){ io.observe(el); });
})();
