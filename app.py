# -*- coding: utf-8 -*-
"""Ore e Deus Responderá — site publicável (Python puro, sem dependências)."""
import json
import os
import base64
import secrets
import datetime
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "store.json")
STATIC = os.path.join(BASE, "static")

# Endereço secreto da administração (não é linkado em nenhum lugar do site).
ADMIN_PATH = "/painel-b6b52a5e580fff75092d"

# Persistência em repositório privado no GitHub (sobrevive a reinícios).
GH_TOKEN = os.environ.get("DATA_TOKEN", "")
GH_REPO = os.environ.get("DATA_REPO", "oreedeusrespondera-prog/ore-e-deus-respondera-dados")
GH_PATH = "store.json"
LOCK = threading.RLock()
SHA = [None]

# Chave opcional do Gemini. Se definida, a IA decide; senão, usa o filtro local.
GEMINI_KEY = os.environ.get("GEMINI_KEY", "")

NOTICE = ("Aviso: Esta é uma corrente de oração — um ora pelo outro. "
          "Você receberá um outro pedido para também participar.")

VERSOS = [
    {"ref": "Tiago 5:16", "texto": "Orai uns pelos outros, para que sejais curados. A oração eficaz do justo pode muito em seus efeitos."},
    {"ref": "2 Coríntios 1:11", "texto": "com a ajuda das vossas orações por nós, para que, por muitos, sejam dadas graças a Deus por nós."},
    {"ref": "Mateus 18:19", "texto": "Se dois de vós concordarem na terra acerca de qualquer coisa que pedirem, isso lhes será feito por meu Pai que está nos céus."},
]

# Quando o pedido foge ao padrão cristão, a pessoa passa a ser o motivo da oração.
CONVERSAO = {
    "pt": "Ore por {nome}, para que o Senhor tenha misericórdia e o conduza a um encontro real com Jesus Cristo. Amém.",
    "en": "Pray for {name}, that the Lord may have mercy and lead them to a real encounter with Jesus Christ. Amen.",
    "es": "Ora por {nombre}, para que el Señor tenga misericordia y lo lleve a un encuentro real con Jesucristo. Amén.",
}

CRISTAOS = [
    "deus", "jesus", "cristo", "or", "oracao", "oração", "amen", "amém", "biblia", "bíblia",
    "evangelho", "igreja", "espirito", "espírito", "graca", "graça", "senhor", "fe", "salmo",
    "batismo", "batizado", "convers", "cristao", "cristão", "louvado", "gloria", "glória",
    "obrigado", "parabens", "parabéns", "milagre", "curado", "curada", "resposta",
]
# Sinais contrários aos padrões cristãos.
CONTRARIOS_FORTES = [
    "alá", "islam", "islamismo", "maomé", "maome", "buda", "budista", "hindu", "xamanismo",
    "espiritismo", "kardec", "umbanda", "candomblé", "candomble", "macumba", "reiki",
    "horóscopo", "horoscopo", "astrologia", "tarot", "cartomante", "bruxaria", "bruxo",
    "feitico", "feitiço", "feiti", "magia negra", "satanás", "satanas", "lucifer",
    "deus não existe", "deus nao existe", "jesus é mentira", "jesus e mentira",
    "bíblia é falsa", "biblia e falsa", "odeio deus", "amaldiçoo", "amaldicoo",
    "porn", "orgasmo", "incesto", "matar", "assassinar", "suicid", "automutila",
    "vingan", "tráfico", "trafico", "roubo", "golpe", "droga",
]
# Palavras que só são problema se não houver contexto cristão (ex.: "livra-nos do diabo").
CONTRARIOS_CONTEXTUAIS = ["diabo", "tentação", "tentacao", "sexo"]


def gh_headers():
    return {
        "Authorization": "Bearer " + GH_TOKEN,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
    }


def gh_get():
    url = "https://api.github.com/repos/%s/contents/%s" % (GH_REPO, GH_PATH)
    req = urllib.request.Request(url, headers=gh_headers())
    with urllib.request.urlopen(req, timeout=25) as r:
        d = json.load(r)
    return base64.b64decode(d["content"]).decode("utf-8"), d["sha"]


