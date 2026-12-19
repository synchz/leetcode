/* Kotlin & Python DSA - site behaviour (no dependencies) */
(function () {
  "use strict";

  var root = document.documentElement;

  /* ---------------------------------------------------------------- theme */
  function setTheme(theme, persist) {
    root.dataset.theme = theme;
    var btn = document.querySelector(".theme-toggle");
    if (btn) {
      btn.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
      btn.setAttribute("aria-label", theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
    }
    if (persist) {
      try { localStorage.setItem("theme", theme); } catch (e) { /* storage unavailable */ }
    }
  }

  var toggle = document.querySelector(".theme-toggle");
  if (toggle) {
    setTheme(root.dataset.theme === "dark" ? "dark" : "light", false);
    toggle.addEventListener("click", function () {
      setTheme(root.dataset.theme === "dark" ? "light" : "dark", true);
    });
  }
  if (window.matchMedia) {
    var mq = window.matchMedia("(prefers-color-scheme: dark)");
    var onChange = function (e) {
      var stored = null;
      try { stored = localStorage.getItem("theme"); } catch (err) { /* ignore */ }
      if (stored !== "light" && stored !== "dark") setTheme(e.matches ? "dark" : "light", false);
    };
    if (mq.addEventListener) mq.addEventListener("change", onChange);
    else if (mq.addListener) mq.addListener(onChange);
  }

  /* ---------------------------------------------------------------- copy */
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try {
        document.execCommand("copy") ? resolve() : reject(new Error("copy failed"));
      } catch (e) {
        reject(e);
      } finally {
        document.body.removeChild(ta);
      }
    });
  }

  document.addEventListener("click", function (e) {
    var btn = e.target.closest ? e.target.closest("[data-copy]") : null;
    if (!btn) return;
    var block = btn.closest(".codeblock");
    var code = block && block.querySelector("pre code");
    if (!code) return;
    var text = code.textContent.replace(/\n$/, "") + "\n";
    copyText(text).then(function () {
      btn.textContent = "Copied!";
      btn.classList.add("is-copied");
    }, function () {
      btn.textContent = "Press Ctrl+C";
    }).then(function () {
      clearTimeout(btn._t);
      btn._t = setTimeout(function () {
        btn.textContent = "Copy";
        btn.classList.remove("is-copied");
      }, 1800);
    });
  });

  /* ---------------------------------------------------------------- tabs */
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[role="tab"]'));
  function selectTab(tab, focus) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute("aria-selected", on ? "true" : "false");
      t.tabIndex = on ? 0 : -1;
      var panel = document.getElementById(t.getAttribute("aria-controls"));
      if (panel) {
        if (on) panel.removeAttribute("data-inactive");
        else panel.setAttribute("data-inactive", "");
      }
    });
    if (focus) tab.focus();
  }
  tabs.forEach(function (tab, i) {
    tab.addEventListener("click", function () { selectTab(tab, false); });
    tab.addEventListener("keydown", function (e) {
      var next = null;
      if (e.key === "ArrowRight") next = tabs[(i + 1) % tabs.length];
      else if (e.key === "ArrowLeft") next = tabs[(i - 1 + tabs.length) % tabs.length];
      else if (e.key === "Home") next = tabs[0];
      else if (e.key === "End") next = tabs[tabs.length - 1];
      if (next) {
        e.preventDefault();
        selectTab(next, true);
      }
    });
  });
  function tabFromHash() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (!id) return;
    for (var i = 0; i < tabs.length; i++) {
      if (tabs[i].getAttribute("aria-controls") === id) {
        selectTab(tabs[i], false);
        var section = document.getElementById("code");
        if (section) section.scrollIntoView();
        return;
      }
    }
  }
  if (tabs.length) {
    tabFromHash();
    window.addEventListener("hashchange", tabFromHash);
  }

  /* ---------------------------------------------------------------- lightbox */
  var box = document.querySelector(".lightbox");
  if (box) {
    var boxImg = box.querySelector("img");
    var lastFocus = null;
    var open = function (src, alt) {
      lastFocus = document.activeElement;
      boxImg.src = src;
      boxImg.alt = alt || "";
      box.hidden = false;
      document.body.style.overflow = "hidden";
      box.querySelector(".lightbox-close").focus();
    };
    var close = function () {
      box.hidden = true;
      boxImg.removeAttribute("src");
      document.body.style.overflow = "";
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    };
    document.addEventListener("click", function (e) {
      var t = e.target;
      if (!t.closest) return;
      var zoom = t.closest("a.zoom");
      if (zoom) {
        e.preventDefault();
        var img = zoom.querySelector("img");
        open(zoom.getAttribute("href"), img ? img.alt : "");
        return;
      }
      if (t.tagName === "IMG" && t.closest(".prose") && !t.closest("a")) {
        open(t.currentSrc || t.src, t.alt);
      }
    });
    box.addEventListener("click", close);
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !box.hidden) close();
    });
  }

  /* ---------------------------------------------------------------- toc highlight */
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll(".toc a"));
  if (tocLinks.length && "IntersectionObserver" in window) {
    var map = {};
    tocLinks.forEach(function (a) { map[decodeURIComponent(a.getAttribute("href").slice(1))] = a; });
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && map[en.target.id]) {
          tocLinks.forEach(function (a) { a.classList.remove("is-current"); });
          map[en.target.id].classList.add("is-current");
        }
      });
    }, { rootMargin: "-70px 0px -70% 0px" });
    Object.keys(map).forEach(function (id) {
      var el = document.getElementById(id);
      if (el) obs.observe(el);
    });
  }

  /* ---------------------------------------------------------------- index filters */
  var table = document.getElementById("ptable");
  if (!table) return;

  var tbody = table.tBodies[0];
  var rows = Array.prototype.slice.call(tbody.rows);
  var search = document.getElementById("search");
  var articleOnly = document.getElementById("article-only");
  var pills = Array.prototype.slice.call(document.querySelectorAll(".pill"));
  var countEl = document.getElementById("result-count");
  var emptyEl = document.getElementById("empty-state");
  var state = { q: "", diff: "all", article: false, sort: "num", dir: 1 };

  function normalize(s) {
    return s.toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
  }
  rows.forEach(function (r) {
    r._hay = normalize(r.dataset.num + " " + r.dataset.title);
  });

  function apply() {
    var q = normalize(state.q);
    var qNum = q.replace(/^#/, "");
    var terms = q ? q.split(" ") : [];
    var shown = 0;
    rows.forEach(function (r) {
      var ok = true;
      if (state.diff !== "all" && r.dataset.diff !== state.diff) ok = false;
      if (ok && state.article && r.dataset.article !== "1") ok = false;
      if (ok && terms.length) {
        if (/^\d+$/.test(qNum)) {
          ok = r.dataset.num.indexOf(qNum) === 0 || r._hay.indexOf(qNum) !== -1;
        } else {
          for (var i = 0; i < terms.length; i++) {
            if (r._hay.indexOf(terms[i]) === -1) { ok = false; break; }
          }
        }
      }
      r.hidden = !ok;
      if (ok) shown++;
    });
    countEl.textContent = shown;
    emptyEl.hidden = shown !== 0;
  }

  var diffRank = { easy: 0, medium: 1, hard: 2 };
  function sortRows() {
    var key = state.sort, dir = state.dir;
    var sorted = rows.slice().sort(function (a, b) {
      var x, y;
      if (key === "num") { x = +a.dataset.num; y = +b.dataset.num; }
      else if (key === "title") { x = a.dataset.title; y = b.dataset.title; }
      else if (key === "diff") { x = diffRank[a.dataset.diff]; y = diffRank[b.dataset.diff]; }
      else { x = a.dataset.date; y = b.dataset.date; }
      if (x < y) return -dir;
      if (x > y) return dir;
      return (+a.dataset.num - +b.dataset.num);
    });
    sorted.forEach(function (r) { tbody.appendChild(r); });
    Array.prototype.forEach.call(table.querySelectorAll("th"), function (th) {
      var b = th.querySelector(".sort-btn");
      if (!b) return;
      if (b.dataset.sort === key) th.setAttribute("aria-sort", dir > 0 ? "ascending" : "descending");
      else th.removeAttribute("aria-sort");
    });
  }

  Array.prototype.forEach.call(table.querySelectorAll(".sort-btn"), function (b) {
    b.addEventListener("click", function () {
      if (state.sort === b.dataset.sort) state.dir = -state.dir;
      else { state.sort = b.dataset.sort; state.dir = 1; }
      sortRows();
    });
  });

  search.addEventListener("input", function () {
    state.q = search.value;
    apply();
  });
  pills.forEach(function (p) {
    p.addEventListener("click", function () {
      state.diff = p.dataset.diff;
      pills.forEach(function (o) {
        var on = o === p;
        o.classList.toggle("is-active", on);
        o.setAttribute("aria-pressed", on ? "true" : "false");
      });
      apply();
    });
  });
  articleOnly.addEventListener("change", function () {
    state.article = articleOnly.checked;
    apply();
  });
  document.addEventListener("keydown", function (e) {
    var tag = (document.activeElement && document.activeElement.tagName) || "";
    if (e.key === "/" && !/INPUT|TEXTAREA|SELECT/.test(tag) && !e.metaKey && !e.ctrlKey && !e.altKey) {
      e.preventDefault();
      search.focus();
    } else if (e.key === "Escape" && document.activeElement === search && search.value) {
      search.value = "";
      state.q = "";
      apply();
    }
  });

  // Restore filters kept by the browser on back navigation.
  if (search.value) state.q = search.value;
  if (articleOnly.checked) state.article = true;
  apply();
})();
