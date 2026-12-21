# builds the installable phone app in app/ from versus.html: python build-app.py
# app/ is a static site: host it anywhere over https, open it on a phone, "Add to Home Screen"
import json, hashlib, pathlib
root = pathlib.Path(__file__).parent
app = root / "app"
src = (root / "versus.html").read_text(encoding="utf-8")
head = ('<!doctype html><html class="app" lang="en">\n'  # .app hides online play, which only works on claude.ai
        '<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-180.png">\n'
        '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n')
# a new build shows an "Update ready" button on the menu; it never reloads by itself
tail = '''
<script>if("serviceWorker"in navigator){const had=!!navigator.serviceWorker.controller;let reg;navigator.serviceWorker.register("sw.js").then(r=>{reg=r;}).catch(()=>{});
navigator.serviceWorker.addEventListener("controllerchange",()=>{if(!had||$("updBtn"))return;const b=document.createElement("button");b.id="updBtn";b.textContent="Update ready";b.onclick=()=>location.reload();document.querySelector("#menu .mhb").prepend(b);});
document.addEventListener("visibilitychange",()=>{if(!document.hidden&&state==="menu"&&reg)reg.update().catch(()=>{});});}</script>
'''
(app / "index.html").write_text(head + src + tail, encoding="utf-8")
(app / "manifest.webmanifest").write_text(json.dumps({
    "id": "./", "lang": "en", "categories": ["games"], "description": "Send insect knights down one lane and break the enemy nest.",
    "name": "ANTHOLD Versus", "short_name": "Anthold", "start_url": "./", "scope": "./",
    "display": "fullscreen", "orientation":"landscape",
    "background_color": "#ebe2c0", "theme_color": "#ebe2c0",
    "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
              {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, indent=1))
# offline: keep a copy of every file the game loads (fonts included); a new build changes the cache name so phones update
ver = hashlib.sha1(b"".join(p.read_bytes() for p in sorted(app.iterdir()) if p.name != "sw.js")).hexdigest()[:10]  # the same build keeps the same name, so phones download only real changes
(app / "sw.js").write_text(f'''const C="anthold-{ver}";
self.oninstall=e=>{{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(["index.html","manifest.webmanifest","icon-192.png","icon-512.png","icon-maskable-512.png"].map(u=>new Request(u,{{cache:"no-cache"}})))));}};
self.onactivate=e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith("anthold-")&&k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));
self.onfetch=e=>{{if(e.request.method!=="GET")return;
  const q=e.request.mode==="navigate"?"index.html":e.request; // the page is stored once, as index.html, not again under ./
  e.respondWith(caches.match(q,{{ignoreSearch:true}}).then(r=>r||fetch(e.request).then(res=>{{if(res.ok||res.type==="opaque"){{const cp=res.clone();caches.open(C).then(c=>c.put(e.request,cp));}}return res;}})));}};
''', encoding="utf-8")
print("built app/ :", ", ".join(sorted(p.name for p in app.iterdir())))
