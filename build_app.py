#!/usr/bin/env python3
"""Crea docs/ (versione installabile e offline) a partire da gioco.html.
I caratteri e le icone in docs/ restano quelli già presenti."""
import hashlib, json, pathlib
R = pathlib.Path(__file__).parent; A = R / 'docs'
s = (R / 'gioco.html').read_text()

def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)

r('user-scalable=no">', '''user-scalable=no,viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Volpe Ronin"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="theme-color" content="#5f1522">
<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="apple-touch-icon.png"><link rel="icon" type="image/png" href="icon-192.png">''')
i = s.index('<link rel="stylesheet" href="https://fonts.googleapis.com'); j = s.index('>', i) + 1
s = s[:i] + s[j:]
faces = ''.join(f'@font-face{{font-family:"{n}";font-weight:{w};font-display:swap;src:url(fonts/{f}.woff2) format("woff2")}}\n'
    for n, w, f in [('Potta One', 400, 'potta-one'), ('Zen Maru Gothic', 500, 'zen-500'), ('Zen Maru Gothic', 700, 'zen-700'), ('Zen Maru Gothic', 900, 'zen-900')])
r('<style>\n', '<style>\n' + faces)
# margini per isola, tacca e barra Home
r('</style>', ''':root{--t:env(safe-area-inset-top,0px);--b:env(safe-area-inset-bottom,0px)}
#hud{padding-top:calc(12px + var(--t))}#dash,#hud.big #dash{bottom:calc(26px + var(--b))}#sk{bottom:calc(136px + var(--b))}#hud.big #sk{bottom:calc(158px + var(--b))}#skip{bottom:calc(30px + var(--b))}
.scr{padding-top:calc(24px + var(--t));padding-bottom:calc(24px + var(--b))}#pg header{padding-top:calc(10px + var(--t))}#pgo{padding-bottom:calc(14px + var(--b))}#pb2{padding-bottom:calc(40px + var(--b))}#toast{top:calc(8px + var(--t))}
#tip{font-size:14px;color:#ffe6c4}
</style>''')
r("g.strokeText(s,16,128);g.fillStyle='#ffd23f';g.fillText(s,16,128)", "g.strokeText(s,16,128+sat);g.fillStyle='#ffd23f';g.fillText(s,16,128+sat)")
r("function size(){", "let sat=0;function size(){sat=(parseFloat(getComputedStyle($('hud')).paddingTop)||12)-12;")
r('<span id="best"></span></p>', '<span id="best"></span></p><p id="tip" hidden></p>')
r('</body></html>', '''<script>
{
  const tip=document.getElementById('tip'),app=navigator.standalone||matchMedia('(display-mode:standalone)').matches;
  const show=t=>{if(!app){tip.textContent=t;tip.hidden=false}};
  if('serviceWorker'in navigator&&location.protocol!=='file:')navigator.serviceWorker.register('sw.js').then(()=>navigator.serviceWorker.ready).then(()=>show('Pronto anche senza internet. Per installarlo: Condividi, poi Aggiungi alla schermata Home.')).catch(()=>{});
  if(app&&navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{});
}
</script></body></html>''')
(A / 'index.html').write_text(s)
(A / 'manifest.webmanifest').write_text(json.dumps({
    'id': './', 'name': 'Volpe Ronin', 'short_name': 'Volpe Ronin', 'lang': 'it', 'description': "Gioco d'azione: una volpe samurai contro ondate di demoni.",
    'start_url': './', 'scope': './', 'display': 'standalone', 'orientation': 'portrait', 'background_color': '#5f1522', 'theme_color': '#5f1522', 'categories': ['games'],
    'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'}, {'src': 'icon-maskable.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}, ensure_ascii=False, indent=1))
files = ['index.html', 'manifest.webmanifest', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png', 'icon-maskable.png'] + [f'fonts/{f}.woff2' for f in ('potta-one', 'zen-500', 'zen-700', 'zen-900')]
v = hashlib.sha256(b''.join((A / f).read_bytes() for f in files)).hexdigest()[:10]
(A / 'sw.js').write_text("""// Salva il gioco sul dispositivo. Una nuova versione si attiva alla riapertura.
const V='volpe-ronin-%s',F=%s;
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F.map(u=>new Request(u,{cache:'reload'}))))));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('volpe-ronin-')&&n!==V).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
  e.respondWith(caches.open(V).then(c=>c.match(e.request.mode==='navigate'?'./':e.request,{ignoreSearch:true})).then(r=>r||fetch(e.request)))});
""" % (v, json.dumps(['./'] + files[1:])))
print('versione', v)
