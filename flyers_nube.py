import json, re, socket, ipaddress, threading, webbrowser, urllib.parse, urllib.request
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

HTML = '<!DOCTYPE html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<title>Editor de flyers P7</title>\n<style>\n:root{--bg:#f6f6f4;--fg:#1a1a1a;--card:#fff;--line:#d4d4ce;--mut:#666;--btn:#c8102e;--btnfg:#fff;\nbox-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}\n@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#141414;--fg:#f0f0ee;--card:#1f1f1f;--line:#3a3a3a;--mut:#aaa;--btn:#e23a52}}\n:root[data-theme="dark"]{--bg:#141414;--fg:#f0f0ee;--card:#1f1f1f;--line:#3a3a3a;--mut:#aaa;--btn:#e23a52}\nhtml{scroll-padding-top:env(safe-area-inset-top,0px)}\n[hidden]{display:none!important}\nbody{margin:0;background:var(--bg);color:var(--fg);font:16px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}\n.wrap{max-width:760px;margin:0 auto;padding:16px}\nh1{font-size:20px;margin:0 0 4px}\np.sub{margin:0 0 14px;color:var(--mut);font-size:14px}\ncanvas{width:100%;height:auto;display:block;border-radius:6px;background:#000;border:1px solid var(--line)}\n.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin-top:14px}\n.grid{display:grid;gap:12px;grid-template-columns:1fr}\n@media(min-width:620px){.grid{grid-template-columns:1fr 1fr}}\nlabel{display:block;font-size:13px;color:var(--mut);margin-bottom:4px}\ninput[type=text]{width:100%;font-size:16px;padding:10px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg)}\ninput[type=color]{width:100%;height:42px;border:1px solid var(--line);border-radius:8px;background:var(--bg);padding:2px}\ninput[type=file]{font-size:14px;max-width:100%}\n.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}\nbutton{font-size:16px;font-weight:600;border:0;border-radius:10px;padding:12px 18px;cursor:pointer}\n#go{background:var(--btn);color:var(--btnfg);width:100%;margin-top:14px;padding:14px}\n#clr{background:var(--line);color:var(--fg);font-size:13px;padding:6px 10px;font-weight:500}\n#warn{margin-top:10px;font-size:14px;color:#b45309;background:rgba(245,158,11,.15);border-radius:8px;padding:8px 10px}\n#out{max-width:100%;border-radius:6px;border:1px solid var(--line)}\n#c{touch-action:none}\n#cat,#res{display:grid;grid-template-columns:repeat(auto-fill,minmax(84px,1fr));gap:8px;margin-top:8px}\n.it{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:6px;text-align:center;font-size:11px;line-height:1.2;cursor:grab;user-select:none;-webkit-user-select:none}\n.it canvas{width:auto;height:64px;border:0;background:none;display:block;margin:0 auto 4px;border-radius:0}\n.it{position:relative}\n.it img{width:100%;height:64px;object-fit:contain;display:block;margin-bottom:4px}\n.it b{position:absolute;top:2px;right:6px;font-size:16px;color:var(--mut);cursor:pointer}\n.sm{background:var(--line);color:var(--fg);font-size:14px;padding:8px 12px;font-weight:500}\n\n#pp{display:grid;gap:10px;grid-template-columns:1fr 1fr}\n#pp input[type=range],#pp select{width:100%}\n#pp>div:first-child:has(input[type=text]){grid-column:1/-1}\nselect{font-size:16px;padding:8px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg)}\n.bar{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-top:10px}\n</style>\n</head>\n<body>\n<div class="wrap">\n  <h1>Editor de flyers P7</h1>\n  <p class="sub">768×128 px. Toca un elemento para moverlo o editarlo.</p>\n  <canvas id="c" width="768" height="128"></canvas>\n  <div id="warn" hidden>Algún texto mide menos de 16 px y en un panel P7 se va a ver borroso. Hazlo más grande.</div>\n  <div class="bar"><button class="sm" id="aT" type="button">+ Texto</button><button class="sm" id="aR" type="button">▭ Rectángulo</button><button class="sm" id="aE" type="button">◯ Elipse</button><select id="tp" aria-label="Plantillas"></select><label style="margin:0;display:flex;align-items:center;gap:6px">Fondo <input type="color" id="bgc" style="width:46px;height:36px"></label></div>\n  <div class="card"><div id="pp"></div>\n    <div class="bar"><button class="sm" id="fw" type="button">Adelante</button><button class="sm" id="bk" type="button">Atrás</button><button class="sm" id="dp" type="button">Duplicar</button><button class="sm" id="rm" type="button">Borrar</button></div></div>\n  <div class="card">\n    <label for="gq">Buscar productos en internet</label>\n    <div class="row"><input type="text" id="gq" placeholder="Ej: coca cola 2,5 retornable" style="flex:1;min-width:180px"><button class="sm" id="gb" type="button">Buscar</button></div>\n    <label style="margin-top:8px"><input type="checkbox" id="cut" checked> Quitar el fondo blanco al agregar</label>\n    <div id="res"></div>\n  </div>\n  <div class="card">\n    <label for="q">Buscador de productos (tu biblioteca)</label>\n    <input type="text" id="q" placeholder="Ej: coca cola, natura, yerba…">\n    <div class="row" style="margin-top:10px"><input type="text" id="tag" placeholder="Etiqueta para las fotos nuevas (ej: natura)" style="flex:1;min-width:180px"><input type="file" id="lib" accept="image/*" multiple></div>\n    <p class="sub" style="margin:8px 0 0">Sube las fotos de tus productos una sola vez: quedan guardadas en este navegador y las encuentras escribiendo arriba. Toca una para agregarla al flyer o arrástrala a la imagen.</p>\n    <div id="cat"></div>\n  </div>\n  <button id="go" type="button">Descargar PNG 768×128</button>\n  <div id="fb" class="card" hidden><p style="margin-top:0">Si no se descargó solo, mantén presionada la imagen para guardarla.</p><img id="out" alt="Flyer terminado"></div>\n</div>\n<script>\n\nconst $=id=>document.getElementById(id),c=$(\'c\'),x=c.getContext(\'2d\'),W=768,H=128;\nlet L=[],sel=-1,bg=\'#d4121f\',di=0,drag=null;\nconst FONTS=[\'Arial Black\',\'Impact\',\'Arial\',\'Georgia\',\'Verdana\',\'Courier New\'];\nconst TX=(text,xx,yy,size,color,o)=>Object.assign({t:\'text\',text,x:xx,y:yy,size,color,font:\'Arial Black\',b:true},o);\nconst RC=(xx,yy,w,h,fill,r=0)=>({t:\'rect\',x:xx,y:yy,w,h,fill,r});\nconst EL=(xx,yy,w,h,fill)=>({t:\'ell\',x:xx,y:yy,w,h,fill});\nconst T={\n \'Plantilla: Promo\':()=>{bg=\'#d4121f\';return[EL(735,64,200,190,\'#fff\'),TX(\'PROMO\',215,36,38,\'#fff\'),TX(\'PRODUCTO\',215,84,34,\'#fff\'),TX(\'RETORNABLE\',400,50,20,\'#fff\'),TX(\'1,25 L\',400,78,24,\'#fff\'),RC(548,64,140,64,\'#fff\',14),TX(\'$3.300\',548,64,40,\'#d4121f\'),TX(\'Tu local\',712,64,20,\'#1b3f8f\')]},\n \'Plantilla: Oferta\':()=>{bg=\'#ffd400\';return[TX(\'OFERTA\',190,64,64,\'#111\'),TX(\'$1.999\',520,64,76,\'#c8102e\'),TX(\'Tu local\',700,100,18,\'#111\')]},\n \'Plantilla: En blanco\':()=>{bg=\'#1b3f8f\';return[]}};\nfunction rr(a,b,w,h,r){x.beginPath();x.moveTo(a+r,b);x.arcTo(a+w,b,a+w,b+h,r);x.arcTo(a+w,b+h,a,b+h,r);x.arcTo(a,b+h,a,b,r);x.arcTo(a,b,a+w,b,r);x.closePath()}\nfunction sf(p){x.font=(p.b?\'900 \':\'400 \')+p.size+\'px "\'+p.font+\'",Arial,sans-serif\'}\nfunction bb(p){if(p.t===\'text\'){sf(p);p.w=x.measureText(p.text).width;p.h=p.size*1.2}else if(p.t===\'img\')p.w=p.h*p.a}\nfunction draw(ui=true){\n  x.fillStyle=bg;x.fillRect(0,0,W,H);\n  L.forEach((p,i)=>{bb(p);\n    if(p.t===\'text\'){sf(p);x.fillStyle=p.color;x.textAlign=\'center\';x.textBaseline=\'middle\';x.fillText(p.text,p.x,p.y)}\n    else if(p.t===\'rect\'){rr(p.x-p.w/2,p.y-p.h/2,p.w,p.h,Math.min(p.r,p.w/2,p.h/2));x.fillStyle=p.fill;x.fill()}\n    else if(p.t===\'ell\'){x.fillStyle=p.fill;x.beginPath();x.ellipse(p.x,p.y,p.w/2,p.h/2,0,0,7);x.fill()}\n    else x.drawImage(p.im,p.x-p.w/2,p.y-p.h/2,p.w,p.h);\n    if(ui&&i===sel){x.save();x.setLineDash([4,3]);x.strokeStyle=\'#0af\';x.lineWidth=2;x.strokeRect(p.x-p.w/2,p.y-p.h/2,p.w,p.h);x.restore()}});\n  $(\'warn\').hidden=!L.some(p=>p.t===\'text\'&&p.text&&p.size<16);\n}\nfunction F(box,lbl,type,get,set,at){\n  const d=document.createElement(\'div\'),l=document.createElement(\'label\');l.textContent=lbl;let i;\n  if(type===\'select\'){i=document.createElement(\'select\');at.opts.forEach(o=>{const e=document.createElement(\'option\');e.value=e.textContent=o;i.appendChild(e)})}\n  else{i=document.createElement(\'input\');i.type=type;if(at)Object.assign(i,at)}\n  if(type===\'checkbox\')i.checked=get();else i.value=get();\n  i.oninput=()=>{set(type===\'checkbox\'?i.checked:type===\'range\'?+i.value:i.value);draw()};\n  d.append(l,i);box.appendChild(d)}\nfunction panel(){\n  const b=$(\'pp\');b.textContent=\'\';const p=L[sel];\n  if(!p){b.textContent=\'Toca un elemento de la imagen para editarlo, o agrega uno con los botones de arriba.\';return}\n  if(p.t===\'text\'){F(b,\'Texto\',\'text\',()=>p.text,v=>p.text=v);F(b,\'Tamaño\',\'range\',()=>p.size,v=>p.size=v,{min:8,max:100});F(b,\'Color\',\'color\',()=>p.color,v=>p.color=v);F(b,\'Fuente\',\'select\',()=>p.font,v=>p.font=v,{opts:FONTS});F(b,\'Negrita\',\'checkbox\',()=>p.b,v=>p.b=v)}\n  else if(p.t===\'img\')F(b,\'Tamaño\',\'range\',()=>p.h,v=>p.h=v,{min:10,max:300});\n  else{F(b,\'Color\',\'color\',()=>p.fill,v=>p.fill=v);F(b,\'Ancho\',\'range\',()=>p.w,v=>p.w=v,{min:10,max:800});F(b,\'Alto\',\'range\',()=>p.h,v=>p.h=v,{min:4,max:200});if(p.t===\'rect\')F(b,\'Bordes redondeados\',\'range\',()=>p.r,v=>p.r=v,{min:0,max:60})}}\nfunction pick(i){sel=i;panel();draw()}\nfunction add(im,x0,y0){const a=im.width/im.height,h=Math.min(116,im.height);L.push({t:\'img\',im,a,h,w:h*a,x:x0??64,y:y0??64});pick(L.length-1)}\nfunction pos(e){const r=c.getBoundingClientRect();return{x:(e.clientX-r.left)*W/r.width,y:(e.clientY-r.top)*H/r.height}}\nc.onpointerdown=e=>{const q=pos(e);let s=-1;for(let i=L.length-1;i>=0;i--){const p=L[i];if(Math.abs(q.x-p.x)<=p.w/2+3&&Math.abs(q.y-p.y)<=p.h/2+3){s=i;drag={dx:p.x-q.x,dy:p.y-q.y};c.setPointerCapture(e.pointerId);break}}if(s!==sel)pick(s);else draw()};\nc.onpointermove=e=>{if(!drag||sel<0)return;const q=pos(e);L[sel].x=q.x+drag.dx;L[sel].y=q.y+drag.dy;draw()};\nc.onpointerup=c.onpointercancel=()=>{drag=null};\nc.ondragover=e=>e.preventDefault();\nc.ondrop=e=>{e.preventDefault();const q=pos(e),r=LIB.find(z=>z.id===di);if(r)addId(r,q.x,q.y)};\n$(\'aT\').onclick=()=>{L.push(TX(\'Texto\',384,64,36,\'#ffffff\'));pick(L.length-1)};\n$(\'aR\').onclick=()=>{L.push(RC(384,64,160,60,\'#ffffff\',10));pick(L.length-1)};\n$(\'aE\').onclick=()=>{L.push(EL(384,64,100,80,\'#ffffff\'));pick(L.length-1)};\n$(\'fw\').onclick=()=>{if(sel>=0&&sel<L.length-1){[L[sel],L[sel+1]]=[L[sel+1],L[sel]];pick(sel+1)}};\n$(\'bk\').onclick=()=>{if(sel>0){[L[sel],L[sel-1]]=[L[sel-1],L[sel]];pick(sel-1)}};\n$(\'dp\').onclick=()=>{if(sel>=0){const p=Object.assign({},L[sel]);p.x+=14;p.y+=10;L.push(p);pick(L.length-1)}};\n$(\'rm\').onclick=()=>{if(sel>=0){L.splice(sel,1);pick(-1)}};\n$(\'bgc\').oninput=()=>{bg=$(\'bgc\').value;draw()};\nObject.keys(T).forEach(k=>{const o=document.createElement(\'option\');o.value=o.textContent=k;$(\'tp\').appendChild(o)});\nfunction tpl(){L=T[$(\'tp\').value]();$(\'bgc\').value=bg;pick(-1)}\n$(\'tp\').onchange=tpl;\n$(\'go\').onclick=()=>{draw(false);const u=c.toDataURL(\'image/png\');draw();const a=document.createElement(\'a\');a.href=u;a.download=\'flyer-768x128.png\';a.click();$(\'out\').src=u;$(\'fb\').hidden=false};\n\nfunction qb(im){\n  const w=im.naturalWidth,h=im.naturalHeight,s=Math.min(1,400/Math.max(w,h)),A=Math.round(w*s),B=Math.round(h*s);\n  const v=document.createElement(\'canvas\');v.width=A;v.height=B;const k=v.getContext(\'2d\');k.drawImage(im,0,0,A,B);\n  const d=k.getImageData(0,0,A,B),a=d.data,seen=new Uint8Array(A*B),st=[];\n  const wh=i=>a[i*4]>232&&a[i*4+1]>232&&a[i*4+2]>232;\n  const push=i=>{if(!seen[i]&&wh(i)){seen[i]=1;st.push(i)}};\n  for(let x=0;x<A;x++){push(x);push((B-1)*A+x)}for(let y=0;y<B;y++){push(y*A);push(y*A+A-1)}\n  while(st.length){const i=st.pop(),x=i%A,y=(i/A)|0;a[i*4+3]=0;if(x>0)push(i-1);if(x<A-1)push(i+1);if(y>0)push(i-A);if(y<B-1)push(i+A)}\n  k.putImageData(d,0,0);\n  let x0=A,y0=B,x1=-1,y1=-1;for(let i=0;i<A*B;i++)if(a[i*4+3]){const x=i%A,y=(i/A)|0;if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}\n  if(x1<x0)return v;\n  const o=document.createElement(\'canvas\');o.width=x1-x0+1;o.height=y1-y0+1;o.getContext(\'2d\').drawImage(v,-x0,-y0);return o}\nasync function gs(){\n  const q=$(\'gq\').value.trim(),box=$(\'res\');if(!q)return;box.textContent=\'Buscando…\';\n  try{\n    const j=await (await fetch(\'/api/search?q=\'+encodeURIComponent(q))).json();box.textContent=\'\';\n    if(j.error){box.textContent=j.error;return}\n    if(!j.length){box.textContent=\'Sin resultados.\';return}\n    j.forEach(o=>{const d=document.createElement(\'div\');d.className=\'it\';\n      const im=document.createElement(\'img\');im.referrerPolicy=\'no-referrer\';im.src=o.t;im.alt=o.n;d.appendChild(im);\n      d.appendChild(document.createTextNode((o.n||\'\').slice(0,40)));\n      d.onclick=()=>{d.style.opacity=.5;const m=new Image();m.onload=()=>{d.style.opacity=1;add($(\'cut\').checked?qb(m):m)};m.onerror=()=>{d.style.opacity=.25};m.src=\'/api/img?u=\'+encodeURIComponent(o.i)};\n      box.appendChild(d)})\n  }catch(e){box.textContent=\'No se pudo buscar. Revisa tu conexión a internet.\'}}\n$(\'gb\').onclick=gs;$(\'gq\').onkeydown=e=>{if(e.key===\'Enter\')gs()};\nlet LIB=[],db=null,mem=0;\nconst norm=t=>t.toLowerCase().normalize(\'NFD\').replace(/[\\u0300-\\u036f]/g,\'\');\nfunction idb(){return new Promise(res=>{try{const r=indexedDB.open(\'p7lib\',1);r.onupgradeneeded=()=>r.result.createObjectStore(\'i\',{keyPath:\'id\',autoIncrement:true});r.onsuccess=()=>res(r.result);r.onerror=()=>res(null)}catch(e){res(null)}})}\nfunction all(){return new Promise(res=>{if(!db)return res([]);try{const q=db.transaction(\'i\').objectStore(\'i\').getAll();q.onsuccess=()=>res(q.result);q.onerror=()=>res([])}catch(e){res([])}})}\nfunction put(rec){return new Promise(res=>{const f=()=>{rec.id=--mem;res(rec)};if(!db)return f();try{const q=db.transaction(\'i\',\'readwrite\').objectStore(\'i\').add(rec);q.onsuccess=()=>{rec.id=q.result;res(rec)};q.onerror=f}catch(e){f()}})}\nfunction del(id){try{if(db)db.transaction(\'i\',\'readwrite\').objectStore(\'i\').delete(id)}catch(e){}}\nfunction addId(r,x0,y0){const im=new Image();im.onload=()=>add(im,x0,y0);im.src=r.url}\nfunction show(){\n  const q=norm($(\'q\').value).split(/\\s+/).filter(Boolean),box=$(\'cat\');box.textContent=\'\';\n  const L=LIB.filter(r=>q.every(w=>norm(r.name).includes(w)));\n  if(!L.length){const p=document.createElement(\'p\');p.className=\'sub\';p.textContent=LIB.length?\'Sin resultados.\':\'Todavía no subiste productos.\';box.appendChild(p);return}\n  L.forEach(r=>{const d=document.createElement(\'div\');d.className=\'it\';d.draggable=true;\n    const im=document.createElement(\'img\');im.src=r.url;im.alt=r.name;d.appendChild(im);d.appendChild(document.createTextNode(r.name));\n    const b=document.createElement(\'b\');b.textContent=\'×\';b.title=\'Borrar\';b.onclick=e=>{e.stopPropagation();del(r.id);LIB=LIB.filter(z=>z!==r);show()};d.appendChild(b);\n    d.onclick=()=>addId(r);d.ondragstart=e=>{di=r.id;e.dataTransfer.setData(\'text/plain\',\'\'+r.id)};box.appendChild(d)})}\n$(\'q\').oninput=show;\n$(\'lib\').onchange=async e=>{const t=$(\'tag\').value.trim();for(const f of e.target.files){const nm=(t+\' \'+f.name.replace(/\\.[^.]+$/,\'\').replace(/[-_]+/g,\' \')).trim();const r=await put({name:nm,blob:f});r.url=URL.createObjectURL(f);LIB.push(r)}e.target.value=\'\';show()};\nidb().then(async d=>{db=d;LIB=(await all()).map(r=>(r.url=URL.createObjectURL(r.blob),r));show()});\ntpl();\n</script>\n</body>\n</html>\n'
PORT = 8765


UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}


def ddg_images(q):
    from concurrent.futures import ThreadPoolExecutor

def buscar_tienda(args):
    dom, q = args
    u = 'https://' + dom + '/api/catalog_system/pub/products/search?' + urllib.parse.urlencode({'ft': q, '_from': 0, '_to': 14})
    try:
        raw = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'}), timeout=6).read()
    except urllib.error.HTTPError as e:
        if e.code == 206:
            raw = e.read()
        else:
            return []
    except Exception:
        return []
    try:
        res = []
        for pr in json.loads(raw.decode('utf-8', 'ignore')):
            for it in pr.get('items', [])[:1]:
                if it.get('images'):
                    im = it['images'][0]['imageUrl']
                    res.append({'t': im, 'i': im, 'n': pr.get('productName', q)})
        return res
    except Exception:
        return []

def ddg_images(q):
    tiendas = ['https://vea.com.ar', 'https://jumbo.com.ar', 'https://disco.com.ar', 'https://masonline.com.ar']
    out, seen = [], set()
    with ThreadPoolExecutor(max_workers=4) as ex:
        for lista in ex.map(buscar_tienda, [(d, q) for d in tiendas]):
            for item in lista:
                clave = item['n'].lower().strip()
                if clave not in seen:
                    seen.add(clave)
                    out.append(item)
    return out[:40]

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path == '/':
            return self.send(200, HTML.encode('utf-8'), 'text/html; charset=utf-8')
        if u.path == '/api/search':
            return self.search(q.get('q', [''])[0])
        if u.path == '/api/img':
            return self.img(q.get('u', [''])[0])
        self.send(404, b'', 'text/plain')

    def search(self, text):
        out = None
        try:
            from ddgs import DDGS
            r = DDGS().images(text, max_results=30)
            out = [{'t': x.get('thumbnail') or x.get('image'), 'i': x.get('image'), 'n': x.get('title', '')}
                   for x in r if x.get('image')]
        except Exception:
            pass
        if not out:
            try:
                out = ddg_images(text)
            except Exception as e:
                out = {'error': 'La busqueda fallo (%s). Proba de nuevo en un rato.' % type(e).__name__}
        self.send(200, json.dumps(out).encode('utf-8'), 'application/json')

    def img(self, url):
        try:
            p = urllib.parse.urlparse(url)
            if p.scheme not in ('http', 'https') or not p.hostname:
                raise ValueError
            ip = ipaddress.ip_address(socket.gethostbyname(p.hostname))
            if ip.is_private or ip.is_loopback or ip.is_link_local:
                raise ValueError
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=15) as r:
                ct = r.headers.get('Content-Type', '')
                if not ct.startswith('image/'):
                    raise ValueError
                data = r.read(10000001)
            if len(data) > 10000000:
                raise ValueError
            self.send(200, data, ct)
        except Exception:
            self.send(502, b'', 'text/plain')


