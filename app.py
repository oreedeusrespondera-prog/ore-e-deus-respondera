# -*- coding: utf-8 -*-
"""Ore e Deus Responderá — site publicável (Python puro, sem dependências)."""
import json
import os
import re
import secrets
import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "store.json")
STATIC = os.path.join(BASE, "static")

NOTICE = ("Aviso: Esta é uma corrente de oração — um ora pelo outro. "
          "Você receberá um outro pedido para também participar.")

VERSOS = [
    {"ref": "Tiago 5:16", "texto": "Orai uns pelos outros, para que sejais curados. A oração eficaz do justo pode muito em seus efeitos."},
    {"ref": "2 Coríntios 1:11", "texto": "com a ajuda das vossas orações por nós, para que, por muitos, sejam dadas graças a Deus por nós."},
    {"ref": "Mateus 18:19", "texto": "Se dois de vós concordarem na terra acerca de qualquer coisa que pedirem, isso lhes será feito por meu Pai que está nos céus."},
]

REJEITAR = ["matar", "mal a", "feiti", "blasf", "porn", "suicid", "crime", "vingan"]
REVISAR = ["depress", "luto", "divorc", "depend", "droga", "cancer", "hospital"]


def carregar():
    if os.path.exists(DATA):
        with open(DATA, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"pessoas": [], "pedidos": [], "entregas": [], "testemunhos": []}


def salvar(d):
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    with open(DATA + ".tmp", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    os.replace(DATA + ".tmp", DATA)


DB = carregar()


def filtro(texto):
    t = texto.lower()
    if any(p in t for p in REJEITAR):
        return "rejeitado"
    if any(p in t for p in REVISAR):
        return "revisar"
    return "aprovado"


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
        if r["status"] == "aprovado" and r["autor"] != pessoa_id and not ja_entregue(r["id"], pessoa_id):
            return r
    return None


def semana():
    iso = datetime.date.today().isocalendar()
    return "%d-W%02d" % (iso.year, iso.week)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def html(self, nome):
        p = os.path.join(STATIC, nome)
        if not os.path.exists(p):
            return self.send_error(404)
        with open(p, "rb") as f:
            b = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8" if nome.endswith(".html") else "text/css; charset=utf-8" if nome.endswith(".css") else "application/javascript; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def corpo(self):
        n = int(self.headers.get("Content-Length", "0"))
        return json.loads(self.rfile.read(n).decode()) if n else {}

    def do_GET(self):
        u = urlparse(self.path)
        p, q = u.path, parse_qs(u.query)
        if p in ("/", "/index.html"):
            return self.html("index.html")
        if p == "/style.css":
            return self.html("style.css")
        if p == "/app.js":
            return self.html("app.js")
        if p == "/api/config":
            return self.json({"notice": NOTICE, "versos": VERSOS})
        if p == "/api/testimonies":
            itens = [{"nome": (next((x for x in DB["pessoas"] if x["id"] == t["pessoa"]), {})).get("nome", ""),
                      "data": t["data"], "texto": t["texto"]}
                     for t in DB["testemunhos"] if t["status"] == "aprovado"]
            return self.json({"itens": itens})
        if p == "/api/me":
            token = (q.get("token") or [""])[0]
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
                if r and r["status"] == "aprovado":
                    recebidos.append({"texto": r["texto"], "autor": r["nome"], "data": e["data"], "versos": r["versos"]})
            return self.json({"nome": pessoa["nome"], "recebidos": recebidos})
        if p == "/api/admin":
            if (q.get("token") or [""])[0] != os.environ.get("ADMIN", "admin"):
                return self.json({"erro": "Não autorizado."}, 401)
            return self.json(DB)
        return self.json({"erro": "Não encontrado."}, 404)

    def do_POST(self):
        p = urlparse(self.path).path
        if p == "/api/pedido":
            d = self.corpo()
            nome, email, zap, texto = [(d.get(k) or "").strip() for k in ("nome", "email", "whatsapp", "texto")]
            if not nome or not email or not zap or len(texto) < 5 or not d.get("consent"):
                return self.json({"erro": "Preencha todos os campos."}, 400)
            status = filtro(texto)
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
                if status == "aprovado":
                    for outro in DB["pessoas"]:
                        if outro["id"] != pessoa["id"]:
                            entregar(pedido["id"], outro["id"], "site")
            proximo = escolher_pedido(pessoa["id"])
            if proximo:
                entregar(proximo["id"], pessoa["id"], "site")
            salvar(DB)
            return self.json({"status": status, "token": pessoa["token"],
                              "pedido": {"texto": proximo["texto"], "autor": proximo["nome"], "versos": proximo["versos"]} if proximo else None,
                              "notice": NOTICE})
        if p == "/api/testemunho":
            d = self.corpo()
            pessoa = next((x for x in DB["pessoas"] if x["token"] == d.get("token")), None)
            if not pessoa:
                return self.json({"erro": "Link inválido."}, 401)
            texto = (d.get("texto") or "").strip()
            if len(texto) < 5:
                return self.json({"erro": "Escreva o testemunho."}, 400)
            DB["testemunhos"].append({"id": secrets.token_hex(6), "pessoa": pessoa["id"],
                                      "data": d.get("data", ""), "texto": texto,
                                      "status": filtro(texto)})
            salvar(DB)
            return self.json({"ok": True})
        return self.json({"erro": "Não encontrado."}, 404)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "7860"))
    print("Site no ar na porta", port, flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
