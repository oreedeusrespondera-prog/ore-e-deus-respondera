const $ = (id) => document.getElementById(id);
const esc = (s) => String(s || "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
let TOKEN = "";

async function api(path, options) {
  const r = await fetch(path, options);
  const d = await r.json();
  if (!r.ok) throw new Error(d.erro || "Erro");
  return d;
}
function show(id) {
  ["inicio","confirmacao","meus"].forEach(v => $(v).classList.toggle("hidden", v !== id));
  window.scrollTo({top:0, behavior:"smooth"});
}

$("form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const erro = $("erro"); erro.classList.add("hidden");
  const f = new FormData(e.target);
  try {
    const d = await api("/api/pedido", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({
      nome:f.get("nome"), email:f.get("email"), whatsapp:f.get("whatsapp"), texto:f.get("texto"), consent:f.get("consent")==="on"
    })});
    TOKEN = d.token;
    $("meu-link").href = "/?token=" + encodeURIComponent(d.token);
    $("autor").textContent = d.pedido ? d.pedido.autor : "";
    $("pedido").textContent = d.pedido ? d.pedido.texto : "Em breve alguém orará por você.";
    $("versos").innerHTML = d.pedido ? d.pedido.versos.map(v=>`<div><b>${esc(v.ref)}</b> — ${esc(v.texto)}</div>`).join("") : "";
    show("confirmacao");
  } catch(ex) { erro.textContent = ex.message; erro.classList.remove("hidden"); }
});

$("testemunho").addEventListener("submit", async (e) => {
  e.preventDefault();
  const erro = $("erro2"); erro.classList.add("hidden");
  const f = new FormData(e.target);
  try {
    await api("/api/testemunho", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({token:TOKEN, data:f.get("data"), texto:f.get("texto")})});
    erro.style.color = "var(--green)"; erro.textContent = "Testemunho recebido."; erro.classList.remove("hidden");
    e.target.reset();
  } catch(ex) { erro.textContent = ex.message; erro.classList.remove("hidden"); }
});

(async () => {
  try {
    const cfg = await api("/api/config");
    $("aviso").textContent = cfg.notice; $("aviso2").textContent = cfg.notice;
    const t = await api("/api/testimonies");
    $("testemunhos").innerHTML = t.itens.length
      ? t.itens.map(x=>`<div class="item"><div class="autor">${esc(x.nome)} · ${esc(x.data)}</div>${esc(x.texto)}</div>`).join("")
      : "<p class='pequeno'>Nenhum testemunho publicado ainda.</p>";
    const token = new URLSearchParams(location.search).get("token");
    if (token) {
      TOKEN = token;
      const me = await api("/api/me?token=" + encodeURIComponent(token));
      $("lista").innerHTML = me.recebidos.length
        ? me.recebidos.map(r=>`<div class="item"><div class="autor">${esc(r.autor)} · ${esc(r.data.slice(0,10))}</div><p>${esc(r.texto)}</p><div class="versos">${r.versos.map(v=>`<b>${esc(v.ref)}</b> — ${esc(v.texto)}`).join("<br>")}</div></div>`).join("")
        : "<p class='pequeno'>Você ainda não recebeu pedidos.</p>";
      show("meus");
    }
  } catch(ex) { console.error(ex); }
})();
