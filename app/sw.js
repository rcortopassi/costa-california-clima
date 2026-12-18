/* Honeymoon: guarda a ultima versao do roteiro para abrir sem internet. */
const CACHE = "honeymoon-v1";
const PAGINA = "./";

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll([PAGINA, "manifest.json", "icon-192.png"]))
    .then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

function comPrazo(req, ms) {
  return new Promise((ok, erro) => {
    const t = setTimeout(() => erro(new Error("prazo")), ms);
    /* no-cache: sempre confere com o servidor. Sem isso o navegador reaproveitava a pagina
       por ate 1h30 (o servidor nao manda Cache-Control) e as mudancas demoravam a chegar. */
    fetch(req.url, { cache: "no-cache", credentials: "same-origin" })
      .then(r => { clearTimeout(t); ok(r); }, x => { clearTimeout(t); erro(x); });
  });
}

async function guarda(chave, resp) {
  if (resp && (resp.ok || resp.type === "opaque")) {
    const c = await caches.open(CACHE);
    await c.put(chave, resp.clone());
  }
  return resp;
}

/* Rede primeiro; sem rede (ou rede lenta), a copia guardada. */
async function redePrimeiro(req, chave, ms) {
  try {
    return await guarda(chave, await comPrazo(req, ms));
  } catch (x) {
    const c = await caches.match(chave);
    if (c) return c;
    throw x;
  }
}

/* Copia guardada primeiro (arquivos com versao no nome nao mudam). */
async function cachePrimeiro(req, chave) {
  const c = await caches.match(chave);
  if (c) return c;
  return guarda(chave, await fetch(req));
}

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const u = new URL(req.url);
  const meu = u.origin === self.location.origin && u.pathname.startsWith(new URL("./", self.location).pathname);
  if (req.mode === "navigate" && meu) {
    e.respondWith(redePrimeiro(req, PAGINA, 6000));
    return;
  }
  if (meu && u.pathname.endsWith(".json") && !u.pathname.endsWith("manifest.json")) {
    e.respondWith(redePrimeiro(req, u.pathname, 5000));   // sem o ?t= do relogio
    return;
  }
  if (meu) {
    e.respondWith(cachePrimeiro(req, u.pathname + u.search));
    return;
  }
  if (/wikipedia\.org$|wikimedia\.org$/.test(u.hostname)) {
    e.respondWith(redePrimeiro(req, req.url, 5000));
  }
});

/* A pagina manda a lista dos mapas do roteiro para guardar de uma vez. */
self.addEventListener("message", e => {
  const d = e.data || {};
  if (d.tipo !== "guardar" || !Array.isArray(d.urls)) return;
  e.waitUntil((async () => {
    const c = await caches.open(CACHE);
    const tem = new Set((await c.keys()).map(r => { const u = new URL(r.url); return u.pathname + u.search; }));
    const atuais = new Set();
    let novos = 0;
    for (const rel of d.urls) {
      const u = new URL(rel, self.registration.scope);
      const k = u.pathname + u.search;
      atuais.add(k);
      if (tem.has(k)) continue;
      try { const r = await fetch(u.href); if (r.ok) { await c.put(k, r); novos++; } } catch (x) { /* fica para a proxima */ }
    }
    for (const k of tem) {            // mapas de avisos que ja acabaram
      if (/\/(mapas|comp)\//.test(k) && !atuais.has(k)) await c.delete(k);
    }
    const cs = await self.clients.matchAll();
    cs.forEach(x => x.postMessage({tipo: "guardado", total: atuais.size, novos}));
  })());
});
