"use strict";

// Only the fixed question and its prepared public link can leave this page.
// Never copy the sender's address bar, referrer, local files or query parameters.
const zh = document.documentElement.lang === "zh-Hant";
const t = (en, tw) => zh ? tw : en;
const publicBase = "https://andydrewie.github.io/world-standards-engine/reviews/";
let lastCopy = 0;

for (const choice of document.querySelectorAll(".choice")) {
  const link = choice.querySelector("a");
  const subject = link.querySelector("small").textContent;
  const question = link.querySelector("span").textContent;
  const address = new URL(link.getAttribute("href"), publicBase);
  if (!address.href.startsWith("https://andydrewie.github.io/world-standards-engine/")) continue;
  const message = t("WSE simulation · ", "WSE 模擬案例 · ") + question + "\n" + address.href;
  const button = document.createElement("button");
  button.type = "button";
  const action = t("Copy question and link", "複製問題和連結");
  button.title = action;
  button.setAttribute("aria-label", action + " · " + subject);
  button.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="8" y="8" width="12" height="13" rx="2"/><path d="M5 16H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/></svg>';
  button.onclick = async () => {
    const attempt = ++lastCopy;
    for (const node of document.querySelectorAll(".choice textarea, .choice output")) node.remove();
    try {
      await navigator.clipboard.writeText(message);
      if (lastCopy !== attempt) return;
      const badge = document.createElement("output");
      badge.textContent = t("Copied", "已複製");
      choice.append(badge);
      setTimeout(() => badge.remove(), 2600);
    } catch {
      if (lastCopy !== attempt) return;
      // A selected, read-only copy also works inside restricted app browsers.
      const field = document.createElement("textarea");
      field.readOnly = true;
      field.value = message;
      field.setAttribute("aria-label", t("Copy this text manually", "請手動複製這段文字"));
      choice.append(field);
      field.focus();
      field.select();
    }
  };
  choice.append(button);
}
