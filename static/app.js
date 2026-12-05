const $ = (id) => document.getElementById(id);
const esc = (s) => String(s || "").replace(/[&<>\"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
let TOKEN = "", ULTIMO = null, PODE_TESTEMUNHAR = false, MEUS_PEDIDOS = [];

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

function abrirLogin() {
  $("login-painel").classList.remove("hidden");
  ["abrir-login-orar", "abrir-login-test"].forEach(id => $(id)?.classList.add("hidden"));
  $("login-form").querySelector("input")?.focus();
}

["abrir-login-orar", "abrir-login-test"].forEach(id => {
  const el = $(id);
  if (el) el.addEventListener("click", abrirLogin);
});

function lerCookie(nome = "ore_token") {
  const item = document.cookie.split("; ").find(x => x.startsWith(nome + "="));
  return item ? decodeURIComponent(item.split("=").slice(1).join("=")) : "";
}
function guardarToken(tok) {
  TOKEN = tok;
  localStorage.setItem("token", tok);
  document.cookie = "ore_token=" + encodeURIComponent(tok) + "; Max-Age=31536000; Path=/; SameSite=Lax";
}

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
    $("confirmacao").classList.remove("hidden");
    $("confirmacao").scrollIntoView({ behavior: "smooth", block: "center" });
    e.target.reset();
    await carregarMe();
  } catch(ex) { erro.textContent = ex.message; erro.classList.remove("hidden"); }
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

$("sair").addEventListener("click", () => {
  TOKEN = "";
  localStorage.removeItem("token");
  document.cookie = "ore_token=; Max-Age=0; Path=/";
  $("testemunho").classList.add("hidden");
  $("sem-token-testemunho").classList.remove("hidden");
  $("sem-token-orar").classList.remove("hidden");
  $("orar-conteudo").classList.add("hidden");
  $("mensagem-oracao").classList.add("hidden");
  $("login-painel").classList.add("hidden");
  ["abrir-login-orar", "abrir-login-test"].forEach(id => $(id)?.classList.remove("hidden"));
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
  const semPedido = $("sem-pedido-testemunho");
  if (!TOKEN) {
    semOrar.classList.remove("hidden"); comOrar.classList.add("hidden");
    semTest.classList.remove("hidden"); semPedido.classList.add("hidden");
    formTest.classList.add("hidden");
    $("mensagem-oracao").classList.add("hidden");
    return;
  }
  let me;
  try {
    me = await api("/api/me?token=" + encodeURIComponent(TOKEN) + "&lang=" + encodeURIComponent(window.IDIOMA));
  } catch(ex) {
    // Link vencido/inválido: limpa e mostra a opção de pedir outro pelo e-mail.
    TOKEN = "";
    localStorage.removeItem("token");
    document.cookie = "ore_token=; Max-Age=0; Path=/";
    semOrar.classList.remove("hidden"); comOrar.classList.add("hidden");
    semTest.classList.remove("hidden"); semPedido.classList.add("hidden");
    formTest.classList.add("hidden");
    $("mensagem-oracao").classList.add("hidden");
    return;
  }
  PODE_TESTEMUNHAR = !!me.pode_testemunhar;
  semTest.classList.add("hidden");
  semPedido.classList.toggle("hidden", PODE_TESTEMUNHAR);
  const seletor = $("pedido-escolhido");
  const pedidos = me.meus_pedidos || [];
  MEUS_PEDIDOS = pedidos;
  seletor.innerHTML = `<option value="">${esc(t("escolha_pedido"))}</option>` +
    pedidos.map(p => `<option value="${esc(p.id)}">${esc(p.texto.slice(0, 80))}${p.texto.length > 80 ? "…" : ""}${p.tem_testemunho ? " ✓" : ""}</option>`).join("");
  $("texto-pedido-escolhido").classList.add("hidden");
  $("lista").innerHTML = me.recebidos.length
    ? me.recebidos.map(r=>`<div class="item">
        <div class="autor">${esc(r.autor)}</div><p>${esc(r.texto)}</p>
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
  carregarLeitura().catch(()=>{});
  atualizarBotaoPush().catch(()=>{});
});

(async () => {
  try {
    const params = new URLSearchParams(location.search);
    const urlToken = params.get("token");
    if (urlToken) guardarToken(urlToken);
    else TOKEN = lerCookie() || localStorage.getItem("token") || "";
    // Nenhuma aba é aberta automaticamente: o conteúdo só aparece quando a
    // pessoa clica em "Pedir oração", "Orar por alguém" ou "Contar testemunho".
    if (lerCookie("ore_aba")) document.cookie = "ore_aba=; Max-Age=0; Path=/";
    pintarAviso();
    popularData();
    carregarTestemunhos().catch(()=>{});
    carregarLeitura().catch(()=>{});
    iniciarMusica();
    await carregarMe();
  } catch(ex) { console.error(ex); }
})();

// ---- Leitura bíblica diária e devocional ----
let LEITURA = null;
async function carregarLeitura() {
  try {
    LEITURA = await api("/api/biblia/dia?lang=" + encodeURIComponent(window.IDIOMA));
    if ($("leitura-ref")) $("leitura-ref").textContent = LEITURA.titulo || LEITURA.ref || "—";
    if ($("devocional-tema")) $("devocional-tema").textContent = LEITURA.tema || "—";
    atualizarMarcacao();
  } catch (e) {
    if ($("leitura-ref")) $("leitura-ref").textContent = "—";
  }
}
function abrirLeitura(devocional) {
  if (!LEITURA) return;
  $("leitura-modal-titulo").textContent = devocional ? t("devocional_titulo") : (LEITURA.titulo || LEITURA.ref);
  $("leitura-modal-ref").textContent = (LEITURA.ref || "") + " · " + (LEITURA.versao || "");
  const texto = $("leitura-modal-texto"), dev = $("leitura-modal-devocional");
  if (devocional) {
    texto.classList.add("hidden");
    dev.classList.remove("hidden");
    dev.innerHTML = "<p>" + esc(LEITURA.devocional || "") + "</p>";
  } else {
    dev.classList.add("hidden");
    texto.classList.remove("hidden");
    texto.innerHTML = LEITURA.texto
      ? "<p>" + esc(LEITURA.texto.replace(/\s+/g, " ")) + "</p>"
      : "<p class='pequeno'>" + esc(t("leitura_sem_texto")) + "</p>";
  }
  $("modal-leitura").classList.remove("hidden");
}
function chaveLeitura() { return "leitura_" + new Date().getFullYear(); }
function diasLidos() {
  try { const v = JSON.parse(localStorage.getItem(chaveLeitura()) || "[]"); return Array.isArray(v) ? v : []; }
  catch (e) { return []; }
}
function atualizarMarcacao() {
  const prog = $("progresso-leitura");
  if (prog) prog.textContent = t("leitura_progresso").replace("{n}", diasLidos().length);
  if (!$("modal-calendario")?.classList.contains("hidden")) renderizarCalendario();
}
// Calendário: a pessoa escolhe qualquer dia do ano e marca a leitura.
let MES_CALENDARIO = new Date().getMonth();
function diaDoAno(mes, dia) {
  return Math.round((Date.UTC(2026, mes, dia) - Date.UTC(2026, 0, 0)) / 86400000);
}
function alternarDia(mes, dia) {
  const chave = chaveLeitura(), lista = diasLidos(), alvo = diaDoAno(mes, dia);
  const i = lista.indexOf(alvo);
  if (i >= 0) lista.splice(i, 1); else lista.push(alvo);
  localStorage.setItem(chave, JSON.stringify(lista));
  atualizarMarcacao();
  renderizarCalendario();
}
function renderizarCalendario() {
  const meses = $("calendario-meses"), grade = $("calendario-grade"), semana = $("calendario-semana");
  if (!meses || !grade || !semana) return;
  const nomes = (window.IDIOMAS[window.IDIOMA] && window.IDIOMAS[window.IDIOMA].meses) || [];
  meses.innerHTML = nomes.map((n, i) =>
    `<button type="button" data-mes="${i}" class="${i === MES_CALENDARIO ? "ativo" : ""}">${esc(n.slice(0, 3))}</button>`).join("");
  meses.querySelectorAll("[data-mes]").forEach(b =>
    b.addEventListener("click", () => { MES_CALENDARIO = Number(b.dataset.mes); renderizarCalendario(); }));

  const letras = window.IDIOMA === "en" ? ["S","M","T","W","T","F","S"]
    : window.IDIOMA === "es" ? ["D","L","M","X","J","V","S"] : ["D","S","T","Q","Q","S","S"];
  semana.innerHTML = letras.map(l => `<span>${l}</span>`).join("");

  const primeiro = new Date(2026, MES_CALENDARIO, 1).getDay();
  const total = new Date(2026, MES_CALENDARIO + 1, 0).getDate();
  const lidos = diasLidos(), hoje = new Date();
  let html = "";
  for (let i = 0; i < primeiro; i++) html += `<button class="vazio" disabled></button>`;
  for (let d = 1; d <= total; d++) {
    const num = diaDoAno(MES_CALENDARIO, d);
    const feito = lidos.includes(num);
    const ehHoje = hoje.getMonth() === MES_CALENDARIO && hoje.getDate() === d;
    html += `<button type="button" data-dia="${d}" class="${feito ? "feito" : ""} ${ehHoje ? "hoje" : ""}">${feito ? "✓" : d}</button>`;
  }
  grade.innerHTML = html;
  grade.querySelectorAll("[data-dia]").forEach(b =>
    b.addEventListener("click", () => alternarDia(MES_CALENDARIO, Number(b.dataset.dia))));
  const prog = $("calendario-progresso");
  if (prog) prog.textContent = t("leitura_progresso").replace("{n}", lidos.length) + " · " + t("calendario_dica");
}
$("abrir-calendario")?.addEventListener("click", () => {
  renderizarCalendario();
  $("modal-calendario").classList.remove("hidden");
});
$("calendario-fechar")?.addEventListener("click", () => $("modal-calendario").classList.add("hidden"));
$("modal-calendario")?.addEventListener("click", (e) => {
  if (e.target === $("modal-calendario")) $("modal-calendario").classList.add("hidden");
});
$("calendario-hoje")?.addEventListener("click", () => {
  MES_CALENDARIO = new Date().getMonth();
  renderizarCalendario();
});
$("ler-biblia")?.addEventListener("click", () => abrirLeitura(false));
$("ler-devocional")?.addEventListener("click", () => abrirLeitura(true));
$("leitura-fechar")?.addEventListener("click", () => $("modal-leitura").classList.add("hidden"));
$("modal-leitura")?.addEventListener("click", (e) => {
  if (e.target === $("modal-leitura")) $("modal-leitura").classList.add("hidden");
});

// ---- Música ambiente para oração (desligada por padrão) ----
function mostrarToast(mensagem) {
  const el = $("toast");
  if (!el) return;
  el.textContent = mensagem;
  el.classList.remove("hidden");
  clearTimeout(el._timer);
  el._timer = setTimeout(() => el.classList.add("hidden"), 3200);
}

$("notif-btn")?.addEventListener("click", async () => {
  await alternarPush();
  try {
    const reg = await navigator.serviceWorker.ready;
    const sub = await reg.pushManager.getSubscription();
    mostrarToast(sub ? t("toast_avisos_on") : t("toast_avisos_off"));
  } catch (e) { /* navegador sem suporte */ }
});

function musicaAtiva() {
  return localStorage.getItem("musica") !== "off";
}
function aplicarMusica() {
  const btn = $("music-btn"), audio = $("musica");
  if (!btn || !audio) return;
  const ativo = musicaAtiva();
  btn.classList.toggle("ativo", ativo);
  btn.title = ativo ? t("musica_ativa") : t("musica_inativa");
  audio.volume = 0.5;
  if (ativo) audio.play().catch(() => {}); else audio.pause();
}
// ---- Abertura: portas da igreja se abrindo (uma vez por sessão) ----
(function(){
  const a = $("abertura");
  if(!a) return;
  // As portas se abrem em cada visita, para marcar a entrada na casa de fé.
  requestAnimationFrame(()=>requestAnimationFrame(()=>{
    setTimeout(()=>{
      a.classList.add("aberta");
      setTimeout(()=>{
        a.classList.add("abrindo");
        setTimeout(()=>a.remove(), 600);
      }, 1350);
    }, 350);
  }));
})();

function iniciarMusica() {
  const audio = $("musica");
  $("music-btn")?.addEventListener("click", () => {
    localStorage.setItem("musica", musicaAtiva() ? "off" : "on");
    aplicarMusica();
  });
  aplicarMusica();
  // Navegadores só permitem áudio com som após um gesto do usuário.
  if (musicaAtiva() && audio) {
    const tocar = () => {
      audio.play().catch(() => {});
      document.removeEventListener("pointerdown", tocar);
      document.removeEventListener("keydown", tocar);
    };
    document.addEventListener("pointerdown", tocar);
    document.addEventListener("keydown", tocar);
  }
}


// ---- Avisos no dispositivo (Web Push): sem app, sem telefone, sem cobrança ----
function chaveParaUint8(chave) {
  const padding = "=".repeat((4 - chave.length % 4) % 4);
  const base64 = (chave + padding).replace(/-/g, "+").replace(/_/g, "/");
  return new Uint8Array(Array.from(atob(base64), c => c.charCodeAt(0)));
}

async function atualizarBotaoPush() {
  const btn = $("push-btn"), nota = $("push-nota");
  if (!btn || !nota) return;
  if (!("serviceWorker" in navigator) || !("PushManager" in window) || !window.Notification) {
    btn.disabled = true;
    btn.textContent = t("avisos_indisponivel");
    return;
  }
  try {
    const reg = await navigator.serviceWorker.ready;
    const sub = await reg.pushManager.getSubscription();
    btn.textContent = sub ? t("avisos_desativar") : t("avisos_ativar");
    btn.dataset.estado = sub ? "on" : "off";
    nota.textContent = sub ? t("avisos_ativo") : t("avisos_nota");
  } catch (e) { /* navegador sem suporte */ }
}

async function alternarPush() {
  const btn = $("push-btn"), nota = $("push-nota");
  if (btn) btn.disabled = true;
  try {
    const reg = await navigator.serviceWorker.ready;
    let sub = await reg.pushManager.getSubscription();
    if (sub) {
      await api("/api/push/desinscrever", {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ endpoint: sub.endpoint })
      });
      await sub.unsubscribe();
    } else {
      const cfg = await (await fetch("/api/push/chave")).json();
      if (!cfg.ativo || !cfg.chave) throw new Error(t("avisos_indisponivel"));
      sub = await reg.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: chaveParaUint8(cfg.chave),
      });
      const j = sub.toJSON();
      await api("/api/push/inscrever", {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ endpoint: j.endpoint, keys: j.keys, token: TOKEN, lang: window.IDIOMA })
      });
    }
    await atualizarBotaoPush();
  } catch (ex) {
    const nome = ex && ex.name || "";
    const texto = String(ex && ex.message || ex);
    const msg = nome === "NotAllowedError" ? t("avisos_indisponivel")
      : /push service|Registration failed/i.test(texto) ? t("avisos_erro_push")
      : texto.slice(0, 160);
    if (nota) nota.textContent = msg;
    const modalNota = $("modal-avisos")?.querySelector(".pequeno");
    if (modalNota && !$("modal-avisos").classList.contains("hidden")) modalNota.textContent = msg;
  } finally { if (btn) btn.disabled = false; }
}

(async () => {
  if (!("serviceWorker" in navigator)) return;
  try {
    await navigator.serviceWorker.register("/sw.js", { scope: "/" });
    await atualizarBotaoPush();
    await mostrarModalAvisos();
  } catch (e) { console.error("Service worker:", e); }
})();

function fecharModalAvisos() {
  const modal = $("modal-avisos");
  if (!modal) return;
  modal.classList.add("hidden");
  localStorage.setItem("avisos_visto", "1");
}

async function mostrarModalAvisos() {
  const modal = $("modal-avisos");
  if (!modal || localStorage.getItem("avisos_visto") === "1") return;
  try {
    const reg = await navigator.serviceWorker.ready;
    if (await reg.pushManager.getSubscription()) return;
  } catch (e) { return; }
  setTimeout(() => modal.classList.remove("hidden"), 1400);
}

$("modal-fechar")?.addEventListener("click", () => fecharModalAvisos(false));
$("modal-agora-nao")?.addEventListener("click", () => fecharModalAvisos(false));
$("modal-aceitar")?.addEventListener("click", () => {
  // Fecha primeiro: o pedido de permissão do navegador aparece fora da página.
  fecharModalAvisos(true);
  alternarPush();
});
