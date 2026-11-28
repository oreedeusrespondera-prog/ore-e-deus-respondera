const $ = (id) => document.getElementById(id);
const esc = (s) => String(s || "").replace(/[&<>\"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
let TOKEN = "";
let ULTIMO = null;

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
function versosHtml(versos) {
  return (versos || []).map(v => `<div><b>${esc(v.ref)}</b> — ${esc(v.texto)}</div>`).join("");
}
function pintarAviso() {
  $("aviso").textContent = t("notice");
}

$("form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const erro = $("erro"); erro.classList.add("hidden");
  const f = new FormData(e.target);
  try {
    const d = await api("/api/pedido", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({
      nome:f.get("nome"), email:f.get("email"), whatsapp:f.get("whatsapp"), texto:f.get("texto"), consent:f.get("consent")==="on", lang:window.IDIOMA
    })});
    TOKEN = d.token;
    ULTIMO = d;
    $("meu-link").href = "/?token=" + encodeURIComponent(d.token);
    $("autor").textContent = d.pedido ? d.pedido.autor : "";
    $("pedido").textContent = d.pedido ? d.pedido.texto : t("em_breve");
    $("versos").innerHTML = d.pedido ? versosHtml(d.pedido.versos) : "";
    show("confirmacao");
  } catch(ex) { erro.textContent = ex.message; erro.classList.remove("hidden"); }
});

const campoData = document.querySelector('#testemunho input[name="data"]');
if (campoData) campoData.addEventListener("input", () => {
  let v = campoData.value.replace(/\D/g, "").slice(0, 8);
  if (v.length > 2) v = v.slice(0, 2) + "-" + v.slice(2);
  if (v.length > 5) v = v.slice(0, 5) + "-" + v.slice(5);
  campoData.value = v;
});

$("testemunho").addEventListener("submit", async (e) => {
  e.preventDefault();
  const erro = $("erro2"); erro.classList.add("hidden");
  const f = new FormData(e.target);
  if (!/^\d{2}-\d{2}-\d{4}$/.test(f.get("data") || "")) {
    erro.textContent = t("data_invalida"); erro.classList.remove("hidden"); return;
  }
  try {
    await api("/api/testemunho", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({token:TOKEN, data:f.get("data"), texto:f.get("texto")})});
    erro.style.color = "#7a5a1e"; erro.textContent = t("testemunho_enviado"); erro.classList.remove("hidden");
    e.target.reset();
    await carregarTestemunhos();
  } catch(ex) { erro.textContent = ex.message; erro.classList.remove("hidden"); }
});

async function carregarTestemunhos() {
  const t = await api("/api/testimonies");
  $("testemunhos").innerHTML = t.itens.length
    ? t.itens.map(x=>`<div class="item"><div class="autor">${esc(x.nome)} · ${esc(x.data)}</div>${esc(x.texto)}</div>`).join("")
    : `<p class='pequeno'>${esc(window.t ? window.t("nenhum_testemunho") : "Nenhum testemunho publicado ainda.")}</p>`;
}

async function carregarMe() {
  if (!TOKEN) return;
  const me = await api("/api/me?token=" + encodeURIComponent(TOKEN) + "&lang=" + encodeURIComponent(window.IDIOMA));
  $("lista").innerHTML = me.recebidos.length
    ? me.recebidos.map(r=>`<div class="item"><div class="autor">${esc(r.autor)}</div><p>${esc(r.texto)}</p><div class="versos">${versosHtml(r.versos)}</div></div>`).join("")
    : `<p class='pequeno'>${esc(window.t("nenhum_recebido"))}</p>`;
}

document.addEventListener("idioma", () => {
  pintarAviso();
  if (ULTIMO && ULTIMO.pedido) {
    $("pedido").textContent = ULTIMO.pedido.texto;
    $("versos").innerHTML = versosHtml(window.IDIOMAS[window.IDIOMA].versos);
  }
  carregarTestemunhos().catch(()=>{});
  carregarMe().catch(()=>{});
});

(async () => {
  try {
    pintarAviso();
    await carregarTestemunhos();
    const token = new URLSearchParams(location.search).get("token");
    if (token) {
      TOKEN = token;
      await carregarMe();
      $("meus").querySelector("h2").textContent = t("titulo_meus");
      show("meus");
    }
  } catch(ex) { console.error(ex); }
})();