def gh_put(conteudo, sha):
    url = "https://api.github.com/repos/%s/contents/%s" % (GH_REPO, GH_PATH)
    corpo = json.dumps({
        "message": "Atualizar dados da corrente",
        "content": base64.b64encode(conteudo.encode("utf-8")).decode(),
        "sha": sha,
    }).encode()
    req = urllib.request.Request(url, data=corpo, headers=gh_headers(), method="PUT")
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)


def carregar():
    vazio = {"pessoas": [], "pedidos": [], "entregas": [], "testemunhos": []}
    if GH_TOKEN:
        try:
            texto, sha = gh_get()
            SHA[0] = sha
            print("Dados carregados do GitHub.", flush=True)
            return json.loads(texto)
        except Exception as e:
            print("Falha ao carregar do GitHub:", e, flush=True)
    if os.path.exists(DATA):
        with open(DATA, "r", encoding="utf-8") as f:
            return json.load(f)
    return vazio


def salvar(d):
    conteudo = json.dumps(d, ensure_ascii=False, indent=2)
    with LOCK:
        os.makedirs(os.path.dirname(DATA), exist_ok=True)
        with open(DATA + ".tmp", "w", encoding="utf-8") as f:
            f.write(conteudo)
        os.replace(DATA + ".tmp", DATA)
        if GH_TOKEN:
            try:
                if not SHA[0]:
                    _, SHA[0] = gh_get()
                resposta = gh_put(conteudo, SHA[0])
                SHA[0] = resposta["content"]["sha"]
                print("Dados salvos no GitHub.", flush=True)
            except Exception as e:
                print("Falha ao salvar no GitHub:", e, flush=True)


DB = carregar()


