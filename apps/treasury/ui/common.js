'use strict';
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"']/g, c =>
  ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[c]));
let locale = new URLSearchParams(location.search).get('lang') === 'zh-Hant' ? 1 : 0;
const t = (a,b) => locale ? b : a;
const tr = (words) => esc(words[locale]);
const routes = {
  'hold-proposal':['Hold the advance','暫緩預付'],
  'seek-evidence':['Get more evidence','補齊佐證'],
  'human-review':['Refer for review','送交權責人員審查'],
  reassess:['Reassess the file','重新審查檔案']
};
const reasons = {
  'later-in-file':['Later records exist.','檔案另有較晚的紀錄。'],
  'later-buyer-review':['A newer buyer review exists.','另有較新的買方審查。'],
  'past-action':['The payment date has passed.','已過預定付款日。'],
  'register-unknown':['The current revision is unknown.','未確認最新版本。'],
  'register-newer':['The register lists a newer revision.','登錄簿顯示另有新版。'],
  'file-mismatch':['The file differs from the registered copy.','檔案與登錄版本不符。']
};
function iso(value) {
  return new Intl.DateTimeFormat(t('en-GB','zh-TW'),{timeZone:'UTC',day:'numeric',month:'short',year:'numeric'}).format(new Date(value+'T00:00:00Z'));
}
document.addEventListener('keydown',()=>document.documentElement.classList.add('keyboard'));
document.addEventListener('pointerdown',()=>document.documentElement.classList.remove('keyboard'));
// Native file controls can hide the only distinguishing part of a filename.
// Keep the original input and its File across translations. Never parse the
// local name as markup, send it as evidence or repeat it to a screen reader.
function showFileName(input){
  if(input.nextElementSibling?.classList.contains('file-name'))input.nextElementSibling.remove();
  const file=input.files[0];
  if(!file)return;
  const name=document.createElement('bdi');
  name.className='file-name';
  name.setAttribute('aria-hidden','true');
  name.textContent=file.name;
  input.after(name);
}
function keepFile(replacement,original){
  replacement.replaceWith(original);
  showFileName(original);
}
document.addEventListener('change',event=>{
  if(event.target.matches('input[type=file]'))showFileName(event.target);
});
function amount(v, editable=false){
  if(v == null) return editable ? '' : t('Unknown','不明');
  const cents = BigInt(v), d = cents/100n, tail = cents%100n;
  const decimals = tail===0n ? '' : '.'+String(tail).padStart(2,'0');
  return editable ? String(d)+decimals : '$'+d.toLocaleString('en-US')+decimals;
}
