"use strict";
(() => {
  const page = document.documentElement;
  const byId = id => document.getElementById(id);
  const film = byId("film");
  const tracks = [...film.querySelectorAll("track")];
  const formats = document.querySelector(".formats");
  const words = [...document.querySelectorAll("[data-zh]")].map(node => [node, node.textContent]);
  const query = new URLSearchParams(location.search);
  const requested = query.get("aspect");
  let portrait = requested === "portrait" || (requested !== "landscape" && matchMedia("(max-width:640px)").matches);
  let chinese = query.get("lang") === "zh-Hant";

  function updateLinks() {
    const aspect = page.dataset.aspect;
    byId("open-mp4").href = aspect + "-" + page.lang + ".mp4";
    byId("language").href = (chinese ? "?" : "?lang=zh-Hant&") + "aspect=" + aspect;
  }

  function selectLanguage() {
    page.lang = chinese ? "zh-Hant" : "en";
    for (const [node, english] of words) node.textContent = chinese ? node.dataset.zh : english;
    document.title = byId("title").textContent + " · World Standards Engine";
    formats.setAttribute("aria-label", chinese ? "影片格式" : "Video format");
    byId("language").lang = chinese ? "en" : "zh-Hant";
    byId("language").textContent = chinese ? "English" : "繁體中文";
    byId("home").href = byId("decision").href = chinese ? "../?lang=zh-Hant" : "../";
    // Use native captions so the viewer can switch tracks or turn them off.
    byId("caption-warning").hidden = true;
    for (const item of tracks) {
      item.default = item.srclang === page.lang;
      item.track.mode = item.default ? "showing" : "disabled";
      if (item.default && item.readyState === HTMLTrackElement.ERROR) byId("caption-warning").hidden = false;
    }
  }

  function showFormat() {
    const aspect = portrait ? "portrait" : "landscape";
    if (page.dataset.aspect === aspect) return;
    page.dataset.aspect = aspect;
    for (const button of formats.querySelectorAll("button")) {
      button.setAttribute("aria-pressed", String(button.id === aspect));
    }
    const position = film.currentTime;
    const playing = !film.paused && !film.ended;
    byId("fallback").hidden = true;
    // Wait for the new time range before seeking. Both edits use the same clock.
    film.onloadedmetadata = () => {
      if (position > 0 && position < film.duration) film.currentTime = position;
    };
    film.poster = aspect + ".jpg";
    film.src = aspect + ".mp4";
    if (playing) film.play().catch(() => { /* Native controls remain available. */ });
    updateLinks();
  }

  film.addEventListener("error", () => { byId("fallback").hidden = false; });
  for (const item of tracks) item.addEventListener("error", () => {
    if (item.track.mode === "showing") byId("caption-warning").hidden = false;
  });
  for (const button of formats.querySelectorAll("button")) {
    button.addEventListener("click", () => {
      portrait = button.id === "portrait";
      showFormat();
      history.replaceState(null, "", (chinese ? "?lang=zh-Hant&" : "?") + "aspect=" + page.dataset.aspect);
    });
  }
  byId("language").addEventListener("click", event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    history.replaceState(null, "", event.currentTarget.href);
    chinese = !chinese;
    selectLanguage();
    updateLinks();
  });
  document.querySelector('a[href="#transcript"]').addEventListener("click", () => {
    byId("transcript").open = true;
    byId("transcript").querySelector("summary").focus();
  });
  if (location.hash === "#transcript") byId("transcript").open = true;
  selectLanguage();
  showFormat();
  formats.hidden = film.hidden = false;
})();
