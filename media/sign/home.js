// The existing reader supplies the language selector and the prepared decision.
const landing = (() => {
  const film = $("#feature-film");
  const figure = $("#feature");
  const play = $("#start-film");
  const still = $("#film-still");
  const error = $("#film-error");
  const compact = matchMedia("(max-width: 640px) and (orientation: portrait)");
  const publicSite = "https://andydrewie.github.io/world-standards-engine/";
  const offline = !["https:", "http:"].includes(location.protocol) || local;
  const words = [...document.querySelectorAll("#opening [data-zh]")].map(item => [item, item.textContent]);
  let cut, position = 0;
  function unavailable(failed) {
    film.hidden = play.hidden = true;
    still.hidden = false;
    still.querySelector("img").src = "data:image/jpeg;base64," + still.querySelector("img").dataset.still;
    if (failed) {
      error.textContent = t("The inline film could not load. Try the full player or read the transcript.",
        "無法載入影片。請開啟完整播放器或閱讀旁白全文。");
      error.hidden = false;
    }
  }
  function showFilm() {
    const shape = compact.matches ? "portrait" : "landscape";
    const edition = shape + t("", "-cmn");
    if (offline) return unavailable(false);
    if (cut === edition) return;
    cut = edition;
    const playing = !film.paused && !film.ended;
    if (film.readyState > 0) position = film.ended ? 0 : film.currentTime;
    figure.dataset.aspect = shape;
    error.hidden = still.hidden = true;
    film.hidden = false;
    play.hidden = film.controls;
    const track = document.createElement("track");
    track.kind = "captions";
    track.label = t("English", "繁體中文");
    track.srclang = t("en", "zh-Hant");
    track.src = "before/" + t("en", "cmn") + ".vtt";
    track.default = true;
    track.onerror = () => {
      if (!track.isConnected || film.hidden) return;
      error.textContent = t("Captions could not load. The full player also offers a transcript.",
        "無法載入字幕。請至完整播放器閱讀旁白。");
      error.hidden = false;
    };
    film.replaceChildren(track);
    track.track.mode = "showing";
    if (position > 0) film.preload = "metadata";
    film.poster = "before/" + shape + ".jpg";
    film.src = "before/" + edition + ".mp4";
    film.onloadedmetadata = () => {
      if (position > 0 && position < film.duration) film.currentTime = position;
    };
    if (playing) film.play().catch(() => {});
  }
  function revealControls() {
    play.hidden = true;
    film.controls = true;
    film.tabIndex = 0;
  }
  film.controls = false;
  film.tabIndex = -1;
  play.hidden = false;
  film.addEventListener("error", () => unavailable(true));
  film.addEventListener("play", revealControls);
  play.addEventListener("click", () => {
    revealControls();
    film.focus({preventScroll:true});
    if (film.getBoundingClientRect().bottom > innerHeight) film.scrollIntoView({block:"center"});
    film.play().catch(() => { /* Native controls stay available if playback requires another gesture. */ });
  });
  compact.addEventListener("change", showFilm);
  return () => {
    for (const [item, en] of words) item.textContent = t(en, item.dataset.zh);
    const url = "before/" + t("", "?lang=zh-Hant");
    still.href = publicSite + url;
    $("#watch-before").href = offline ? still.href : url;
    showFilm();
  };
})();