def filtro_ia(texto, tipo):
    """Usa o Gemini se houver chave; senão retorna None para o filtro local."""
    if not GEMINI_KEY:
        return None
    regra = ("Se for pedido de oração cristão, responda APROVADO. Se o texto ou a pessoa "
             "estiver fora dos padrões cristãos (outra religião, ocultismo, blasfêmia, "
             "violência ou conteúdo sexual), responda CONVERTIDO para pedidos e REJEITADO "
             "para testemunhos. Responda apenas uma palavra.") if tipo == "pedido" else (
             "Se for testemunho de uma resposta de Deus dentro da fé cristã, responda "
             "APROVADO. Se for não cristão, responda REJEITADO. Responda apenas uma palavra.")
    try:
        corpo = json.dumps({"contents": [{"parts": [{"text": regra + "\n\nTexto: " + texto}]}]}).encode()
        req = urllib.request.Request(
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=" + GEMINI_KEY,
            data=corpo, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.load(r)
        saida = d["candidates"][0]["content"]["parts"][0]["text"].strip().upper()
        for opcao in ("APROVADO", "CONVERTIDO", "REJEITADO"):
            if opcao in saida:
                return opcao.lower()
    except Exception as e:
        print("Filtro IA indisponível:", e, flush=True)
    return None


def classificar(texto, tipo):
    outro = filtro_ia(texto, tipo)
    if outro in ("aprovado", "convertido", "rejeitado"):
        return outro
    t = texto.lower()
    n_cr = sum(1 for p in CRISTAOS if p in t)
    fortes = [p for p in CONTRARIOS_FORTES if p in t]
    contextuais = [p for p in CONTRARIOS_CONTEXTUAIS if p in t]
    if tipo == "testemunho":
        if fortes or contextuais:
            return "rejeitado"
        return "aprovado" if n_cr else "revisar"
    # Pedidos: o que não bate com o padrão vira oração pela conversão da pessoa.
    if fortes:
        return "convertido"
    if contextuais and not n_cr:
        return "convertido"
    return "aprovado" if n_cr else "revisar"


def texto_pedido(pedido, lang="pt"):
    if pedido.get("status") == "convertido":
        texto = CONVERSAO.get(lang, CONVERSAO["pt"])
        for marcador in ("{nome}", "{name}", "{nombre}"):
            texto = texto.replace(marcador, pedido.get("nome", ""))
        return texto
    return pedido.get("texto", "")


def ja_entregue(pedido, pessoa):
    return any(e["pedido"] == pedido and e["pessoa"] == pessoa for e in DB["entregas"])


def entregar(pedido, pessoa, canal):
    if ja_entregue(pedido, pessoa):
        return
    DB["entregas"].append({
        "pedido": pedido, "pessoa": pessoa, "canal": canal,
        "data": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    })


def escolher_pedido(pessoa_id):
    for r in DB["pedidos"]:
        if r["status"] in ("aprovado", "convertido") and r["autor"] != pessoa_id and not ja_entregue(r["id"], pessoa_id):
            return r
    return None


def semana():
    iso = datetime.date.today().isocalendar()
    return "%d-W%02d" % (iso.year, iso.week)


def travado(fn):
    def wrapper(self, *args, **kwargs):
        with LOCK:
            return fn(self, *args, **kwargs)
    return wrapper


TIPOS_MIME = {
    ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8", ".png": "image/png",
    ".ico": "image/x-icon",
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def arquivo(self, nome, extra=None):
        p = os.path.join(STATIC, nome)
        if not os.path.exists(p):
            return self.send_error(404)
        with open(p, "rb") as f:
            b = f.read()
        ext = os.path.splitext(nome)[1].lower()
        self.send_response(200)
        self.send_header("Content-Type", TIPOS_MIME.get(ext, "application/octet-stream"))
        self.send_header("Content-Length", str(len(b)))
        # Sem cache longo: alterações de layout/idioma aparecem na hora.
        self.send_header("Cache-Control", "no-cache, must-revalidate")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(b)

    def arquivo_base(self, nome, mime):
        p = os.path.join(BASE, nome)
        if not os.path.exists(p):
            return self.send_error(404)
        with open(p, "rb") as f:
            b = f.read()
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def corpo(self):
        n = int(self.headers.get("Content-Length", "0"))
        return json.loads(self.rfile.read(n).decode()) if n else {}

    @travado
    def do_GET(self):
        u = urlparse(self.path)
        p, q = u.path, parse_qs(u.query)
        if p in ("/", "/index.html"):
            return self.arquivo("index.html")
        if p == "/robots.txt":
            return self.arquivo_base("robots.txt", "text/plain; charset=utf-8")
        if p == "/sitemap.xml":
            return self.arquivo_base("sitemap.xml", "application/xml; charset=utf-8")
        if p == ADMIN_PATH:
            return self.arquivo("admin.html", {"X-Robots-Tag": "noindex, nofollow"})
        STATIC_PUBLIC = ("/style.css", "/app.js", "/i18n.js",
                         "/logo.png", "/favicon.png", "/og-image.png",
                         "/faixa.png", "/faixa-pt.png", "/faixa-en.png", "/faixa-es.png",
                         "/logo-pt.png", "/logo-en.png", "/logo-es.png",
                         "/favicon-pt.png", "/favicon-en.png", "/favicon-es.png",
                         "/og-pt.png", "/og-en.png", "/og-es.png")
        if p in STATIC_PUBLIC:
            return self.arquivo(p[1:])
        if p in ("/sobre", "/contato", "/privacidade", "/termos"):
            return self.arquivo(p[1:] + ".html")
        if p == "/api/config":
            return self.json({"notice": NOTICE, "versos": VERSOS})
        if p == "/api/testimonies":
            itens = [{"nome": (next((x for x in DB["pessoas"] if x["id"] == t["pessoa"]), {})).get("nome", ""),
                      "data": t["data"], "texto": t["texto"]}
                     for t in DB["testemunhos"] if t["status"] == "aprovado"]
            return self.json({"itens": itens})
        if p == "/api/me":
            token = (q.get("token") or [""])[0]
            lang = (q.get("lang") or ["pt"])[0]
            pessoa = next((x for x in DB["pessoas"] if x["token"] == token), None)
            if not pessoa:
                return self.json({"erro": "Link inválido."}, 401)
            wk = semana()
            if pessoa.get("semana") != wk:
                pedido = escolher_pedido(pessoa["id"])
                if pedido:
                    entregar(pedido["id"], pessoa["id"], "semanal")
                pessoa["semana"] = wk
                salvar(DB)
            recebidos = []
            for e in DB["entregas"]:
                if e["pessoa"] != pessoa["id"]:
                    continue
                r = next((x for x in DB["pedidos"] if x["id"] == e["pedido"]), None)
                if r and r["status"] in ("aprovado", "convertido"):
                    recebidos.append({"texto": texto_pedido(r, lang), "autor": r["nome"],
                                      "data": e["data"], "versos": r["versos"]})
            return self.json({"nome": pessoa["nome"], "recebidos": recebidos})
        if p == "/api/admin":
            if (q.get("token") or [""])[0] != os.environ.get("ADMIN", "admin"):
                return self.json({"erro": "Não autorizado."}, 401)
            return self.json(DB)
        return self.json({"erro": "Não encontrado."}, 404)

    @travado
    def do_POST(self):
        p = urlparse(self.path).path
        if p == "/api/pedido":
            d = self.corpo()
            nome, email, zap, texto = [(d.get(k) or "").strip() for k in ("nome", "email", "whatsapp", "texto")]
            lang = d.get("lang", "pt")
            if not nome or not email or not zap or len(texto) < 5 or not d.get("consent"):
                return self.json({"erro": "Preencha todos os campos."}, 400)
            status = classificar(texto, "pedido")
            pessoa = next((x for x in DB["pessoas"] if x["email"] == email.lower() or x["zap"] == zap), None)
            if not pessoa:
                pessoa = {"id": secrets.token_hex(6), "nome": nome, "email": email.lower(),
                          "zap": zap, "token": secrets.token_hex(16), "semana": None}
                DB["pessoas"].append(pessoa)
            pedido = None
            if status != "rejeitado":
                pedido = {"id": secrets.token_hex(6), "autor": pessoa["id"], "nome": nome,
                          "texto": texto, "status": status, "versos": VERSOS,
                          "data": datetime.datetime.now(datetime.timezone.utc).isoformat()}
                DB["pedidos"].append(pedido)
                for outro in DB["pessoas"]:
                    if outro["id"] != pessoa["id"]:
                        entregar(pedido["id"], outro["id"], "site")
            proximo = escolher_pedido(pessoa["id"])
            if proximo:
                entregar(proximo["id"], pessoa["id"], "site")
            salvar(DB)
            return self.json({"status": status, "token": pessoa["token"],
                              "pedido": {"texto": texto_pedido(proximo, lang), "autor": proximo["nome"],
                                         "versos": proximo["versos"]} if proximo else None,
                              "notice": NOTICE})
        if p == "/api/testemunho":
            d = self.corpo()
            pessoa = next((x for x in DB["pessoas"] if x["token"] == d.get("token")), None)
            if not pessoa:
                return self.json({"erro": "Link inválido."}, 401)
            texto = (d.get("texto") or "").strip()
            if len(texto) < 5:
                return self.json({"erro": "Escreva o testemunho."}, 400)
            status = classificar(texto, "testemunho")
            if status == "rejeitado":
                return self.json({"erro": "Este testemunho não foi aceito pelo filtro de conteúdo cristão."}, 400)
            DB["testemunhos"].append({"id": secrets.token_hex(6), "pessoa": pessoa["id"],
                                      "data": d.get("data", ""), "texto": texto, "status": status})
            salvar(DB)
            return self.json({"ok": True})
        if p == "/api/admin/acao":
            d = self.corpo()
            if d.get("token") != os.environ.get("ADMIN", "admin"):
                return self.json({"erro": "Não autorizado."}, 401)
            tipo, ident, op = d.get("tipo"), d.get("id"), d.get("operacao")
            if tipo not in DB or op not in ("aprovar", "rejeitar", "excluir"):
                return self.json({"erro": "Ação inválida."}, 400)
            item = next((x for x in DB[tipo] if x["id"] == ident), None)
            if not item:
                return self.json({"erro": "Item não encontrado."}, 404)
            if op == "excluir":
                DB[tipo].remove(item)
            else:
                item["status"] = "aprovado" if op == "aprovar" else "rejeitado"
            salvar(DB)
            return self.json({"ok": True})
        return self.json({"erro": "Não encontrado."}, 404)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "7860"))
    print("Site no ar na porta", port, flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
