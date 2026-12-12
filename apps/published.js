"use strict";
// Build-owned payload names only. A whole-origin replacement is outside this check.
const published = (() => {
  const pins = JSON.parse(document.getElementById("wse-packets").textContent);

  async function checked(name) {
    if (!Object.hasOwn(pins, name)) throw Error("Unlisted file / 未列入清單");
    const response = await fetch(name, { cache: "no-cache" });
    if (!response.ok) throw Error("Unavailable / 無法取得檔案");
    const bytes = await response.arrayBuffer();
    const sum = await crypto.subtle.digest("SHA-256", bytes);
    const hash = Array.from(new Uint8Array(sum), x => x.toString(16).padStart(2, "0")).join("");
    if (hash !== pins[name]) throw Error("Version mismatch. Reload to retry. / 版本不符，請重新載入。");
    return bytes;
  }

  async function json(name) {
    return JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(await checked(name)));
  }

  async function download(name, filename = name) {
    const bytes = await checked(name);
    const type = name.endsWith(".zip") ? "application/zip" : "application/json";
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([bytes], { type }));
    a.download = filename;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 3000);
  }
  return Object.freeze({ json, download });
})();
