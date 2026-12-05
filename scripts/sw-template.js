/* Generated into dist/sw.js; the manifest binds installation to exact bytes. */
const manifest=__MANIFEST__;
const scope=new URL(self.registration.scope);
const prefix="crewtactics:"+scope.pathname+":";
const generation=prefix+__VERSION__;
const urlFor=path=>new URL(path,scope).href;
const bytesToHex=bytes=>Array.from(new Uint8Array(bytes),b=>b.toString(16).padStart(2,"0")).join("");
self.addEventListener("install",event=>{
 event.waitUntil((async()=>{
  const cache=await caches.open(generation);
  try{
   const entries=Object.entries(manifest);
   for(let i=0;i<entries.length;i+=5){
    const results=await Promise.allSettled(entries.slice(i,i+5).map(async([path,expected])=>{
     const url=urlFor(path),response=await fetch(url,{cache:"reload",credentials:"same-origin"});
     if(!response.ok||response.redirected)throw Error("Could not cache "+path);
     const actual=bytesToHex(await crypto.subtle.digest("SHA-256",await response.clone().arrayBuffer()));
     if(actual!==expected)throw Error("Mismatched offline asset "+path);
     await cache.put(url,response);
    }));
    if(results.some(r=>r.status==="rejected"))throw Error("Offline generation incomplete");
   }
  }catch(error){await caches.delete(generation);throw error;}
 })());
});
self.addEventListener("activate",event=>{
 event.waitUntil((async()=>{
  for(const key of await caches.keys())if(key.startsWith(prefix)&&key!==generation)await caches.delete(key);
  await self.clients.claim();
 })());
});
self.addEventListener("fetch",event=>{
 if(event.request.method!=="GET")return;
 const url=new URL(event.request.url);
 if(url.origin!==scope.origin||!url.pathname.startsWith(scope.pathname))return;
 const relative=url.pathname.slice(scope.pathname.length)||"index.html";
 if(url.search||!Object.hasOwn(manifest,relative))return;
 event.respondWith((async()=>{
  const cache=await caches.open(generation);
  const saved=await cache.match(urlFor(relative));
  if(saved)return saved;
  // Never mix missing files from an unverified newer generation.
  return new Response("Offline file unavailable. Reopen the app online.",{status:503,headers:{"Content-Type":"text/plain"}});
 })());
});
