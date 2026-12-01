/* Portfolio interactions: starfield, loader, typing, nav, reveal, ID-card swing, certificates, contact form */
(function () {
  "use strict";
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------------------------------------------------------- Starfield */
  (function stars() {
    var canvas = document.getElementById("stars");
    if (!canvas) return;
    var ctx = canvas.getContext("2d");
    var w, h, dpr, field = [], shooters = [];

    function resize() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = canvas.width = window.innerWidth * dpr;
      h = canvas.height = window.innerHeight * dpr;
      var count = Math.round((window.innerWidth * window.innerHeight) / 7000);
      field = [];
      for (var i = 0; i < count; i++) {
        field.push({ x: Math.random() * w, y: Math.random() * h, r: (Math.random() * 1.2 + 0.3) * dpr, a: Math.random(), s: Math.random() * 0.02 + 0.004 });
      }
    }
    function spawnShooter() {
      shooters.push({ x: Math.random() * w * 0.8, y: Math.random() * h * 0.4, vx: (4 + Math.random() * 3) * dpr, vy: (2.5 + Math.random() * 2) * dpr, life: 1 });
    }
    function frame() {
      ctx.clearRect(0, 0, w, h);
      for (var i = 0; i < field.length; i++) {
        var s = field[i];
        s.a += s.s;
        var alpha = 0.25 + Math.abs(Math.sin(s.a)) * 0.65;
        ctx.fillStyle = "rgba(200,220,255," + alpha.toFixed(3) + ")";
        ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 6.2832); ctx.fill();
      }
      for (var j = shooters.length - 1; j >= 0; j--) {
        var t = shooters[j];
        t.x += t.vx; t.y += t.vy; t.life -= 0.012;
        var g = ctx.createLinearGradient(t.x, t.y, t.x - t.vx * 14, t.y - t.vy * 14);
        g.addColorStop(0, "rgba(180,210,255," + Math.max(t.life, 0) + ")");
        g.addColorStop(1, "rgba(180,210,255,0)");
        ctx.strokeStyle = g; ctx.lineWidth = 1.4 * dpr;
        ctx.beginPath(); ctx.moveTo(t.x, t.y); ctx.lineTo(t.x - t.vx * 14, t.y - t.vy * 14); ctx.stroke();
        if (t.life <= 0) shooters.splice(j, 1);
      }
      if (!reduceMotion && Math.random() < 0.004 && shooters.length < 2) spawnShooter();
      requestAnimationFrame(frame);
    }
    resize();
    window.addEventListener("resize", resize);
    frame();
  })();

  /* ------------------------------------------------------------- Loader */
  var loader = document.getElementById("loader");
  function startHero() { document.body.classList.remove("is-loading"); startTyping(); }
  if (loader) {
    var num = document.getElementById("loader-num"), fill = document.getElementById("loader-fill");
    var value = 0, pageLoaded = document.readyState === "complete", finished = false;
    window.addEventListener("load", function () { pageLoaded = true; });
    var timer = setInterval(function () {
      var cap = pageLoaded ? 100 : 90;
      value += value < cap ? Math.max(1, Math.round((cap - value) / 9)) : 0;
      if (value > cap) value = cap;
      num.textContent = value; fill.style.width = value + "%";
      if (value >= 100 && !finished) {
        finished = true; clearInterval(timer);
        setTimeout(function () { loader.classList.add("done"); startHero(); }, 250);
      }
    }, 45);
    setTimeout(function () { if (!finished) { finished = true; loader.classList.add("done"); startHero(); } }, 6000);
  } else {
    startTyping();
  }

  /* -------------------------------------------------------- Typing text */
  var typingStarted = false;
  function startTyping() {
    if (typingStarted) return;
    var el = document.getElementById("typed"), data = document.getElementById("typed-roles");
    if (!el || !data) return;
    typingStarted = true;
    var roles = JSON.parse(data.textContent), r = 0, i = 0, deleting = false;
    if (reduceMotion) { el.textContent = roles[0]; return; }
    (function tick() {
      var word = roles[r];
      el.textContent = word.slice(0, i);
      var delay = deleting ? 35 : 75;
      if (!deleting && i === word.length) { deleting = true; delay = 1700; }
      else if (deleting && i === 0) { deleting = false; r = (r + 1) % roles.length; delay = 350; }
      else { i += deleting ? -1 : 1; }
      setTimeout(tick, delay);
    })();
  }

  /* ----------------------------------------------- Active nav on scroll */
  var navLinks = document.querySelectorAll(".pill-nav a");
  var sections = ["home", "about", "education", "skills", "projects", "experience", "contact"].map(function (id) { return document.getElementById(id); }).filter(Boolean);
  function setActive() {
    if (!sections.length) return;
    var pos = window.scrollY + window.innerHeight * 0.35, current = sections[0].id;
    sections.forEach(function (s) { if (s.offsetTop <= pos) current = s.id; });
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) current = sections[sections.length - 1].id;
    navLinks.forEach(function (a) {
      var on = a.dataset.target === current; a.classList.toggle("active", on);
      if (on) { var nav = a.parentElement; if (nav.scrollWidth > nav.clientWidth) nav.scrollLeft = a.offsetLeft - (nav.clientWidth - a.clientWidth) / 2; }
    });
  }
  window.addEventListener("scroll", setActive, { passive: true });
  setActive();

  /* ------------------------------------------------------ Reveal on scroll */
  var revealEls = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !reduceMotion) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { threshold: 0.12 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else { revealEls.forEach(function (el) { el.classList.add("in"); }); }

  /* --------------------------------------------- Counting numbers (stats) */
  document.querySelectorAll("[data-count]").forEach(function (el) {
    var target = parseInt(el.dataset.count, 10) || 0;
    if (!target || reduceMotion || !("IntersectionObserver" in window)) return;
    el.textContent = "0";
    var o = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) return;
      o.disconnect();
      var n = 0, step = Math.max(1, Math.ceil(target / 24));
      var t = setInterval(function () { n = Math.min(target, n + step); el.textContent = n; if (n >= target) clearInterval(t); }, 45);
    }, { threshold: 0.5 });
    o.observe(el);
  });

  /* ---------------------------------------------- Hanging ID card (swing) */
  (function lanyard() {
    var anchor = document.getElementById("lanyard-anchor"), wrap = document.getElementById("lanyard"), card = document.getElementById("idcard");
    if (!anchor || !wrap || !card) return;
    var angle = reduceMotion ? 0 : 0.35, vel = 0, dragging = false, last = 0, visible = true;
    var MAX = 1.1, GRAVITY = 0.0042, DAMP = 0.992;

    function pivot() { var r = anchor.getBoundingClientRect(); return { x: r.left, y: r.top }; }
    function angleTo(e) {
      var p = pivot();
      return Math.max(-MAX, Math.min(MAX, -Math.atan2(e.clientX - p.x, Math.max(e.clientY - p.y, 40))));
    }
    card.addEventListener("pointerdown", function (e) {
      dragging = true; card.classList.add("grabbing"); card.setPointerCapture(e.pointerId);
      last = angle = angleTo(e); vel = 0; e.preventDefault();
    });
    card.addEventListener("pointermove", function (e) {
      if (dragging) { var a = angleTo(e); vel = a - last; last = angle = a; }
      else if (!reduceMotion) { vel += Math.max(-30, Math.min(30, e.movementX || 0)) * 0.00035; }
    });
    function release(e) {
      if (!dragging) return;
      dragging = false; card.classList.remove("grabbing");
      try { card.releasePointerCapture(e.pointerId); } catch (_) {}
    }
    card.addEventListener("pointerup", release);
    card.addEventListener("pointercancel", release);

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) { visible = es[0].isIntersecting; }, { threshold: 0 }).observe(wrap.parentElement.parentElement);
    }
    function step() {
      if (visible && !dragging) {
        vel += -GRAVITY * Math.sin(angle);
        vel *= DAMP;
        angle += vel;
        if (Math.abs(vel) < 0.00005 && Math.abs(angle) < 0.0005) { angle = 0; vel = 0; }
      }
      if (visible) wrap.style.transform = "rotate(" + angle.toFixed(4) + "rad)";
      requestAnimationFrame(step);
    }
    step();
  })();

  /* ------------------------------------------------------ Skill icons */
  document.querySelectorAll("img.skill-img").forEach(function (img) {
    function fail() { img.hidden = true; var f = img.parentElement.querySelector(".skill-fallback"); if (f) f.hidden = false; }
    img.addEventListener("error", fail);
    if (img.complete && img.naturalWidth === 0) fail();
  });

  /* ------------------------------------------------- Certificate viewer */
  var certModal = document.getElementById("certModal");
  if (certModal) {
    certModal.addEventListener("show.bs.modal", function (ev) {
      var b = ev.relatedTarget; if (!b) return;
      document.getElementById("certTitle").textContent = b.dataset.title;
      document.getElementById("certMeta").textContent = [b.dataset.issuer, b.dataset.date].filter(Boolean).join(" · ");
      var img = document.getElementById("certImg"); img.src = b.dataset.img; img.alt = b.dataset.title;
      var link = document.getElementById("certLink");
      if (b.dataset.link) { link.href = b.dataset.link; link.classList.remove("d-none"); } else { link.classList.add("d-none"); }
    });
  }

  /* -------------------------------------------------------- Contact form */
  var form = document.getElementById("contact-form");
  if (form && window.fetch) {
    var alertBox = document.getElementById("form-alert");
    function show(type, text) { alertBox.className = "alert alert-" + type; alertBox.textContent = text; }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      form.querySelectorAll(".is-invalid").forEach(function (x) { x.classList.remove("is-invalid"); });
      var btn = form.querySelector("button[type=submit]"), label = btn.innerHTML;
      btn.disabled = true; btn.innerHTML = '<i class="bi bi-hourglass-split"></i> Sending...';
      fetch(form.action, { method: "POST", body: new FormData(form), headers: { "X-Requested-With": "XMLHttpRequest" }, credentials: "same-origin" })
        .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
        .then(function (res) {
          if (res.ok && res.d.ok) { show("success", res.d.message); form.reset(); }
          else {
            var errs = (res.d && res.d.errors) || {};
            Object.keys(errs).forEach(function (k) { var f = form.querySelector("[name=" + k + "]"); if (f) f.classList.add("is-invalid"); });
            show("danger", "Please fill in all fields correctly.");
          }
        })
        .catch(function () { show("danger", "Something went wrong. Please try again."); })
        .finally(function () { btn.disabled = false; btn.innerHTML = label; });
    });
  }

  /* ------------------------------------------------------- Comment form */
  var cform = document.getElementById("comment-form");
  if (cform && window.fetch) {
    var cAlert = document.getElementById("comment-alert");
    function cshow(type, text) { cAlert.className = "alert alert-" + type; cAlert.textContent = text; }
    cform.addEventListener("submit", function (e) {
      e.preventDefault();
      cform.querySelectorAll(".is-invalid").forEach(function (x) { x.classList.remove("is-invalid"); });
      var btn = cform.querySelector("button[type=submit]"), label = btn.innerHTML;
      btn.disabled = true; btn.innerHTML = '<i class="bi bi-hourglass-split"></i> Sending...';
      fetch(cform.action, { method: "POST", body: new FormData(cform), headers: { "X-Requested-With": "XMLHttpRequest" }, credentials: "same-origin" })
        .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
        .then(function (res) {
          if (res.ok && res.d.ok) {
            cshow("success", res.d.message);
            var c = res.d.comment, list = document.getElementById("comment-list");
            var empty = document.getElementById("comment-empty"); if (empty) empty.remove();
            var item = document.createElement("div"); item.className = "comment-item fresh";
            var av = document.createElement("div"); av.className = "avatar";
            if (c.photo) { var im = document.createElement("img"); im.src = c.photo; im.alt = ""; av.appendChild(im); } else { av.textContent = c.initials; }
            var main = document.createElement("div"); main.className = "comment-main";
            var head = document.createElement("div"); head.className = "comment-head";
            var nm = document.createElement("strong"); nm.textContent = c.name;
            var tm = document.createElement("small"); tm.textContent = "just now";
            head.appendChild(nm); head.appendChild(tm);
            var txt = document.createElement("p"); txt.textContent = c.message;
            main.appendChild(head); main.appendChild(txt);
            item.appendChild(av); item.appendChild(main);
            list.insertBefore(item, list.firstChild);
            var cnt = document.getElementById("comment-count"); if (cnt) cnt.textContent = (parseInt(cnt.textContent, 10) || 0) + 1;
            cform.reset();
          } else {
            var errs = (res.d && res.d.errors) || {};
            Object.keys(errs).forEach(function (k) { var f = cform.querySelector("[name=" + k + "]"); if (f) f.classList.add("is-invalid"); });
            var first = Object.keys(errs)[0], msg = first && errs[first][0] && errs[first][0].message;
            cshow("danger", msg || "Please check the form and try again.");
          }
        })
        .catch(function () { cshow("danger", "Something went wrong. Please try again."); })
        .finally(function () { btn.disabled = false; btn.innerHTML = label; });
    });
  }
})();
