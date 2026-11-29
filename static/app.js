const $ = (id) => document.getElementById(id);
const esc = (s) => String(s || "").replace(/[&<>\"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
let TOKEN = "", ULTIMO = null, PODE_TESTEMUNHAR = false, MEUS_PEDIDOS = [], NOME_USUARIO = "";

async function api(path, options) {
  const r = await fetch(path, options);
  const d = await r.json();
  if (!r.ok) throw new Error(d.erro || "Erro");
  return d;
}
function versosHtml(versos) {
  return (versos || []).map(v => `<div><b>${esc(v.ref)}</b> — ${esc(v.texto)}</div>`).join("");
}
function pintarAviso() { $("aviso").textContent = t("notice"); }

function mostrarAba(nome) {
  document.querySelectorAll("[data-aba]").forEach(b => b.classList.toggle("ativo", b.dataset.aba === nome));
  ["pedir", "orar", "testemunho"].forEach(n => {
    const el = $("aba-" + n);
    if (el) el.classList.toggle("hidden", n !== nome);
  });
  const barra = document.querySelector(".abas");
  if (barra) barra.scrollIntoView({ behavior: "smooth", block: "start" });
}
window.mostrarAba = mostrarAba;

function atualizarAcesso() {
  const entrar = $("entrar-btn"), usuario = $("usuario"), sair = $("sair-header");
  if (!entrar || !usuario || !sair) return;
  entrar.classList.toggle("hidden", !!TOKEN);
  sair.classList.toggle("hidden", !TOKEN);
  usuario.classList.toggle("hidden", !TOKEN);
  usuario.textContent = TOKEN && NOME_USUARIO ? NOME_USUARIO : "";
}
function abrirLogin() {
  $("login-painel").classList.remove("hidden");
  $("entrar-btn").classList.add("hidden");
  ["abrir-login-orar", "abrir-login-test"].forEach(id => $(id)?.classList.add("hidden"));
  $("login-form").querySelector("input")?.focus();
}

["entrar-btn", "abrir-login-orar", "abrir-login-test"].forEach(id => {
  const el = $(id);
  if (el) el.addEventListener("click", abrirLogin);
});

function guardarToken(tok) { TOKEN = tok; localStorage.setItem("token", tok); }

document.querySelectorAll("[data-aba]").forEach(b =>
  b.addEventListener("click", () => mostrarAba(b.dataset.aba)));
document.querySelectorAll("[data-ir]").forEach(b =>
  b.addEventListener("click", () => mostrarAba(b.dataset.ir)));

$("form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const erro = $("erro"); erro.classList.add("hidden");
  const f = new FormData(e.target);
  try {
    const d = await api("/api/pedido", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({
      nome:f.get("nome"), email:f.get("email"), whatsapp:f.get("whatsapp"), texto:f.get("texto"),
      consent:f.get("consent")==="on", lang:window.IDIOMA
    })});
    guardarToken(d.token);
    ULTIMO = d;
    $("autor").textContent = d.pedido ? d.pedido.autor : "";
    $("pedido").textContent = d.pedido ? d.pedido.texto : t("em_breve");
    $("versos").innerHTML = d.pedido ? versosHtml(d.pedido.versos) : "";
    $("inicio").classList.add("hidden");
    $("confirmacao").classList.remove("hidden");
    await carregarMe();
  } catch(ex) { erro.textContent = ex.message; erro.classList.remove("hidden"); }
});

$("sair").addEventListener("click", () => {
  TOKEN = "";
  localStorage.removeItem("token");
  $("testemunho").classList.add("hidden");
  $("sem-token-testemunho").classList.remove("hidden");
});

$("login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const erro = $("login-msg"); erro.classList.add("hidden");
  const f = new FormData(e.target);
  try {
    await api("/api/login", {method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({nome:f.get("nome"), email:f.get("email"), lang:window.IDIOMA})});
    erro.style.color = "var(--sucesso)";
    erro.textContent = t("link_enviado");
    erro.classList.remove("hidden");
  } catch(ex) { erro.style.color = "var(--erro)"; erro.textContent = ex.message; erro.classList.remove("hidden"); }
});

$("sair-header").addEventListener("click", () => {
  TOKEN = ""; NOME_USUARIO = "";
  localStorage.removeItem("token");
  $("testemunho").classList.add("hidden");
  $("sem-token-testemunho").classList.remove("hidden");
  $("sem-token-orar").classList.remove("hidden");
  $("orar-conteudo").classList.add("hidden");
  $("mensagem-oracao").classList.add("hidden");
  $("login-painel").classList.add("hidden");
  ["abrir-login-orar", "abrir-login-test"].forEach(id => $(id)?.classList.remove("hidden"));
  atualizarAcesso();
});

$("pedido-escolhido").addEventListener("change", (e) => {
  const p = (MEUS_PEDIDOS || []).find(x => x.id === e.target.value);
  const caixa = $("texto-pedido-escolhido");
  if (p) { caixa.textContent = p.texto; caixa.classList.remove("hidden"); }
  else caixa.classList.add("hidden");
});

