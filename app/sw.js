const C="anthold-c39cebcb8d";
self.oninstall=e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(["index.html","manifest.webmanifest","icon-192.png","icon-512.png","icon-maskable-512.png"].map(u=>new Request(u,{cache:"no-cache"})))));};
self.onactivate=e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith("anthold-")&&k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));
self.onfetch=e=>{if(e.request.method!=="GET")return;
  const q=e.request.mode==="navigate"?"index.html":e.request; // the page is stored once, as index.html, not again under ./
  e.respondWith(caches.match(q,{ignoreSearch:true}).then(r=>r||fetch(e.request).then(res=>{if(res.ok||res.type==="opaque"){const cp=res.clone();caches.open(C).then(c=>c.put(e.request,cp));}return res;})));};
