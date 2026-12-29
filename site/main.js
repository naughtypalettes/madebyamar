// Colours and menu. The theme is applied before first paint by the inline script in <head>
// (build.py, THEME_JS); this only handles the picker. Themes are defined in styles.css.
(function(){
  var root = document.documentElement;
  var menu = document.querySelector('.menu');
  if (!menu) return;
  var btn = menu.querySelector('.menu__btn'), panel = document.getElementById('menu-panel');
  var swatches = menu.querySelectorAll('[data-set-theme]');
  function mark(){
    swatches.forEach(function(s){ s.setAttribute('aria-pressed', s.getAttribute('data-set-theme') === root.getAttribute('data-theme') ? 'true' : 'false'); });
  }
  function open(on){ panel.hidden = !on; btn.setAttribute('aria-expanded', on ? 'true' : 'false'); }
  btn.addEventListener('click', function(){ open(panel.hidden); });
  swatches.forEach(function(s){
    s.addEventListener('click', function(){
      var t = s.getAttribute('data-set-theme');
      root.setAttribute('data-theme', t);
      try { localStorage.setItem('mba-theme', t); } catch (e) {}
      mark();
    });
  });
  panel.addEventListener('click', function(ev){ if (ev.target.closest('a')) open(false); });
  document.addEventListener('click', function(ev){ if (!menu.contains(ev.target)) open(false); });
  document.addEventListener('keydown', function(ev){ if (ev.key === 'Escape' && !panel.hidden){ open(false); btn.focus(); } });
  mark();
})();

// Swipe carousel (.snap): the browser does the swiping, this adds the arrows.
document.querySelectorAll('.snap').forEach(function(row){
  var btns = row.parentNode.querySelectorAll('[data-snap]');
  function mark(){
    btns.forEach(function(b){
      b.disabled = Number(b.getAttribute('data-snap')) < 0 ? row.scrollLeft < 4 : row.scrollLeft > row.scrollWidth - row.clientWidth - 4;
    });
  }
  btns.forEach(function(b){
    b.addEventListener('click', function(){
      var step = row.children[1].offsetLeft - row.children[0].offsetLeft;
      var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
      row.scrollBy({left: step * Number(b.getAttribute('data-snap')), behavior: calm ? 'auto' : 'smooth'});
    });
  });
  row.addEventListener('scroll', mark, {passive: true});
  window.addEventListener('resize', mark);
  mark();
});

// The FAQ moved from home to /contact, so old /#faq links go there.
if (location.hash === '#faq' && document.body.classList.contains('page-home')){
  var faqLink = document.querySelector('.foot a[href$="#faq"]');
  if (faqLink) location.replace(faqLink.href);
}

// Links such as #addons and #compare point at a closed <details>: open it.
(function(){
  function show(){
    var el = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
    if (el && el.tagName === 'DETAILS'){ el.open = true; el.scrollIntoView(); }
  }
  window.addEventListener('hashchange', show);
  show();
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
  // Links from /marketing-packages carry ?package=<key>: preselect that package.
  // Monthly tiers also tick "Monthly marketing support"; the First Campaign ("pilot") does not.
  var pkg = (location.search.match(/[?&]package=([\w-]+)/) || [])[1];
  var sel = document.getElementById('f-package');
  var monthly = {essentials:1, partner:1, growth:1, nonprofit:1, unsure:1};
  if (pkg && sel){
    var opt = sel.querySelector('option[data-key="' + pkg + '"]');
    if (opt){
      sel.value = opt.value;
      if (monthly[pkg]){
        var box = form.querySelector('input[name="needs"][value="Monthly marketing support"]');
        if (box) box.checked = true;
      }
      var extra = document.getElementById('form-more'); if (extra) extra.open = true;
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

// Motion on scroll (styles.css, "Motion"). Only things below the screen are hidden first, so nothing flashes.
(function(){
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  var fold = innerHeight;
  function below(el){ return el.getBoundingClientRect().top > fold; }

  // Scrolling fast (over 0.6 px per ms) skips the effect, so the page is never blank while someone skims.
  var y = scrollY, t = performance.now(), fast = false;
  addEventListener('scroll', function(){
    var now = performance.now();
    if (now - t < 16) return;
    fast = Math.abs(scrollY - y) / (now - t) > .6 && now - t < 200;
    y = scrollY; t = now;
  }, {passive: true});

  // Headings, cards and pictures rise in, one after the other within a group.
  var show = new IntersectionObserver(function(list){
    list.forEach(function(e){ 
      if (!e.isIntersecting) return;
      show.unobserve(e.target);
      if (fast) e.target.classList.remove('rv'); else e.target.classList.add('rv--in');
    });
  }, {rootMargin: '0px 0px 4% 0px'});
  document.querySelectorAll('main .sec > .h2, main .sec > .lead, main .in > .h2, main .in > .lead, .svcs li, .steps li, .offer, .tier, .snap__item, .quote, .report, .np, .faq__item, .about__pic, .duo > *, .feat, .brief > div, .upnext .fan, .ask, .foot__ask').forEach(function(el){
    if (!below(el) || el.parentNode.closest('.rv')) return;
    if (el.getBoundingClientRect().left > innerWidth) return;   // carousel items off to the side
    var i = Array.prototype.indexOf.call(el.parentNode.children, el);
    if (el.matches('.svcs li, .steps li, .offer, .tier, .snap__item, .brief > div')) el.style.setProperty('--rv', Math.min(i, 4) * .09 + 's');
    el.classList.add('rv');
    el.addEventListener('animationend', function(ev){ if (ev.target === el) el.classList.remove('rv', 'rv--in'); });
    show.observe(el);
  });

  // Timelines play each time they come back into view.
  var flow = new IntersectionObserver(function(list){
    list.forEach(function(e){
      var c = e.target.classList;
      if (e.intersectionRatio >= .9){ if (c.contains('wait')){ c.remove('wait'); c.add('run'); } }
      else if (!e.isIntersecting){ c.remove('run'); c.add('wait'); }
    });
  }, {threshold: [0, .9]});
  document.querySelectorAll('.days').forEach(function(el){ el.classList.add('wait'); flow.observe(el); });

  // Big numbers count up once.
  var count = new IntersectionObserver(function(list){
    list.forEach(function(e){
      if (!e.isIntersecting) return;
      count.unobserve(e.target);
      var el = e.target, text = el.textContent, end = Number(text.replace(/,/g, '')), t0 = performance.now();
      (function step(now){
        var k = Math.min(1, Math.max(0, now - t0) / 1200);
        el.textContent = k < 1 ? Math.round(end * (1 - Math.pow(1 - k, 3))).toLocaleString('en-CA') : text;
        if (k < 1) requestAnimationFrame(step);
      })(t0);
    });
  }, {threshold: .6});
  document.querySelectorAll('.stat strong, .report__stats .n').forEach(function(el){
    if (/^[\d,]+$/.test(el.textContent) && below(el)) count.observe(el);
  });
})();