function popularData() {
  const dia = $("dia-resposta"), mes = $("mes-resposta"), ano = $("ano-resposta");
  if (!dia || !mes || !ano) return;
  const hoje = new Date(), atual = hoje.getFullYear();
  dia.innerHTML = Array.from({length:31}, (_,i) => `<option value="${i+1}">${i+1}</option>`).join("");
  mes.innerHTML = (window.IDIOMAS[window.IDIOMA].meses || []).map((m,i) => `<option value="${i+1}">${esc(m)}</option>`).join("");
  const anos = [];
  for (let a = atual + 1; a >= atual - 6; a--) anos.push(a);
  ano.innerHTML = anos.map(a => `<option value="${a}">${a}</option>`).join("");
  dia.value = String(hoje.getDate());
  mes.value = String(hoje.getMonth() + 1);
  ano.value = String(atual);
}
function dataEscolhida() {
  const d = $("dia-resposta").value, m = $("mes-resposta").value, a = $("ano-resposta").value;
  if (!d || !m || !a) return "";
  const dd = String(d).padStart(2, "0"), mm = String(m).padStart(2, "0");
  return window.IDIOMA === "pt" ? `${dd}-${mm}-${a}` : `${mm}/${dd}/${a}`;
}

$("testemunho").addEventListener("submit", async (e) => {
  e.preventDefault();
  const erro = $("erro2"); erro.classList.add("hidden");
  const f = new FormData(e.target);
  const data = dataEscolhida();
  if (!f.get("pedido_id")) {
    erro.style.color = "var(--erro)"; erro.textContent = t("escolha_pedido"); erro.classList.remove("hidden"); return;
  }
  if (!data) {
    erro.style.color = "var(--erro)"; erro.textContent = t("data_invalida"); erro.classList.remove("hidden"); return;
  }
  try {
    await api("/api/testemunho", {method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({token:TOKEN, pedido_id:f.get("pedido_id"), data:data,
                           texto:f.get("texto"), lang:window.IDIOMA})});
    erro.style.color = "#7a5a1e"; erro.textContent = t("testemunho_enviado"); erro.classList.remove("hidden");
    e.target.reset();
    await carregarTestemunhos();
  } catch(ex) { erro.textContent = ex.message; erro.classList.remove("hidden"); }
});

let TESTEMUNHOS = [], INDICE_TESTE = 0, TIMER_TESTE = null;

function pararDestaque() { if (TIMER_TESTE) { clearInterval(TIMER_TESTE); TIMER_TESTE = null; } }
function iniciarDestaque() {
  pararDestaque();
  if (TESTEMUNHOS.length < 2) return;
  TIMER_TESTE = setInterval(() => mudarDestaque(1), 12000);
}
function mudarDestaque(delta) {
  if (!TESTEMUNHOS.length) return;
  INDICE_TESTE = (INDICE_TESTE + delta + TESTEMUNHOS.length) % TESTEMUNHOS.length;
  pintarDestaque();
}
function pintarDestaque() {
  const caixa = $("destaque-testemunho"), cartao = $("destaque-cartao");
  caixa.classList.remove("hidden");
  const controles = caixa.querySelector(".controles");
  if (!TESTEMUNHOS.length) {
    cartao.innerHTML = `<p class='pequeno'>${esc(t("nenhum_testemunho"))}</p>`;
    $("test-pontos").innerHTML = "";
    if (controles) controles.classList.add("hidden");
    return;
  }
  if (controles) controles.classList.remove("hidden");
  const x = TESTEMUNHOS[INDICE_TESTE];
  cartao.classList.add("mudando");
  setTimeout(() => {
    cartao.innerHTML = `<div class="autor">${esc(x.nome)} · ${esc(x.data)}</div><p>${esc(x.texto)}</p>`;
    cartao.classList.remove("mudando");
  }, 180);
  $("test-pontos").innerHTML = TESTEMUNHOS.map((_, i) =>
    `<span class="${i === INDICE_TESTE ? "ativo" : ""}" data-ponto="${i}"></span>`).join("");
  $("test-pontos").querySelectorAll("[data-ponto]").forEach(p =>
    p.addEventListener("click", () => { INDICE_TESTE = Number(p.dataset.ponto); pintarDestaque(); iniciarDestaque(); }));
}

async function carregarTestemunhos() {
  const d = await api("/api/testimonies");
  TESTEMUNHOS = d.itens;
  if (INDICE_TESTE >= TESTEMUNHOS.length) INDICE_TESTE = 0;
  pintarDestaque();
  iniciarDestaque();
}

