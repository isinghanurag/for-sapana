(function () {
  const S = window.SITE;

  // ---------- Helpers ----------
  const $ = (id) => document.getElementById(id);
  const el = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  };
  const svgEl = (tag, attrs) => {
    const n = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attrs).forEach(([k, v]) => n.setAttribute(k, v));
    return n;
  };
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // "YYYY-MM-DD" is a local calendar date; full ISO strings (with time/offset) are exact moments
  const parseDate = (s) => {
    if (s.includes("T")) return new Date(s);
    const [y, m, d] = s.split("-").map(Number);
    return new Date(y, m - 1, d);
  };
  const fmt = (s) => parseDate(s).toLocaleDateString("en-IN", { day: "numeric", month: "long", year: "numeric" });
  const daysSince = (s) => Math.floor((Date.now() - parseDate(s)) / 86400000);

  // A media item is either a file name ("cute-1.jpg", "video-1.mp4") or { src, caption, poster, position, round }
  const VIDEO_EXT = /\.(mp4|webm|mov)$/i;
  const media = (item) => {
    const m = typeof item === "string" ? { src: item } : { ...item };
    m.src = m.src || m.photo || m.video; // older { photo } / { video } entries still work
    m.isVideo = VIDEO_EXT.test(m.src);
    if (!m.src.includes("/")) m.src = (m.isVideo ? "assets/videos/" : "assets/photos/") + m.src;
    if (m.isVideo && m.poster === undefined) m.poster = m.src.replace(VIDEO_EXT, "-poster.jpg");
    return m;
  };
  const makeImg = (m, alt) => {
    const img = el("img");
    img.src = m.src;
    img.alt = m.caption || alt;
    img.loading = "lazy";
    if (m.position) img.style.objectPosition = m.position;
    return img;
  };
  const makeVideo = (m) => {
    const v = el("video");
    Object.assign(v, { src: m.src, poster: m.poster || "", muted: true, loop: true, playsInline: true, autoplay: true, preload: "metadata" });
    v.setAttribute("muted", "");
    v.setAttribute("playsinline", "");
    return v;
  };

  // ---------- Sections: headings, menu, and hiding empty ones ----------
  const hasContent = {
    dates: (S.specialDates || []).length,
    cute: (S.cuteWall || []).length,
    shayari: (S.shayaris || []).length,
    letter: ((S.letter && S.letter.body) || []).length,
    moments: (S.happyMoments || []).length,
  };
  const nav = $("nav");
  document.querySelectorAll("main > section").forEach((sec) => {
    const cfg = (S.sections || {})[sec.id] || {};
    if (!hasContent[sec.id]) return sec.remove();
    const head = sec.querySelector(".section-head");
    if (head) head.append(el("span", "motif"), el("h2", null, cfg.title || ""), el("p", null, cfg.subtitle || ""));
    if (cfg.nav) {
      const a = el("a", null, cfg.nav);
      a.href = `#${sec.id}`;
      nav.append(a);
    }
  });

  // ---------- Hero ----------
  const H = S.hero || {};
  const heroTitle = H.title || `${S.hisName} & ${S.herName}`;
  $("greeting").textContent = H.greeting || "";
  const title = $("heroTitle");
  heroTitle.split("&").forEach((part, i) => {
    if (i) title.append(el("span", "amp", "&"));
    title.append(part);
  });
  $("heroNames").textContent = H.names || "";
  $("heroHashtag").textContent = H.hashtag || "";
  $("heroTagline").textContent = H.tagline || "";
  $("heroSubline").textContent = H.subline || "";
  $("enter-btn").textContent = H.button || "Enter Our Story ↓";
  $("footer-text").textContent = S.footer || "";
  document.title = `${heroTitle} — Our Love Story`;

  // Live counter
  const counter = $("counter");
  const units = ["Days", "Hours", "Minutes", "Seconds"].map((label) => {
    const u = el("div", "unit");
    const b = el("b", null, "0");
    u.append(b, el("small", null, label));
    counter.append(u);
    return b;
  });
  const tick = () => {
    let diff = Math.max(0, Date.now() - parseDate(S.togetherSince));
    [86400000, 3600000, 60000, 1000].forEach((ms, i) => {
      const v = Math.floor(diff / ms);
      diff -= v * ms;
      units[i].textContent = v.toLocaleString("en-IN");
    });
  };
  tick();
  setInterval(tick, 1000);

  // ---------- Lightbox (photos and videos) ----------
  const lb = $("lightbox");
  const lbImg = $("lightbox-img");
  const lbVideo = $("lightbox-video");
  const stopLbVideo = () => {
    lbVideo.pause();
    lbVideo.removeAttribute("src");
  };
  function openLightbox(m) {
    lbImg.hidden = m.isVideo;
    lbVideo.hidden = !m.isVideo;
    if (m.isVideo) {
      lbVideo.src = m.src;
      lbVideo.play().catch(() => {});
    } else {
      stopLbVideo();
      lbImg.src = m.src;
    }
    lbImg.alt = m.caption || "";
    $("lightbox-cap").textContent = m.caption || "";
    lb.hidden = false;
  }
  const closeLb = () => {
    lb.hidden = true;
    stopLbVideo();
  };
  $("lightbox-close").addEventListener("click", closeLb);
  lb.addEventListener("click", (e) => e.target === lb && closeLb());
  document.addEventListener("keydown", (e) => e.key === "Escape" && closeLb());

  // ---------- Our Special Dates ----------
  (S.specialDates || []).forEach((d) => {
    const li = el("li", "reveal");
    li.append(el("span", "dot", d.icon));
    const card = el("div", "card");
    card.append(el("span", "date", fmt(d.date)), el("h3", null, d.title), el("p", null, d.story));
    const ago = daysSince(d.date);
    card.append(el("span", "ago", ago >= 0 ? `${ago.toLocaleString("en-IN")} days ago` : "Coming soon"));
    li.append(card);
    $("timeline").append(li);
  });

  // ---------- Her Cuteness wall ----------
  const WIRE = { rect: "M50 0 L12 66 M50 0 L88 66", round: "M50 0 L36 70 M50 0 L64 70" };
  (S.cuteWall || []).forEach((item) => {
    const m = media(item);
    const hang = el("figure", "hang reveal");
    const wirePath = svgEl("path", { d: WIRE.rect });
    const wire = svgEl("svg", { class: "wire", viewBox: "0 0 100 66", preserveAspectRatio: "none", "aria-hidden": "true" });
    wire.append(wirePath);
    // circular frames need the wire to meet the curved top edge
    const setRound = (round) => {
      hang.classList.toggle("round", round);
      wirePath.setAttribute("d", round ? WIRE.round : WIRE.rect);
    };
    const pic = el("div", "pic");
    if (m.isVideo) {
      pic.append(makeVideo(m), el("span", "video-badge", "▶"));
      hang.classList.add("is-video");
    } else {
      const img = makeImg(m, "Her cuteness");
      pic.append(img);
      // square photos hang in round frames unless the item says otherwise
      if (m.round !== undefined) setRound(!!m.round);
      else {
        const detect = () => img.naturalWidth && setRound(img.naturalWidth === img.naturalHeight);
        img.complete ? detect() : img.addEventListener("load", detect, { once: true });
      }
    }
    hang.addEventListener("click", () => openLightbox(m));
    const mat = el("div", "mat");
    const frame = el("div", "wall-frame");
    mat.append(pic);
    frame.append(mat);
    hang.append(el("span", "nail"), wire, frame);
    if (m.caption) hang.append(el("figcaption", "tag", m.caption));
    $("photo-wall").append(hang);
  });

  // Fairy lights along the curved string (matches the SVG path in index.html)
  const BULBS = 24;
  for (let i = 1; hasContent.cute && i < BULBS; i++) {
    const t = i / BULBS;
    const local = t < 0.5 ? t * 2 : (t - 0.5) * 2;
    const [y0, cy, y1] = t < 0.5 ? [5, 60, 15] : [15, 60, 5];
    const y = (1 - local) ** 2 * y0 + 2 * (1 - local) * local * cy + local ** 2 * y1;
    const b = el("span", "bulb");
    b.style.left = `calc(${t * 100}% - 4px)`;
    b.style.top = `${y}px`;
    $("bulbs").append(b);
  }

  // ---------- Shayari ----------
  (S.shayaris || []).forEach((item) => {
    const m = media(item);
    const fig = el("figure", "shayari-card reveal");
    fig.append(makeImg(m, "Shayari"));
    if (m.caption) fig.append(el("figcaption", null, m.caption));
    fig.addEventListener("click", () => openLightbox(m));
    $("shayari-grid").append(fig);
  });

  // ---------- Letter ----------
  if (hasContent.letter) {
    $("letter-heading").textContent = S.letter.heading || "";
    (S.letter.body || []).forEach((p) => $("letter-text").append(el("p", null, p)));
    $("letter-signoff").textContent = S.letter.signOff || "";
    $("letter-from").textContent = S.letter.from || S.hisName;
    $("seal").addEventListener("click", (e) => {
      e.currentTarget.remove();
      $("letter-body").hidden = false;
      burst(40);
    });
  }

  // ---------- Coming Soon / happy moments ----------
  const MOMENT_ICONS = ["🌹", "🏔️", "🌅", "🏕️", "🌙", "🌸"];
  (S.happyMoments || []).forEach((mo, i) => {
    const fig = el("figure", "jharokha reveal");
    const frame = el("div", "frame");
    const icon = mo.icon || MOMENT_ICONS[i % MOMENT_ICONS.length];
    if (mo.photo) {
      const m = media({ src: mo.photo, caption: mo.title });
      const img = makeImg(m, mo.title);
      img.addEventListener("click", () => openLightbox(m));
      frame.append(img);
    } else {
      const ph = el("div", "placeholder");
      if (mo.comingSoon) {
        fig.classList.add("soon");
        ph.append(el("span", "soon-icon", icon), el("span", "soon-badge", "Coming Soon"));
      } else ph.textContent = icon;
      frame.append(ph);
    }
    const cap = el("figcaption");
    cap.append(el("h3", null, mo.title));
    if (mo.date) cap.append(el("span", "date", fmt(mo.date)));
    if (mo.text) cap.append(el("p", null, mo.text));
    fig.append(frame, cap);
    $("moments-grid").append(fig);
  });

  // ---------- Music (audio only: hidden YouTube player, optional start/end loop in seconds) ----------
  const M = S.music;
  const musicBtn = $("music-btn");
  const player = $("music-player");
  if (!M || !M.youtubeId) $("music").remove();
  else $("music-label").textContent = `${M.title} · ${M.artist}`;
  const start = (M && M.start) || 0;
  const end = M && M.end;
  let yt = null, ytReady = null, playing = false, loopTimer = null;
  function loadYT() {
    if (ytReady) return ytReady;
    ytReady = new Promise((resolve) => {
      window.onYouTubeIframeAPIReady = resolve;
      const tag = document.createElement("script");
      tag.src = "https://www.youtube.com/iframe_api";
      document.head.append(tag);
    }).then(() => new Promise((resolve) => {
      const host = el("div");
      player.append(host);
      yt = new YT.Player(host, {
        videoId: M.youtubeId,
        playerVars: Object.assign({ autoplay: 1, controls: 0, start, rel: 0, playsinline: 1 }, end ? { end } : {}),
        events: {
          onReady: resolve,
          onStateChange: (e) => {
            if (e.data === YT.PlayerState.ENDED && playing) {
              yt.seekTo(start, true);
              yt.playVideo();
            }
          },
        },
      });
    }));
    return ytReady;
  }
  function setPlaying(on) {
    playing = on;
    musicBtn.classList.toggle("playing", on);
    musicBtn.setAttribute("aria-pressed", String(on));
  }
  function playMusic() {
    if (!M || !M.youtubeId || playing) return;
    setPlaying(true);
    loadYT().then(() => {
      if (!playing) return;
      yt.seekTo(start, true);
      yt.playVideo();
      clearInterval(loopTimer);
      if (end) loopTimer = setInterval(() => {
        if (playing && yt.getCurrentTime && yt.getCurrentTime() >= end - 0.3) yt.seekTo(start, true);
      }, 300);
    });
  }
  function stopMusic() {
    setPlaying(false);
    clearInterval(loopTimer);
    if (yt && yt.pauseVideo) yt.pauseVideo();
  }
  musicBtn.addEventListener("click", () => (playing ? stopMusic() : playMusic()));
  $("enter-btn").addEventListener("click", playMusic);

  // ---------- Intro ----------
  const intro = $("intro");
  const unlock = () => document.body.classList.remove("locked");
  if (S.intro) {
    $("intro-line").textContent = S.intro.line;
    $("intro-name").textContent = S.intro.name;
    $("intro-hint").textContent = S.intro.hint;
    // floating hearts: [left %, delay s, scale]
    [[8, 0, 1], [18, 3.5, 0.7], [29, 1.5, 1.2], [41, 5, 0.8], [56, 2.2, 1], [67, 4.2, 0.6], [78, 0.8, 1.1], [89, 3, 0.75], [35, 6, 0.9], [72, 6.5, 0.85]]
      .forEach(([x, d, s]) => {
        const h = el("span");
        h.style.cssText = `--x:${x}%;--d:${d}s;--s:${s}`;
        $("intro-hearts").append(h);
      });
    $("intro-btn").addEventListener("click", () => {
      intro.classList.add("open");
      unlock();
      playMusic();
      burst(50);
      setTimeout(() => intro.remove(), 1800);
    });
  } else {
    intro.remove();
    unlock();
  }

  // ---------- Effects: sparkle trail, tap hearts, falling snow/petals ----------
  const sparkles = $("sparkles");
  const spawn = (x, y, cls, txt) => {
    const s = el("span", cls, txt);
    s.style.left = x + "px";
    s.style.top = y + "px";
    s.style.setProperty("--dx", Math.random() * 60 - 30 + "px");
    sparkles.append(s);
    s.addEventListener("animationend", () => s.remove());
  };
  let lastSparkle = 0;
  window.addEventListener("pointermove", (e) => {
    if (reduce || e.pointerType !== "mouse") return;
    const now = performance.now();
    if (now - lastSparkle < 45) return;
    lastSparkle = now;
    spawn(e.clientX, e.clientY, "sparkle", "✦");
  });
  window.addEventListener("pointerdown", (e) => {
    if (reduce) return;
    for (let i = 0; i < 5; i++) spawn(e.clientX, e.clientY, "heart", ["♥", "❀", "♡"][i % 3]);
  });

  const petals = $("petals");
  function petal() {
    const p = el("span", Math.random() < 0.22 ? "petal blush" : "petal");
    p.style.left = Math.random() * 100 + "vw";
    p.style.setProperty("--drift", Math.random() * 200 - 100 + "px");
    p.style.animationDuration = 6 + Math.random() * 6 + "s";
    p.style.scale = String(0.6 + Math.random() * 0.8);
    petals.append(p);
    p.addEventListener("animationend", () => p.remove());
  }
  function burst(n) {
    if (reduce) return;
    for (let i = 0; i < n; i++) setTimeout(petal, i * 60);
  }
  if (!reduce) setInterval(petal, 420);

  // ---------- Scroll: reveal, parallax, nav background ----------
  const io = new IntersectionObserver(
    (entries) => entries.forEach((en) => en.isIntersecting && en.target.classList.add("visible")),
    { threshold: 0.12 }
  );
  document.querySelectorAll(".reveal").forEach((n) => io.observe(n));

  const layers = document.querySelectorAll(".layer");
  window.addEventListener(
    "scroll",
    () => {
      const y = window.scrollY;
      if (y < window.innerHeight) layers.forEach((l) => (l.style.transform = `translateY(${y * l.dataset.speed}px)`));
      nav.classList.toggle("scrolled", y > 80);
    },
    { passive: true }
  );
})();
