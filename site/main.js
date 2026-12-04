(function(){
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  // stagger index for split words
  document.querySelectorAll('.hero__name, .titlecard__title').forEach(function(h){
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
  // in-page anchors on the home page scroll; other .html links fade out first
  document.addEventListener('click', function(ev){
    var a = ev.target.closest('a[href]');
    if (!a || ev.metaKey || ev.ctrlKey || ev.shiftKey || a.target) return;
    var href = a.getAttribute('href');
    if (!/\.html(#|$)/.test(href)) return;
    var onHome = document.body.classList.contains('page-home');
    if (onHome && href.indexOf('index.html#') === 0){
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
})();
// contact form -> mailto
(function(){
  var form = document.getElementById('contact-form');
  if (!form) return;
  var status = document.getElementById('form-status');
  var TO = 'hello@madebyamar.co';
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
    var subject = 'New project inquiry from ' + d.get('name') + (d.get('organization') ? ' (' + d.get('organization') + ')' : '');
    var body = 'Name: ' + d.get('name') + '\nEmail: ' + d.get('email') +
      (d.get('organization') ? '\nOrganization: ' + d.get('organization') : '') +
      (needs.length ? '\nNeeds: ' + needs.join(', ') : '') + '\n\n' + d.get('message');
    var href = 'mailto:' + TO + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    var a = document.createElement('a'); a.href = href; a.target = '_top'; a.rel = 'noopener';
    document.body.appendChild(a); a.click(); a.remove();
    status.className = 'form__status';
    status.innerHTML = 'Your email app should open with the message ready to send. Nothing happened? <a target="_top" href="' + href.replace(/"/g,'&quot;') + '">Open it here</a> or write to <a href="mailto:' + TO + '">' + TO + '</a>.';
  });
})();
