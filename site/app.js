const validIds = new Set(CARDS.map(c=>c.id));
const resolveId = id => typeof id === 'string' && Object.hasOwn(CARD_ALIASES,id) ? CARD_ALIASES[id] : id;
const readPreference = (key, fallback) => {try {return localStorage.getItem(key) ?? fallback;} catch {return fallback;}};
const writePreference = (key,value) => {try {localStorage.setItem(key,value);} catch { /* preferences remain available for this session */ }};
function loadFavorites(){try {const value=JSON.parse(readPreference("ct:favorites","[]"));return new Set(Array.isArray(value)?value.filter(id=>typeof id==='string').map(resolveId).filter(id=>validIds.has(id)):[]);}catch{return new Set();}}
const CFG = {
 ritual:{name:"Ritual",symbol:"△",color:"#34424E"},
 leadership:{name:"Leadership",symbol:"⬡",color:"#223A53"},
 safeguard:{name:"Safeguard",symbol:"▲",color:"#BF3422"},
 movement:{name:"Movement",symbol:"○",color:"#7E3B16"},
 social:{name:"Social",symbol:"◇",color:"#1D4ED8"}
};
const starSVG = (fav=false)=>`<svg viewBox="0 0 24 24" fill="${fav?'#fbbf24':'none'}" stroke="${fav?'#fbbf24':'#fff'}" stroke-width="1.9" stroke-linejoin="round"><path d="m12 2.9 2.8 5.7 6.3.9-4.55 4.43 1.07 6.27L12 17.2 6.38 20.2l1.07-6.27L2.9 9.5l6.3-.9L12 2.9Z"/></svg>`;
const state = {cat:"all",subtype:"all",query:"",view:readPreference("ct:view","grid")==="list"?"list":"grid",active:null};
let lastFocus=null, detailReturnId=null, settingsFocus=null, aboutFocus=null;
let favorites = loadFavorites();
const els = {
 app:document.getElementById("app"), deck:document.getElementById("deck"), topCount:document.getElementById("topCount"),
 resultLabel:document.getElementById("resultLabel"), search:document.getElementById("searchInput"),
 clear:document.getElementById("clearSearch"), searchMeta:document.getElementById("searchMeta"), empty:document.getElementById("empty"),
 chips:document.getElementById("catChips"), subrow:document.getElementById("subtypeRow"), subchips:document.getElementById("subtypeChips"),
 modal:document.getElementById("detailModal"), img:document.getElementById("detailImg"), detailFav:document.getElementById("detailFav"),
 dockLabel:document.getElementById("dockLabel"), settings:document.getElementById("settingsSheet"), favStats:document.getElementById("favStats"),
 aboutCounts:document.getElementById("aboutCounts"), viewIcon:document.getElementById("viewIcon")
};
const catOrder=["ritual","leadership","safeguard","movement","social"];
function printInstructions(c){const p=c.print;if(!p)return "";return [p.hook,...p.contexts.map(x=>`${x.label}: ${x.text}`),"How to use",...p.steps.map((x,i)=>`${i+1}. ${x}`),"Tips",...p.tips].join("\n");}
function counts(){
 const o={}; catOrder.forEach(k=>o[k]=CARDS.filter(c=>c.catKey===k).length); return o;
}
const fixedCounts=counts();
function visibleCards(){
 const q=state.query.trim().toLowerCase();
 return CARDS.filter(c=>{
   if(state.cat==="favorites" && !favorites.has(c.id)) return false;
   if(!["all","favorites"].includes(state.cat) && c.catKey!==state.cat) return false;
   if(state.cat==="social" && state.subtype!=="all" && (c.subtype||"").toLowerCase()!==state.subtype) return false;
   if(q){
     const hay=[c.title,c.category,c.duration,c.durationSource,c.subtype,c.search,c.preview,c.transcript,printInstructions(c),...Object.keys(CARD_ALIASES).filter(id=>CARD_ALIASES[id]===c.id)].join(" ").toLowerCase();
     if(!hay.includes(q)) return false;
   }
   return true;
 });
}
function renderCategoryChips(){
 const favCount=favorites.size;
 const specs=[["all","All",CARDS.length,""],...catOrder.map(k=>[k,CFG[k].name,fixedCounts[k],CFG[k].symbol]),["favorites","Favorites",favCount,"★"]];
 els.chips.innerHTML=specs.map(([k,n,count,sym])=>`<button class="chip ${state.cat===k?'active':''}" aria-pressed="${state.cat===k}" data-cat="${k}">${sym?`<span class="sym">${sym}</span>`:""}${n} (${count})</button>`).join("");
 els.chips.querySelectorAll(".chip").forEach(btn=>btn.addEventListener("click",()=>{
   state.cat=btn.dataset.cat; state.subtype="all"; renderAll();
   requestAnimationFrame(()=>{const replacement=document.querySelector(`.chip[data-cat="${state.cat}"]`);replacement?.focus({preventScroll:true});replacement?.scrollIntoView({behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"instant":"smooth",inline:"center",block:"nearest"})});
 }));
}
function renderSubtypeChips(){
 if(state.cat!=="social"){els.subrow.classList.remove("show");els.subchips.innerHTML="";return}
 const subs=["REFLECTION","CONNECTION","CELEBRATION","BELONGING","CURIOSITY","TEAM"];
 const sc={}; subs.forEach(s=>sc[s]=CARDS.filter(c=>c.catKey==="social"&&c.subtype===s).length);
 els.subrow.classList.add("show");
 els.subchips.innerHTML=[["all","All",fixedCounts.social],...subs.filter(s=>sc[s]).map(s=>[s.toLowerCase(),s,sc[s]])]
   .map(([k,n,c])=>`<button class="subchip ${state.subtype===k?'active':''}" aria-pressed="${state.subtype===k}" data-sub="${k}">${n} ${c}</button>`).join("");
 els.subchips.querySelectorAll(".subchip").forEach(b=>b.addEventListener("click",()=>{state.subtype=b.dataset.sub;renderAll();els.subchips.querySelector(`[data-sub="${state.subtype}"]`)?.focus({preventScroll:true})}));
}
function tileHTML(c){
 const fav=favorites.has(c.id);
 return `<article class="tile" aria-label="${c.category} card ${c.number}: ${escapeHTML(c.title)}" data-id="${c.id}" style="--family:${c.color};--family-dark:${c.dark}">
   <div class="grid-content">
     <div class="thumb-preview"><img loading="lazy" decoding="async" src="${c.image}" alt="" aria-hidden="true"><button class="favbtn thumb-fav ${fav?'isfav':''}" data-fav="${c.id}" aria-pressed="${fav}" aria-label="${fav?'Remove from':'Add to'} favorites">${starSVG(fav)}</button></div>
     <div class="tile-footer"><div class="footer-kicker"><span class="footer-num">#${c.number}</span><span>${escapeHTML(c.category)}</span></div><button class="open-card footer-title" type="button">${escapeHTML(c.title)}</button><div class="footer-tags"><span>${c.symbol} ${escapeHTML(c.category)}</span><span>${escapeHTML(c.duration)}</span>${c.subtype?`<span>${escapeHTML(c.subtype)}</span>`:""}</div></div>
   </div>
   <div class="list-content"><div class="tile-top"><div class="num">#${c.number}</div><button class="favbtn ${fav?'isfav':''}" data-fav="${c.id}" aria-pressed="${fav}" aria-label="${fav?'Remove from':'Add to'} favorites">${starSVG(fav)}</button></div><div class="meta"><span class="familytag">${c.symbol} ${c.category.toUpperCase()}</span><span class="duration">${escapeHTML(c.duration)}</span></div><div class="title">${escapeHTML(c.title)}</div>${c.subtype?`<div class="subtype">${escapeHTML(c.subtype)}</div>`:""}<div class="preview">${escapeHTML(c.print?.hook||c.preview||"")}</div><button class="open-card openline" type="button">Open card</button></div>
 </article>`;
}
function renderCards(){
 const list=visibleCards();
 document.body.classList.toggle("listmode",state.view==="list");
 els.deck.innerHTML=list.map(tileHTML).join("");
 els.empty.classList.toggle("show",list.length===0);
 els.resultLabel.textContent=`${list.length} card${list.length===1?'':'s'}`;
 els.topCount.textContent=`${list.length} of ${CARDS.length} cards`;
 els.searchMeta.textContent=state.query?`${list.length} result${list.length===1?'':'s'} found`:"";
 els.clear.classList.toggle("show",!!state.query); document.getElementById("randomBtn").disabled=!list.length;
 els.deck.querySelectorAll(".tile").forEach(tile=>{
   tile.addEventListener("click",e=>{if(e.target.closest(".favbtn"))return;openDetail(tile.dataset.id)});
   
 });
 els.deck.querySelectorAll(".favbtn").forEach(btn=>btn.addEventListener("click",e=>{e.stopPropagation();toggleFavorite(btn.dataset.fav)}));
}
function renderAll(){renderCategoryChips();renderSubtypeChips();renderCards();renderSettingsStats()}
function toggleFavorite(id){
 if(favorites.has(id))favorites.delete(id);else favorites.add(id);
 writePreference("ct:favorites",JSON.stringify([...favorites]));
 const focused=document.activeElement?.dataset?.fav===id; renderAll();
 if(focused){const replacement=[...els.deck.querySelectorAll(".favbtn")].find(b=>b.dataset.fav===id&&b.getClientRects().length);(replacement||els.search).focus({preventScroll:true});}
 if(state.active===id){updateDetailFavorite();updateDock();}
}
function escapeHTML(s){return String(s??"").replace(/[&<>"']/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[m]))}
function currentList(){return visibleCards()}
function openDetail(id){
 id=resolveId(id); const c=CARDS.find(x=>x.id===id); if(!c)return;
 if(!els.modal.classList.contains("open")){lastFocus=document.activeElement;detailReturnId=lastFocus?.closest(".tile")?.dataset.id||null;}
 state.active=id; els.img.src=c.image; els.img.alt=`${c.category} card ${c.number}: ${c.title}`;
 document.getElementById("cardTextPreview").textContent=(c.transcript||printInstructions(c)||c.preview||"")+(c.catKey==="social"?"\n\nPassing is always allowed. Keep names and details private if you prefer.":""); document.getElementById("cardTextLabel").textContent=c.transcript?"Card text":c.print?"Card instructions (print edition)":"Card text preview (partial)"; renderRelatedLinks(c);
 els.modal.classList.add("open"); els.app.inert=true; document.body.style.overflow="hidden"; updateDetailFavorite(); updateDock();
 setTimeout(()=>document.getElementById("hotClose").focus({preventScroll:true}),0);
}
function renderRelatedLinks(c){
 const box=document.getElementById("relatedLinks");
 const rel=(c.related||[]).map(r=>CARDS.find(x=>x.id===r.id)).filter(Boolean);
 if(!rel.length){box.innerHTML='<span class="related-empty">No related card in the compiled deck.</span>';return;}
 box.innerHTML=rel.map(r=>`<button class="related-link" data-related="${r.id}">#${r.number} ${escapeHTML(r.title)}</button>`).join("");
 box.querySelectorAll(".related-link").forEach(b=>b.addEventListener("click",()=>{openDetail(b.dataset.related);document.getElementById("detailInner").scrollTop=0;}));
}
function closeDetail(){els.modal.classList.remove("open");els.img.removeAttribute("src");state.active=null;els.app.inert=false;document.body.style.overflow="";const replacement=[...els.deck.querySelectorAll(".tile")].find(t=>t.dataset.id===detailReturnId)?.querySelector(state.view==="list"?".list-content .open-card":".grid-content .open-card");if(lastFocus&&document.contains(lastFocus))lastFocus.focus({preventScroll:true});else (replacement||els.search).focus({preventScroll:true});lastFocus=null;detailReturnId=null;}
function navigate(delta){
 const list=currentList(); if(!list.length||!state.active)return;
 let i=list.findIndex(c=>c.id===state.active); if(i<0)i=delta>0?-1:0; i=(i+delta+list.length)%list.length; openDetail(list[i].id);
 document.getElementById("detailInner").scrollTop=0;
}
function updateDock(){
 const c=CARDS.find(x=>x.id===state.active); if(!c)return;
 const list=currentList(),i=list.findIndex(x=>x.id===c.id);
 els.dockLabel.textContent=`${c.category} #${c.number}${i>=0?` · ${i+1}/${list.length}`:""}`;
 for(const id of ["hotPrev","hotNext","dockPrev","dockNext"])document.getElementById(id).disabled=!list.length;
}
function updateDetailFavorite(){
 if(!state.active)return; const fav=favorites.has(state.active); els.detailFav.innerHTML=starSVG(fav);els.detailFav.classList.toggle("isfav",fav);els.detailFav.setAttribute("aria-pressed",String(fav));els.detailFav.setAttribute("aria-label",fav?"Remove from favorites":"Add to favorites");
}
document.getElementById("hotPrev").onclick=()=>navigate(-1);document.getElementById("dockPrev").onclick=()=>navigate(-1);
document.getElementById("hotNext").onclick=()=>navigate(1);document.getElementById("dockNext").onclick=()=>navigate(1);
document.getElementById("hotClose").onclick=closeDetail;document.getElementById("dockClose").onclick=closeDetail;
els.detailFav.onclick=()=>toggleFavorite(state.active);
els.modal.addEventListener("click",e=>{if(e.target===els.modal)closeDetail()});
let touchX=null,touchY=null;
els.modal.addEventListener("touchcancel",()=>{touchX=touchY=null;},{passive:true});
els.modal.addEventListener("touchstart",e=>{if(e.touches.length!==1){touchX=touchY=null;return;}const t=e.changedTouches[0];touchX=t.clientX;touchY=t.clientY},{passive:true});
els.modal.addEventListener("touchend",e=>{if(touchX===null)return;const t=e.changedTouches[0],dx=t.clientX-touchX,dy=t.clientY-touchY;touchX=touchY=null;if(Math.abs(dx)>70&&Math.abs(dx)>Math.abs(dy)*1.25)navigate(dx<0?1:-1)},{passive:true});
document.addEventListener("keydown",e=>{if(document.getElementById("aboutSheet")?.classList.contains("open")){if(e.key==="Escape")closeAbout();return}if(els.settings.classList.contains("open")){if(e.key==="Escape")closeSettings();return}if(!els.modal.classList.contains("open"))return;if(e.key==="Escape")closeDetail();if(e.key==="ArrowLeft")navigate(-1);if(e.key==="ArrowRight")navigate(1)});
els.search.addEventListener("input",()=>{state.query=els.search.value;renderCards()});els.clear.onclick=()=>{els.search.value="";state.query="";els.search.focus();renderCards()};
document.getElementById("randomBtn").onclick=()=>{const list=currentList();if(list.length)openDetail(list[Math.floor(Math.random()*list.length)].id)};
document.getElementById("viewBtn").onclick=()=>{state.view=state.view==="grid"?"list":"grid";writePreference("ct:view",state.view);renderCards();updateViewIcon()};
function updateViewIcon(){els.viewIcon.innerHTML=state.view==="grid"?'<rect x="4" y="4" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1"/>':'<rect x="4" y="5" width="16" height="5" rx="1.3"/><rect x="4" y="14" width="16" height="5" rx="1.3"/>'}
function openSettings(){settingsFocus=document.activeElement;els.settings.classList.add("open");els.app.inert=true;document.body.style.overflow="hidden";renderSettingsStats();document.getElementById("settingsClose").focus()}
function closeSettings(){els.settings.classList.remove("open");els.app.inert=false;document.body.style.overflow="";if(settingsFocus&&document.contains(settingsFocus))settingsFocus.focus({preventScroll:true});settingsFocus=null}
document.getElementById("settingsBtn").addEventListener("click",openSettings);document.getElementById("settingsClose").addEventListener("click",closeSettings);
const aboutSheet=document.getElementById("aboutSheet");
function openAbout(){aboutFocus=els.settings.classList.contains("open")?settingsFocus:document.activeElement;if(els.settings.classList.contains("open"))closeSettings();aboutSheet.classList.add("open");els.app.inert=true;document.body.style.overflow="hidden";document.getElementById("aboutClose").focus({preventScroll:true});}
function closeAbout(){aboutSheet.classList.remove("open");els.app.inert=false;document.body.style.overflow="";(aboutFocus&&document.contains(aboutFocus)?aboutFocus:document.getElementById("brandBtn")).focus({preventScroll:true});aboutFocus=null;}
document.getElementById("brandBtn").addEventListener("click",openAbout);
document.getElementById("aboutBtn").addEventListener("click",openAbout);
document.getElementById("aboutClose").addEventListener("click",closeAbout);
aboutSheet.addEventListener("click",e=>{if(e.target===aboutSheet)closeAbout()});
els.settings.addEventListener("click",e=>{if(e.target===els.settings)closeSettings()});
document.getElementById("clearFavs").onclick=()=>{if(!favorites.size)return;if(confirm("Clear all favorites?")){favorites.clear();writePreference("ct:favorites","[]");renderAll()}};
function renderSettingsStats(){
 els.favStats.innerHTML=catOrder.map(k=>`<span>${CFG[k].name}</span><strong>${[...favorites].filter(id=>id.startsWith(k+"-")).length}</strong>`).join("")+`<span>Total</span><strong>${favorites.size}</strong>`;
 els.aboutCounts.textContent=`${CARDS.length} cards total: ${fixedCounts.ritual} Ritual, ${fixedCounts.leadership} Leadership, ${fixedCounts.safeguard} Safeguard, ${fixedCounts.movement} Movement, and ${fixedCounts.social} Social.`;
}
function applyTheme(mode){
 if(!["light","dark","system"].includes(mode))mode="system";
 writePreference("ct:theme",mode);document.querySelectorAll('input[name="theme"]').forEach(r=>r.checked=r.value===mode);
 const light=mode==="light"||(mode==="system"&&matchMedia("(prefers-color-scheme: light)").matches);document.body.classList.toggle("light",light);
}
document.querySelectorAll('input[name="theme"]').forEach(r=>r.addEventListener("change",()=>applyTheme(r.value)));
matchMedia("(prefers-color-scheme: light)").addEventListener?.("change",()=>{if((readPreference("ct:theme","system"))==="system")applyTheme("system")});
applyTheme(readPreference("ct:theme","system"));updateViewIcon();renderAll();


// Keep keyboard focus in the open overlay; the background is inert.
document.addEventListener("keydown",e=>{
 if(e.key!=="Tab")return;
 const dialog=document.querySelector(".modal.open, .sheet.open");
 if(!dialog)return;
 const focusable=[...dialog.querySelectorAll('button:not(:disabled), a[href], input:not(:disabled), summary, [tabindex="0"]')].filter(el=>el.getClientRects().length&&getComputedStyle(el).visibility!=="hidden");
 if(!focusable.length)return;
 const first=focusable[0],last=focusable[focusable.length-1];
 if(e.shiftKey&&(document.activeElement===first||!dialog.contains(document.activeElement))){e.preventDefault();last.focus();}
 else if(!e.shiftKey&&(document.activeElement===last||!dialog.contains(document.activeElement))){e.preventDefault();first.focus();}
});
if(document.documentElement.dataset.offline==="true"&&"serviceWorker" in navigator&&isSecureContext){
 const status=document.getElementById("offlineStatus");
 const ready=()=>{if(status)status.textContent=navigator.serviceWorker.controller?"Available offline on this browser.":"Preparing offline copy…";};
 navigator.serviceWorker.addEventListener("controllerchange",ready);
 navigator.serviceWorker.register("sw.js",{updateViaCache:"none"}).then(ready).catch(()=>{if(status)status.textContent="Offline cache unavailable. Download the offline file instead.";});
 ready();
}
