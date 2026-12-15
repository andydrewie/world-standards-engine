'use strict';
(()=>{
const html = document.documentElement;
if (typeof savedReview === 'undefined' || savedReview.id !== html.dataset.release) return;
const [panels,docs] = savedReview.records;
const lang = html.lang === 'zh-Hant' ? 1 : 0;
const node = document.querySelector('main');
const tabs = [...node.querySelectorAll('[data-tab]')];
const translate = document.querySelector('[data-language]');
const other = translate.getAttribute('href');
let key, tab;
const l=(a,b)=>lang?b:a;
const headings={
 'initial':['The first request','原始申請'],
 'change':['The payee changed.','收款人換了。'],
 'limit':['The payee changed.','收款人換了。'],
 'cap':['At the limit','剛好達到上限'],
 'original-amount':['Back to $25,000','恢復原金額'],
 'seller':['Back to the supplier','改付原供應商'],
 'renewed':['New evidence','收到新佐證'],
 'conflict':['Two legal opinions','法律意見相左'],
 'withdrawn':['Confirmation withdrawn','撤回確認'],
 'history':['The earlier finding','歷史結論']};
function show(focus){
  const view=panels[lang][key], lead=node.querySelector('.selected');
  const fixed=['diagram','desk'].includes(tab);
  translate.href=other+'#'+key+'/'+tab;
  for (const a of tabs) a.href='#'+key+'/'+a.dataset.tab;
  const title=node.querySelector('h1');
  title.textContent=tab==='desk'?l('The next reviewer','接手審查'):tab==='diagram'?l('From proposal to review','從提案到審查'):headings[key][lang];
  lead.hidden=fixed;
  node.querySelector('.split label').hidden=fixed;
  lead.innerHTML=view[0];
  node.querySelector('select').value=key;
  for(const el of node.querySelectorAll('[data-item]'))el.innerHTML=view[Number(el.dataset.item)];
  for(const el of node.querySelectorAll('[data-tab]')){
    if(el.dataset.tab===tab)el.setAttribute('aria-current','page');
    else el.removeAttribute('aria-current');
  }
  for(const el of node.querySelectorAll('[data-content]'))el.hidden=el.dataset.content!==tab;
  for(const el of node.querySelectorAll('[data-key]'))el.disabled=el.dataset.key===key;
  for(const raw of node.querySelectorAll('[data-raw]')){
    raw.addEventListener('toggle',()=>{
      if(raw.open)raw.querySelector('pre').textContent=JSON.stringify(docs[raw.dataset.raw],null,2);
    });
  }

  if(focus==='view'){
    const current=node.querySelector('[aria-current=page]');
    current.focus({preventScroll:true});
    if(fixed)window.scrollTo(0,0);
    else current.scrollIntoView({block:'start'});
  }
  if(focus==='decision'){
    lead.focus({preventScroll:true});
    node.querySelector('.split').scrollIntoView({block:'start'});
  }
}
function restore() {
  const [scenario,view] = location.hash.slice(1).split('/');
  key = Object.hasOwn(panels[lang],scenario) ? scenario : 'limit';
  tab = tabs.some(a => a.dataset.tab === view) ? view : 'summary';
  show(null);
}
function select(scenario,view,focus) {
  key = scenario;
  tab = view;
  location.hash = key + '/' + tab;
  show(focus);
}
window.addEventListener('hashchange',()=>{
  if (location.hash !== '#'+key+'/'+tab) restore();
});
node.addEventListener('change',e=>{
  if(e.target.matches('select')) select(e.target.value,tab,'decision');
});
node.addEventListener('click',e=>{
  const el=e.target.closest('[data-key],[data-tab],[data-download]');
  if(!el || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
  e.preventDefault();
  const d=el.dataset;
  if(d.tab) select(key,d.tab,'view');
  if(d.key) select(d.key,'summary','decision');
  if(d.download) {
    const a=document.createElement('a');
    const raw=JSON.stringify(docs[d.download],null,2)+'\n';
    a.href=URL.createObjectURL(new Blob([raw],{type:'application/json'}));
    a.download='WSE-'+d.download+'.json';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),30000);
  }
});
restore();
html.classList.add('ready');
})();
