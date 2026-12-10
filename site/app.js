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
const starSVG = (fav=false)=>`<svg viewBox="0 0 24 24" fill="${fav?'#fbbf24':'none'}" stroke="currentColor" aria-hidden="true" focusable="false" stroke-width="1.9" stroke-linejoin="round"><path d="m12 2.9 2.8 5.7 6.3.9-4.55 4.43 1.07 6.27L12 17.2 6.38 20.2l1.07-6.27L2.9 9.5l6.3-.9L12 2.9Z"/></svg>`;
const state = {cat:"all",subtype:"all",query:"",view:readPreference("ct:view","grid")==="list"?"list":"grid",active:null};
let lastFocus=null, detailReturnId=null, settingsFocus=null, aboutFocus=null;
let favorites = loadFavorites();
const els = {
 app:document.getElementById("app"), deck:document.getElementById("deck"),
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
 els.chips.innerHTML=specs.map(([k,n,count,sym])=>`<button class="chip ${state.cat===k?'active':''}" aria-pressed="${state.cat===k}" aria-label="${n} (${count})" data-cat="${k}">${sym?`<span class="sym">${sym}</span>`:""}${n}<span class="chip-count"> (${count})</span></button>`).join("");
 els.chips.querySelectorAll(".chip").forEach(btn=>btn.addEventListener("click",()=>{
   state.cat=btn.dataset.cat; state.subtype="all"; renderAll();
   const replacement=document.querySelector(`.chip[data-cat="${state.cat}"]`);
   replacement?.focus({preventScroll:true});
   replacement?.scrollIntoView({behavior:"instant",inline:"nearest",block:"nearest"});
 }));
}
function renderSubtypeChips(){
 const select=document.getElementById("subtypeSelect");
 if(state.cat!=="social"){els.subrow.classList.remove("show");els.subchips.innerHTML="";select.innerHTML="";return}
 const subs=["REFLECTION","CONNECTION","CELEBRATION","BELONGING","CURIOSITY","TEAM"];
 const sc={}; subs.forEach(s=>sc[s]=CARDS.filter(c=>c.catKey==="social"&&c.subtype===s).length);
 const choices=[["all","All types",fixedCounts.social],...subs.filter(s=>sc[s]).map(s=>[s.toLowerCase(),s[0]+s.slice(1).toLowerCase(),sc[s]])];
 els.subrow.classList.add("show");
 els.subchips.innerHTML=choices.map(([k,n,c])=>`<button class="subchip ${state.subtype===k?'active':''}" aria-pressed="${state.subtype===k}" data-sub="${k}">${n} (${c})</button>`).join("");
 select.innerHTML=choices.map(([k,n,c])=>`<option value="${k}">${n} (${c})</option>`).join("");
 select.value=state.subtype;
 els.subchips.querySelectorAll(".subchip").forEach(b=>b.addEventListener("click",()=>{state.subtype=b.dataset.sub;renderAll();els.subchips.querySelector(`[data-sub="${state.subtype}"]`)?.focus({preventScroll:true})}));
}
document.getElementById("subtypeSelect").onchange=e=>{state.subtype=e.target.value;renderAll();};
function metaHTML(c, includeCategory=true){
 return [includeCategory?c.symbol+" "+c.category+" #"+c.number:"#"+c.number,c.duration,c.subtype?c.subtype.toLowerCase().replace(/^./,s=>s.toUpperCase()):""].filter(Boolean).join(" · ");
}
// Select complete sentences from the canonical digital introduction, not print copy.
function cardPreview(c){
 if(!c.transcript)return c.preview||c.print?.hook||"";
 const sections=nativeSections(c);
 const intro=sections.find(s=>/^introduction$/i.test(s.heading))?.lines.join(" ").replace(/\s+/g," ").trim()||"";
 if(!intro)return c.preview||c.print?.hook||"";
 const hook=c.catKey==="social"?sections[0].lines.join(" ").replace(/\s+/g," ").trim().replace(/^[“"‘]|[”"’]$/g,""):"";
 const normalize=s=>s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu," ").trim();
 const prefix=hook&&!normalize(intro).includes(normalize(hook))?hook:"";
 if(intro.length<=200)return [prefix,intro].filter(Boolean).join(" ");
 const sentences=intro.match(/.+?(?:[.!?]+[”’"']?(?=\s|$)|$)/g)||[intro];
 let excerpt="";
 for(const sentence of sentences){
   const part=sentence.trim();if(!part)continue;
   const next=[excerpt,part].filter(Boolean).join(" ");
   const length=next.length+(prefix?prefix.length+1:0);
   if(excerpt&&length>240&&(excerpt.length>=90||length>320))break;
   excerpt=next;
 }
 return [prefix,excerpt||intro].filter(Boolean).join(" ");
}
function tileHTML(c){
 const fav=favorites.has(c.id);
 return `<article class="tile" data-id="${c.id}" style="--family:${CFG[c.catKey].color}">
   <header class="tile-header">
     <h2 class="tile-heading"><button class="open-card" type="button" aria-label="Open ${escapeHTML(c.title)}">${escapeHTML(c.title)}</button></h2>
     <button class="favbtn ${fav?'isfav':''}" type="button" data-fav="${c.id}" aria-pressed="${fav}" aria-label="${fav?'Remove':'Add'} ${escapeHTML(c.title)} ${fav?'from':'to'} favorites">${starSVG(fav)}</button>
   </header>
   <p class="card-meta">${escapeHTML(metaHTML(c))}</p>
   <p class="tile-description">${escapeHTML(cardPreview(c))}</p>
 </article>`;
}
function renderCards(){
 const list=visibleCards();
 document.body.classList.toggle("listmode",state.view==="list");
 els.deck.innerHTML=list.map(tileHTML).join("");
 els.empty.classList.toggle("show",list.length===0);
 document.getElementById("emptyMessage").textContent=state.cat==="favorites"&&!favorites.size?"No favorites yet. Use a card’s star to save it here.":"No cards match the current filters.";
 els.resultLabel.textContent=`${list.length} card${list.length===1?'':'s'}`;
 
 els.searchMeta.hidden=true;
 els.clear.classList.toggle("show",!!state.query); document.getElementById("randomBtn").disabled=!list.length;
 els.deck.querySelectorAll(".tile").forEach(tile=>{
   tile.addEventListener("click",e=>{if(e.target.closest(".favbtn"))return;openDetail(tile.dataset.id)});
   
 });
 els.deck.querySelectorAll(".favbtn").forEach(btn=>btn.addEventListener("click",e=>{e.stopPropagation();toggleFavorite(btn.dataset.fav)}));
}
function renderAll(){renderCategoryChips();renderSubtypeChips();renderCards();renderSettingsStats()}
document.getElementById("resetFilters").onclick=()=>{state.cat="all";state.subtype="all";state.query="";els.search.value="";renderAll();els.search.focus();};
function toggleFavorite(id){
 if(favorites.has(id))favorites.delete(id);else favorites.add(id);
 writePreference("ct:favorites",JSON.stringify([...favorites]));
 const focused=document.activeElement?.dataset?.fav===id; renderAll();
 if(focused){const replacement=[...els.deck.querySelectorAll(".favbtn")].find(b=>b.dataset.fav===id&&b.getClientRects().length);(replacement||els.search).focus({preventScroll:true});}
 if(state.active===id){updateDetailFavorite();updateDock();}
}
function escapeHTML(s){return String(s??"").replace(/[&<>"']/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[m]))}
function currentList(){return visibleCards()}
// Present complete digital text when available. Only known historical UI chrome is removed.
function nativeSections(c){
 const lines=c.transcript.split(/\r?\n/);
 const first=lines.findIndex(line=>/^[“"‘]/.test(line.trim()));
 const historical=lines[0].trim()==="‹"&&first>=0;
 const from=historical?first:0;
 const tail=lines.findIndex((line,i)=>i>from&&/^Related Cards\s*$/i.test(line.trim()));
 const cleaned=lines.slice(from,tail>=0?tail:undefined).filter(line=>!/^←\s*Swipe to navigate\s*→$/i.test(line.trim()));
 const sections=[];let current={heading:"",lines:[]};sections.push(current);
 for(const line of cleaned){
   const match=line.trim().match(/^(Introduction|When to use|Steps|Tips|Origin)(?::\s*(.*))?$/i);
   if(match){current={heading:match[1],lines:match[2]?[match[2]]:[]};sections.push(current);}
   else current.lines.push(line);
 }
 return sections;
}
function nativeTranscript(c){
 return nativeSections(c).map((s,index)=>{
   const heading=s.heading?'<h3>'+escapeHTML(s.heading)+'</h3>':'';
   const opening=index===0&&!s.heading; // the card's own hook line, before Introduction
   const body=s.lines.join("\n").trim();
   if(!body)return heading;
   const ordered=/^steps$/i.test(s.heading);
   const bullet=/^(when to use|tips)$/i.test(s.heading);
   if(ordered||bullet){
     const marker=ordered?/^\d+\.\s*/:/^[-–•]\s*/;
     const pieces=[];let current=null;
     for(const line of body.split("\n")){
       const t=line.trim();if(!t)continue;
       if(marker.test(t)){current={item:true,text:t.replace(marker,"")};pieces.push(current);}
       else if(current){current.text+=(current.text?" ":"")+t;}
       else{current={item:false,text:t};pieces.push(current);}
     }
     if(pieces.some(x=>x.item)){
       let out="",listOpen=false;const tag=ordered?"ol":"ul";
       for(const piece of pieces){
         if(piece.item){if(!listOpen){out+="<"+tag+">";listOpen=true;}out+="<li>"+escapeHTML(piece.text)+"</li>";}
         else{if(listOpen){out+="</"+tag+">";listOpen=false;}out+="<p>"+escapeHTML(piece.text)+"</p>";}
       }
       return heading+out+(listOpen?"</"+tag+">":"");
     }
   }
   return heading+body.split(/\n\s*\n/).map(x=>(opening?'<p class="card-hook">':'<p>')+escapeHTML(x.replace(/\n/g," ").trim())+'</p>').join("");
 }).join("");
}
function renderDetailContent(c){
 const p=c.print;
 const preview=c.preview||"";
 const quotePrefix=preview.match(/^[“"](.+?)[”"]\s*/);
 const intro=quotePrefix&&quotePrefix[1].replace(/[.!?]+$/,"")===p.hook.replace(/[.!?]+$/,"")?preview.slice(quotePrefix[0].length):preview;
 const source=document.getElementById("originalSource");
 source.open=false;els.img.removeAttribute("src");
 document.getElementById("sourceNote").textContent=c.transcriptSource?.startsWith("OCR")?"Text recovered from this source image. Please report any difference you notice. The image may show historical controls and counts.":c.transcript?"Reference artwork. Any controls or counts inside the image are historical.":"The text above is from the print edition; full original wording is in this image.";
 document.getElementById("detailContent").innerHTML=c.transcript?nativeTranscript(c):
   `<p class="card-hook">${escapeHTML(p.hook)}</p><h3>Overview</h3><p>${escapeHTML(intro)}</p><h3>When to use</h3><ul>${p.contexts.map(x=>`<li><strong>${escapeHTML(x.label)}:</strong> ${escapeHTML(x.text)}</li>`).join("")}</ul><h3>Steps</h3><ol>${p.steps.map(x=>`<li>${escapeHTML(x)}</li>`).join("")}</ol><h3>Tips</h3><ul>${p.tips.map(x=>`<li>${escapeHTML(x)}</li>`).join("")}</ul><p class="source-note">From the print edition. Full original wording is in the reference below.</p>`;
 if(c.catKey==="social")document.getElementById("detailContent").insertAdjacentHTML("beforeend","<p>Passing is always allowed. Keep names and details private if you prefer.</p>");
 source.ontoggle=()=>{if(source.open&&state.active===c.id){els.img.src=c.image;els.img.alt=c.title+" — archived source card";}};
}
function resetDetailScroll(){document.getElementById("detailInner").scrollTop=0;document.getElementById("detailBody").scrollTop=0;}
function openDetail(id){
 id=resolveId(id); const c=CARDS.find(x=>x.id===id); if(!c)return;
 if(!els.modal.classList.contains("open")){lastFocus=document.activeElement;detailReturnId=lastFocus?.closest(".tile")?.dataset.id||null;}
 state.active=id; const reader=document.getElementById("detailInner"); reader.style.setProperty("--family",CFG[c.catKey].color); reader.style.setProperty("--reading",c.dark); document.getElementById("detailTitle").textContent=c.title; document.getElementById("detailMeta").textContent=metaHTML(c); renderDetailContent(c);
 renderRelatedLinks(c);
 els.modal.classList.add("open"); els.app.inert=true; document.body.style.overflow="hidden"; updateDetailFavorite(); updateDock();
 resetDetailScroll(); if(!els.modal.contains(document.activeElement)||document.activeElement?.closest("#relatedPanel"))document.getElementById("detailTitle").focus({preventScroll:true});
}
function renderRelatedLinks(c){
 const box=document.getElementById("relatedLinks");
 const rel=(c.related||[]).map(r=>CARDS.find(x=>x.id===r.id)).filter(Boolean);
 document.getElementById("relatedPanel").hidden=!rel.length;
 if(!rel.length){box.innerHTML="";return;}
 box.innerHTML=rel.map(r=>`<button class="related-link" data-related="${r.id}" aria-label="${escapeHTML(r.title)}, ${escapeHTML(r.category)} card ${r.number}">${escapeHTML(r.title)} <span class="related-meta">${escapeHTML(r.category)} #${r.number}</span></button>`).join("");
 box.querySelectorAll(".related-link").forEach(b=>b.addEventListener("click",()=>{openDetail(b.dataset.related);}));
}
function closeDetail(){els.modal.classList.remove("open");els.img.removeAttribute("src");state.active=null;els.app.inert=false;document.body.style.overflow="";const replacement=[...els.deck.querySelectorAll(".tile")].find(t=>t.dataset.id===detailReturnId)?.querySelector(".open-card");if(lastFocus&&document.contains(lastFocus))lastFocus.focus({preventScroll:true});else (replacement||els.search).focus({preventScroll:true});lastFocus=null;detailReturnId=null;}
function navigate(delta){
 const list=currentList(); if(!list.length||!state.active)return;
 let i=list.findIndex(c=>c.id===state.active); if(i<0)i=delta>0?-1:0; i=(i+delta+list.length)%list.length; openDetail(list[i].id);
}
function updateDock(){
 const c=CARDS.find(x=>x.id===state.active); if(!c)return;
 const list=currentList(),i=list.findIndex(x=>x.id===c.id);
 els.dockLabel.textContent=i>=0?`${i+1} / ${list.length}`:"Related card";
 for(const id of ["dockPrev","dockNext"])document.getElementById(id).disabled=!list.length;
}
function updateDetailFavorite(){
 if(!state.active)return; const fav=favorites.has(state.active); els.detailFav.innerHTML=starSVG(fav);els.detailFav.classList.toggle("isfav",fav);els.detailFav.setAttribute("aria-pressed",String(fav));els.detailFav.setAttribute("aria-label",fav?"Remove from favorites":"Add to favorites");
}
document.getElementById("dockPrev").onclick=()=>navigate(-1);
document.getElementById("dockNext").onclick=()=>navigate(1);
document.getElementById("dockClose").onclick=closeDetail;
els.detailFav.onclick=()=>toggleFavorite(state.active);
els.modal.addEventListener("click",e=>{if(e.target===els.modal)closeDetail()});
let touchX=null,touchY=null;
els.modal.addEventListener("touchcancel",()=>{touchX=touchY=null;},{passive:true});
els.modal.addEventListener("touchstart",e=>{if(e.touches.length!==1||e.target.closest("button,a,summary,#originalSource")){touchX=touchY=null;return;}const t=e.changedTouches[0];touchX=t.clientX;touchY=t.clientY},{passive:true});
els.modal.addEventListener("touchend",e=>{if(touchX===null)return;const t=e.changedTouches[0],dx=t.clientX-touchX,dy=t.clientY-touchY;touchX=touchY=null;if(!window.getSelection()?.toString()&&Math.abs(dx)>70&&Math.abs(dx)>Math.abs(dy)*1.5)navigate(dx<0?1:-1)},{passive:true});
document.addEventListener("keydown",e=>{if(document.getElementById("aboutSheet")?.classList.contains("open")){if(e.key==="Escape")closeAbout();return}if(els.settings.classList.contains("open")){if(e.key==="Escape")closeSettings();return}if(!els.modal.classList.contains("open"))return;if(e.key==="Escape")closeDetail();if(!window.getSelection()?.toString()&&!e.target.closest("#originalSource")){if(e.key==="ArrowLeft"){e.preventDefault();navigate(-1);}if(e.key==="ArrowRight"){e.preventDefault();navigate(1);}}});
els.search.addEventListener("input",()=>{state.query=els.search.value;renderCards()});els.clear.onclick=()=>{els.search.value="";state.query="";els.search.focus();renderCards()};
document.getElementById("randomBtn").onclick=()=>{const list=currentList();if(list.length)openDetail(list[Math.floor(Math.random()*list.length)].id)};
document.getElementById("viewBtn").onclick=()=>{state.view=state.view==="grid"?"list":"grid";writePreference("ct:view",state.view);renderCards();updateViewIcon()};
function updateViewIcon(){
 const btn=document.getElementById("viewBtn"),grid=state.view==="grid";
 btn.setAttribute("aria-label",grid?"Switch to list view":"Switch to grid view");btn.title=btn.getAttribute("aria-label");
 document.getElementById("viewLabel").textContent=grid?"List":"Grid";
 els.viewIcon.innerHTML=grid?'<rect x="4" y="5" width="16" height="5" rx="1.3"/><rect x="4" y="14" width="16" height="5" rx="1.3"/>':'<rect x="4" y="4" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1"/>';
}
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
document.getElementById("clearFavs").onclick=()=>{if(!favorites.size)return;if(confirm("Clear all favorites?")){favorites.clear();writePreference("ct:favorites","[]");renderAll();document.getElementById("settingsClose").focus()}};
function renderSettingsStats(){
 document.getElementById("favoriteTotal").textContent=`${favorites.size} saved`;
 document.getElementById("clearFavs").disabled=!favorites.size;
 els.favStats.innerHTML=catOrder.map(k=>`<span>${CFG[k].name}</span><strong>${[...favorites].filter(id=>id.startsWith(k+"-")).length}</strong>`).join("")+`<span>Total</span><strong>${favorites.size}</strong>`;
 els.aboutCounts.textContent=`${CARDS.length} cards total: ${fixedCounts.ritual} Ritual, ${fixedCounts.leadership} Leadership, ${fixedCounts.safeguard} Safeguard, ${fixedCounts.movement} Movement, and ${fixedCounts.social} Social.`;
}
function applyTheme(mode){
 if(!["light","dark","system"].includes(mode))mode="system";
 writePreference("ct:theme",mode);document.querySelectorAll('input[name="theme"]').forEach(r=>r.checked=r.value===mode);
 const light=mode==="light"||(mode==="system"&&matchMedia("(prefers-color-scheme: light)").matches);document.body.classList.toggle("light",light);document.documentElement.style.colorScheme=light?"light":"dark";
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
 if(e.shiftKey&&(document.activeElement===first||document.activeElement.id==="detailTitle"||!dialog.contains(document.activeElement))){e.preventDefault();last.focus();}
 else if(!e.shiftKey&&(document.activeElement===last||!dialog.contains(document.activeElement))){e.preventDefault();first.focus();}
});
if(document.documentElement.dataset.offline==="true"&&"serviceWorker" in navigator&&isSecureContext){
 const status=document.getElementById("offlineStatus");
 const ready=()=>{if(status)status.textContent=navigator.serviceWorker.controller?"Available offline on this browser.":"Preparing offline copy…";};
 navigator.serviceWorker.addEventListener("controllerchange",ready);
 navigator.serviceWorker.register("sw.js",{updateViaCache:"none"}).then(ready).catch(()=>{if(status)status.textContent="Offline cache unavailable. Download the offline file instead.";});
 ready();
}