$("test-prev").addEventListener("click", () => { mudarDestaque(-1); iniciarDestaque(); });
$("test-next").addEventListener("click", () => { mudarDestaque(1); iniciarDestaque(); });
$("destaque-testemunho").addEventListener("mouseenter", pararDestaque);
$("destaque-testemunho").addEventListener("mouseleave", iniciarDestaque);
$("destaque-testemunho").addEventListener("focusin", pararDestaque);
$("destaque-testemunho").addEventListener("focusout", iniciarDestaque);

async function carregarMe() {
  const semOrar = $("sem-token-orar"), comOrar = $("orar-conteudo");
  const semTest = $("sem-token-testemunho"), formTest = $("testemunho");
  if (!TOKEN) {
    NOME_USUARIO = "";
    atualizarAcesso();
    semOrar.classList.remove("hidden"); comOrar.classList.add("hidden");
    semTest.classList.remove("hidden"); formTest.classList.add("hidden");
    $("mensagem-oracao").classList.add("hidden");
    return;
  }
  let me;
  try {
    me = await api("/api/me?token=" + encodeURIComponent(TOKEN) + "&lang=" + encodeURIComponent(window.IDIOMA));
  } catch(ex) {
    // Link vencido/inválido: limpa e mostra a opção de pedir outro pelo e-mail.
    TOKEN = ""; NOME_USUARIO = "";
    localStorage.removeItem("token");
    atualizarAcesso();
    semOrar.classList.remove("hidden"); comOrar.classList.add("hidden");
    semTest.classList.remove("hidden"); formTest.classList.add("hidden");
    $("mensagem-oracao").classList.add("hidden");
    return;
  }
  NOME_USUARIO = me.nome || "";
  atualizarAcesso();
  PODE_TESTEMUNHAR = !!me.pode_testemunhar;
  const seletor = $("pedido-escolhido");
  const pedidos = me.meus_pedidos || [];
  MEUS_PEDIDOS = pedidos;
  seletor.innerHTML = `<option value="">${esc(t("escolha_pedido"))}</option>` +
    pedidos.map(p => `<option value="${esc(p.id)}">${esc(p.texto.slice(0, 80))}${p.texto.length > 80 ? "…" : ""}${p.tem_testemunho ? " ✓" : ""}</option>`).join("");
  $("texto-pedido-escolhido").classList.add("hidden");
  $("lista").innerHTML = me.recebidos.length
    ? me.recebidos.map(r=>`<div class="item">
        <div class="autor">${esc(r.autor)}</div><p>${esc(r.texto)}</p>
        <div class="versos">${versosHtml(r.versos)}</div>
        <label class="check-confirmar">
          <input type="checkbox" data-confirmar="${esc(r.id)}" ${r.confirmado ? "checked disabled" : ""}>
          <span>${esc(t("orei_por_este"))}</span>
        </label>
      </div>`).join("")
    : `<p class='pequeno'>${esc(t("nenhum_recebido"))}</p>`;
  $("lista").querySelectorAll("[data-confirmar]:not(:disabled)").forEach(c =>
    c.addEventListener("change", async () => {
      c.disabled = true;
      try {
        await api("/api/confirmar-oracao", {method:"POST", headers:{"Content-Type":"application/json"},
          body:JSON.stringify({token:TOKEN, pedido_id:c.dataset.confirmar, lang:window.IDIOMA})});
      } catch(ex) { c.checked = false; c.disabled = false; alert(ex.message); }
    }));

  const msgs = me.confirmacoes_recebidas || [];
  const aviso = $("mensagem-oracao");
  if (msgs.length) {
    aviso.innerHTML = msgs.map(m => `${esc(t("esta_orando")).replace("{nome}", esc(m.nome))}`).join("<br>");
    aviso.classList.remove("hidden");
  } else aviso.classList.add("hidden");

  semOrar.classList.add("hidden"); comOrar.classList.remove("hidden");
  semTest.classList.toggle("hidden", PODE_TESTEMUNHAR);
  formTest.classList.toggle("hidden", !PODE_TESTEMUNHAR);
}

document.addEventListener("idioma", () => {
  pintarAviso();
  popularData();
  if (ULTIMO && ULTIMO.pedido) {
    $("pedido").textContent = ULTIMO.pedido.texto;
    $("versos").innerHTML = versosHtml(window.IDIOMAS[window.IDIOMA].versos);
  }
  carregarTestemunhos().catch(()=>{});
  carregarMe().catch(()=>{});
});

(async () => {
  try {
    const params = new URLSearchParams(location.search);
    const urlToken = params.get("token");
    if (urlToken) guardarToken(urlToken);
    else TOKEN = localStorage.getItem("token") || "";
    const aba = params.get("aba");
    // A aba é escolhida antes de qualquer carregamento, para um link inválido
    // nunca deixar a pessoa na aba errada.
    const destino = ["testemunho", "orar", "pedir"].includes(aba)
      ? aba : (urlToken ? "orar" : "pedir");
    mostrarAba(destino);
    pintarAviso();
    popularData();
    carregarTestemunhos().catch(()=>{});
    await carregarMe();
  } catch(ex) { console.error(ex); }
})();
