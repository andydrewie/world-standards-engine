"use strict";
(() => {
  const page = document.documentElement;
  const byId = id => document.getElementById(id);
  const video = byId("film");
  const formats = document.querySelector(".formats");
  const voices = document.querySelector(".audio");
  const words = [...document.querySelectorAll("[data-zh]")].map(node => [node, node.textContent]);
  const query = new URLSearchParams(location.search);
  const requested = query.get("aspect");
  const display = matchMedia("(max-width: 560px) and (orientation: portrait) and (pointer: coarse) and (hover: none)");
  let manual = ["landscape", "portrait"].includes(requested);
  const aspect = manual
    ? requested : display.matches ? "portrait" : "landscape";
  const chinese = query.get("lang") === "zh-Hant";
  const audio = ["en", "cmn"].includes(query.get("audio"))
    ? query.get("audio") : chinese ? "cmn" : "en";

  function locationFor(lang) {
    const {aspect, audio} = page.dataset;
    return (lang === "zh-Hant" ? "?lang=zh-Hant&" : "?") +
      "aspect=" + aspect + "&audio=" + audio + location.hash;
  }

  function updateEdition() {
    const mandarin = page.dataset.audio === "cmn";
    const zh = page.lang === "zh-Hant";
    byId("narrator").textContent = mandarin
      ? (zh ? "國語旁白" : "Mandarin narration") : (zh ? "英語旁白" : "English narration");
    byId("transcript-cmn").hidden = !mandarin;
    byId("open-mp4").href = "https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/" + page.dataset.aspect + (mandarin ? "-cmn-zh-Hant" : "-" + page.lang) + ".mp4";
    byId("open-mp4").textContent = zh ? "開啟繁體字幕版 MP4"
      : mandarin ? "MP4 with Chinese captions" : "Open captioned MP4";
    byId("language").href = locationFor(byId("language").lang);
  }

  function selectLanguage(zh) {
    page.lang = zh ? "zh-Hant" : "en";
    for (const [node, english] of words) node.textContent = zh ? node.dataset.zh : english;
    document.title = byId("title").textContent + " · World Standards Engine";
    formats.setAttribute("aria-label", zh ? "影片格式" : "Video format");
    voices.setAttribute("aria-label", zh ? "旁白語言" : "Narration");
    byId("language").lang = zh ? "en" : "zh-Hant";
    byId("language").textContent = zh ? "English" : "繁體中文";
    const suffix = zh ? "?lang=zh-Hant" : "";
    byId("home").href = "../" + suffix;
    byId("decision").href = "../prepare/" + suffix;
    byId("one-change").href = "../film/" + suffix;
  }

  let captionLanguage;
  function showCaptions(lang) {
    captionLanguage = lang;
    // Each read has its own timed Chinese track. Discard the prior cues completely.
    const track = video.querySelector('track[srclang="zh-Hant"]');
    const file = page.dataset.audio === "cmn" ? "cmn.vtt" : "zh-Hant.vtt";
    if (track.getAttribute("src") !== file) {
      const next = track.cloneNode(false);
      next.default = false;
      next.src = file;
      track.track.mode = "disabled";
      track.replaceWith(next);
    }
    applyCaptions();
  }

  function applyCaptions() {
    byId("caption-warning").hidden = true;
    for (const item of video.querySelectorAll("track")) {
      item.default = item.srclang === captionLanguage;
      item.track.mode = item.default ? "showing" : "disabled";
      if (item.default && item.readyState === HTMLTrackElement.ERROR) byId("caption-warning").hidden = false;
    }
  }

  let pendingPosition = 0;
  function showCut(shape, voice) {
    const first = !page.dataset.aspect;
    if (page.dataset.aspect === shape && page.dataset.audio === voice && !video.error) return;
    const playing = !video.paused && !video.ended;
    const captions = first ? page.lang : [...video.textTracks].find(t => t.mode === "showing")?.language;
    // Preserve the same point even if a second switch happens before metadata arrives.
    if (video.readyState > 0) pendingPosition = video.currentTime;
    page.dataset.aspect = shape;
    page.dataset.audio = voice;
    for (const button of formats.querySelectorAll("button")) {
      button.setAttribute("aria-pressed", String(button.id === shape));
    }
    for (const button of voices.querySelectorAll("button")) {
      button.setAttribute("aria-pressed", String(button.id === "audio-" + voice));
    }
    byId("fallback").hidden = true;
    video.onloadedmetadata = () => {
      if (pendingPosition > 0 && pendingPosition < video.duration) video.currentTime = pendingPosition;
    };
    video.poster = shape + ".jpg";
    video.src = "https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/" + shape + (voice === "cmn" ? "-cmn" : "") + ".mp4";
    showCaptions(captions);
    updateEdition();
    if (playing) video.play().catch(() => { /* Native playback controls remain available. */ });
  }

  // Loading a new movie can cause native auto-selection after replacing a track.
  video.addEventListener("loadstart", applyCaptions);
  video.addEventListener("error", event => {
    if (event.target === video) byId("fallback").hidden = false;
    else if (event.target.track?.mode === "showing") byId("caption-warning").hidden = false;
  }, true);
  for (const button of byId("controls").querySelectorAll("button")) {
    button.addEventListener("click", () => {
      if (voices.contains(button)) showCut(page.dataset.aspect, button.id.slice("audio-".length));
      else { manual = true; showCut(button.id, page.dataset.audio); }
      history.replaceState(null, "", locationFor(page.lang));
    });
  }
  byId("language").addEventListener("click", event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    selectLanguage(page.lang !== "zh-Hant");
    showCaptions(page.lang);
    updateEdition();
    history.replaceState(null, "", locationFor(page.lang));
  });
  for (const anchor of document.querySelectorAll('a[href^="#"]')) {
    const target = byId(anchor.hash.slice(1));
    anchor.addEventListener("click", () => {
      target.open = true;
      target.querySelector("summary").focus();
    });
    if (location.hash === anchor.hash) target.open = true;
  }
      display.addEventListener("change", () => {
    if (!manual) showCut(display.matches ? "portrait" : "landscape", page.dataset.audio);
  });
  selectLanguage(chinese);
  showCut(aspect, audio);
  byId("controls").hidden = video.hidden = false;
})();
