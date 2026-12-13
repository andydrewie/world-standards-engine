"use strict";
(() => {
  const page = document.documentElement;
  const byId = id => document.getElementById(id);
  const video = byId("film");
  const tracks = [...video.querySelectorAll("track")];
  const formats = document.querySelector(".formats");
  const words = [...document.querySelectorAll("[data-zh]")].map(node => [node, node.textContent]);
  const query = new URLSearchParams(location.search);
  const requested = query.get("aspect");
  const aspect = ["landscape", "portrait"].includes(requested)
    ? requested : matchMedia("(max-width:640px)").matches ? "portrait" : "landscape";

  function locationFor(lang, format) {
    return (lang === "zh-Hant" ? "?lang=zh-Hant&" : "?") + "aspect=" + format + location.hash;
  }

  function updateLinks() {
    byId("open-mp4").href = page.dataset.aspect + "-" + page.lang + ".mp4";
    byId("language").href = locationFor(byId("language").lang, page.dataset.aspect);
  }

  function selectLanguage(chinese) {
    page.lang = chinese ? "zh-Hant" : "en";
    for (const [node, english] of words) node.textContent = chinese ? node.dataset.zh : english;
    document.title = byId("title").textContent + " · World Standards Engine";
    formats.setAttribute("aria-label", chinese ? "影片格式" : "Video format");
    byId("language").lang = chinese ? "en" : "zh-Hant";
    byId("language").textContent = chinese ? "English" : "繁體中文";
    const suffix = chinese ? "?lang=zh-Hant" : "";
    byId("home").href = "../" + suffix;
    byId("decision").href = "../prepare/" + suffix;
    byId("one-change").href = "../film/" + suffix;
    byId("caption-warning").hidden = true;
    for (const item of tracks) {
      item.default = item.srclang === page.lang;
      item.track.mode = item.default ? "showing" : "disabled";
      if (item.default && item.readyState === HTMLTrackElement.ERROR) byId("caption-warning").hidden = false;
    }
  }

  function showFormat(chosen) {
    if (page.dataset.aspect === chosen && !video.error) return;
    page.dataset.aspect = chosen;
    for (const button of formats.querySelectorAll("button")) {
      button.setAttribute("aria-pressed", String(button.id === chosen));
    }
    const position = video.currentTime;
    const playing = !video.paused && !video.ended;
    byId("fallback").hidden = true;
    // Both compositions use the same clock. Keep the viewer's place on format changes.
    video.onloadedmetadata = () => {
      if (position > 0 && position < video.duration) video.currentTime = position;
    };
    video.poster = chosen + ".jpg";
    video.src = chosen + ".mp4";
    if (playing) video.play().catch(() => { /* Native playback controls remain available. */ });
    updateLinks();
  }

  video.addEventListener("error", () => { byId("fallback").hidden = false; });
  for (const track of tracks) track.addEventListener("error", () => {
    if (track.track.mode === "showing") byId("caption-warning").hidden = false;
  });
  for (const button of formats.querySelectorAll("button")) {
    button.addEventListener("click", () => {
      showFormat(button.id);
      history.replaceState(null, "", locationFor(page.lang, button.id));
    });
  }
  byId("language").addEventListener("click", event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    selectLanguage(page.lang !== "zh-Hant");
    history.replaceState(null, "", locationFor(page.lang, page.dataset.aspect));
    updateLinks();
  });
  for (const anchor of document.querySelectorAll('a[href^="#"]')) {
    const target = byId(anchor.hash.slice(1));
    anchor.addEventListener("click", () => {
      target.open = true;
      target.querySelector("summary").focus();
    });
    if (location.hash === anchor.hash) target.open = true;
  }
  selectLanguage(query.get("lang") === "zh-Hant");
  showFormat(aspect);
  formats.hidden = video.hidden = false;
})();
