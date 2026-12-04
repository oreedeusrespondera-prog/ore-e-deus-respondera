# -*- coding: utf-8 -*-
"""Ore e Deus Responderá — site publicável (Python puro, sem dependências)."""
import json
import os
import re
import unicodedata
import random
import base64
import secrets
import datetime
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, quote_plus
from pywebpush import webpush, WebPushException

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "store.json")
STATIC = os.path.join(BASE, "static")
ADMIN_PATH = "/painel-b6b52a5e580fff75092d"

GH_TOKEN = os.environ.get("DATA_TOKEN", "")
GH_REPO = os.environ.get("DATA_REPO", "oreedeusrespondera-prog/ore-e-deus-respondera-dados")
GH_PATH = "store.json"
LOCK = threading.RLock()
SHA = [None]
GEMINI_KEY = os.environ.get("GEMINI_KEY", "")
# E-mail para o link de acesso ao testemunho (SMTP).
EMAIL_HOST = os.environ.get("EMAIL_HOST", "")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "465"))
EMAIL_USER = os.environ.get("EMAIL_USER", "")
EMAIL_PASS = os.environ.get("EMAIL_PASS", "")
EMAIL_FROM = os.environ.get("EMAIL_FROM", "") or EMAIL_USER
ULTIMO_ERRO_EMAIL = [""]
# Brevo envia por HTTPS (o Render bloqueia SMTP). Chave em BREVO_KEY.
BREVO_KEY = os.environ.get("BREVO_KEY", "")
# WhatsApp Cloud API (Meta).
WA_TOKEN = os.environ.get("WA_TOKEN", "")
WA_PHONE_ID = os.environ.get("WA_PHONE_ID", "")
WA_VERSION = os.environ.get("WA_VERSION", "v21.0")
WA_TEMPLATE = os.environ.get("WA_TEMPLATE", "")
WA_VERIFY = os.environ.get("WA_VERIFY", "ore-wa-verify-330216")
CRON_SECRET = os.environ.get("CRON_SECRET", "")
# Notificações no dispositivo (Web Push) — gratuitas, sem app nem telefone.
VAPID_PUBLIC_KEY = os.environ.get("VAPID_PUBLIC_KEY", "")
VAPID_PRIVATE_KEY = os.environ.get("VAPID_PRIVATE_KEY", "")
VAPID_SUBJECT = os.environ.get("VAPID_SUBJECT", "mailto:oreedeusrespondera@gmail.com")
# Leitura bíblica diária: API gratuita bible-api.com (sem chave, CORS liberado).
TRADUCOES_BIBLIA = {"pt": ("bpm", "Bíblia Portuguesa Mundial"),
                    "en": ("bsb", "Berean Standard Bible"),
                    "es": ("vbl", "Versión Biblia Libre · CC BY-SA 4.0")}
BOOK_IDS = {
    "Genesis":"GEN","Exodus":"EXO","Leviticus":"LEV","Numbers":"NUM","Deuteronomy":"DEU",
    "Joshua":"JOS","Judges":"JDG","Ruth":"RUT","1 Samuel":"1SA","2 Samuel":"2SA",
    "1 Kings":"1KI","2 Kings":"2KI","1 Chronicles":"1CH","2 Chronicles":"2CH",
    "Ezra":"EZR","Nehemiah":"NEH","Esther":"EST","Job":"JOB","Psalms":"PSA",
    "Proverbs":"PRO","Ecclesiastes":"ECC","Song of Solomon":"SNG","Isaiah":"ISA",
    "Jeremiah":"JER","Lamentations":"LAM","Ezekiel":"EZK","Daniel":"DAN","Hosea":"HOS",
    "Joel":"JOL","Amos":"AMO","Obadiah":"OBA","Jonah":"JON","Micah":"MIC","Nahum":"NAM",
    "Habakkuk":"HAB","Zephaniah":"ZEP","Haggai":"HAG","Zechariah":"ZEC","Malachi":"MAL",
    "Matthew":"MAT","Mark":"MRK","Luke":"LUK","John":"JHN","Acts":"ACT","Romans":"ROM",
    "1 Corinthians":"1CO","2 Corinthians":"2CO","Galatians":"GAL","Ephesians":"EPH",
    "Philippians":"PHP","Colossians":"COL","1 Thessalonians":"1TH","2 Thessalonians":"2TH",
    "1 Timothy":"1TI","2 Timothy":"2TI","Titus":"TIT","Philemon":"PHM","Hebrews":"HEB",
    "James":"JAS","1 Peter":"1PE","2 Peter":"2PE","1 John":"1JN","2 John":"2JN",
    "3 John":"3JN","Jude":"JUD","Revelation":"REV",
}
BIBLIA_CACHE = {}
try:
    with open(os.path.join(STATIC, "plano.json"), "r", encoding="utf-8") as _f:
        PLANO_BIBLIA = json.load(_f)
except Exception:
    PLANO_BIBLIA = []

NOTICE = "Aviso: seu e-mail e WhatsApp nunca são divulgados. Apenas seu primeiro nome aparece para quem ora."

VERSOS = [
    {"ref": "Tiago 5:16", "texto": "Orai uns pelos outros, para que sejais curados. A oração eficaz do justo pode muito em seus efeitos."},
    {"ref": "2 Coríntios 1:11", "texto": "com a ajuda das vossas orações por nós, para que, por muitos, sejam dadas graças a Deus por nós."},
    {"ref": "Mateus 18:19", "texto": "Se dois de vós concordarem na terra acerca de qualquer coisa que pedirem, isso lhes será feito por meu Pai que está nos céus."},
]

CONVERSAO = {
    "pt": "Ore por {nome}, para que o Senhor tenha misericórdia e o conduza a um encontro real com Jesus Cristo. Amém.",
    "en": "Pray for {name}, that the Lord may have mercy and lead them to a real encounter with Jesus Christ. Amen.",
    "es": "Ora por {nombre}, para que el Señor tenga misericordia y lo lleve a un encuentro real con Jesucristo. Amén.",
}
AUTOR_GERAL = {"pt": "Pedido geral", "en": "General request", "es": "Petición general"}
# Formato de data de cada idioma (regex, exemplo, mensagem de erro).
FORMATOS_DATA = {
    "pt": (r"\d{2}-\d{2}-\d{4}", "dd-mm-aaaa", "Use a data no formato dd-mm-aaaa."),
    "en": (r"\d{2}/\d{2}/\d{4}", "mm/dd/yyyy", "Use the date format mm/dd/yyyy."),
    "es": (r"\d{2}/\d{2}/\d{4}", "dd/mm/aaaa", "Usa la fecha en formato dd/mm/aaaa."),
}
SITE_URL = os.environ.get("SITE_URL", "https://ore-e-deus-respondera-d0er.onrender.com")
WA_MENSAGENS = {
    "pt": "Seu pedido foi recebido. Para orar por alguém ou contar seu testemunho: {link}",
    "en": "Your request was received. To pray for someone or share your testimony: {link}",
    "es": "Tu petición fue recibida. Para orar por alguien o contar tu testimonio: {link}",
}
WA_LEMBRETE = {
    "pt": ("Um lembrete carinhoso da corrente: alguém confiou um pedido e está esperando uma oração. "
           "Se quiser, ore por essa pessoa e marque no site que você orou. "
           "Se sentir no coração, você também pode orar por mais alguém. "
           "Sua participação é sempre voluntária. {link}"),
    "en": ("A gentle reminder from the prayer chain: someone trusted a request and is waiting for a prayer. "
           "If you wish, pray for that person and mark it on the site. "
           "If you feel led, you may also pray for someone else. "
           "Your participation is always voluntary. {link}"),
    "es": ("Un recordatorio cariñoso de la cadena: alguien confió una petición y espera una oración. "
           "Si quieres, ora por esa persona y marca en el sitio que oraste. "
           "Si sientes en el corazón, también puedes orar por alguien más. "
           "Tu participación es siempre voluntaria. {link}"),
}
# Notificações no dispositivo: apenas lembranças do que foi confiado à pessoa
# e da caixa "Orei" — nunca cobrança, nunca obrigação de orar.
PUSH_PEDIDO = {
    "pt": ("Um pedido foi confiado à corrente. Se quiser, ore quando puder e "
           "marque a caixa \"Orei\" no pedido correspondente. Sem obrigação."),
    "en": ("A request was entrusted to the chain. If you wish, pray when you can "
           "and mark \"I prayed\" on the corresponding request. No obligation."),
    "es": ("Una petición fue confiada a la cadena. Si quieres, ora cuando puedas "
           "y marca la casilla \"Oré\" en la petición correspondiente. Sin obligación."),
}
PUSH_LEMBRETE = {
    "pt": ("Você tem um pedido esperando. Se já orou, marque a caixa \"Orei\". "
           "Se ainda não orou, tudo bem — pode orar quando quiser."),
    "en": ("You have a request waiting. If you already prayed, mark \"I prayed\". "
           "If not, that's fine — pray whenever you feel ready."),
    "es": ("Tienes una petición esperando. Si ya oraste, marca la casilla \"Oré\". "
           "Si aún no, está bien — ora cuando quieras."),
}
PUSH_TITULO_PEDIDO = {"pt": "Pedido para oração", "en": "Prayer request", "es": "Petición de oración"}
PUSH_TITULO_LEMBRETE = {"pt": "Lembrete carinhoso", "en": "Gentle reminder", "es": "Recordatorio cariñoso"}
PUSH_TITULO_BIBLICA = {"pt": "Palavra de Cristo para hoje", "en": "A word from Christ today", "es": "Palabra de Cristo para hoy"}
MENSAGENS_BIBLICAS = [
    {"pt": "O Senhor é o meu pastor; nada me faltará. — Salmo 23:1",
     "en": "The Lord is my shepherd; I shall not want. — Psalm 23:1",
     "es": "El Señor es mi pastor; nada me falta. — Salmo 23:1"},
    {"pt": "Tudo posso naquele que me fortalece. — Filipenses 4:13",
     "en": "I can do all things through Christ who strengthens me. — Philippians 4:13",
     "es": "Todo lo puedo en Cristo que me fortalece. — Filipenses 4:13"},
    {"pt": "Não temas, porque eu sou contigo; não te assombres, porque eu sou o teu Deus. — Isaías 41:10",
     "en": "Do not fear, for I am with you; do not be dismayed, for I am your God. — Isaiah 41:10",
     "es": "No temas, porque yo estoy contigo; no desmayes, porque yo soy tu Dios. — Isaías 41:10"},
    {"pt": "Entregai toda a vossa ansiedade a Deus, porque ele cuida de vós. — 1 Pedro 5:7",
     "en": "Cast all your anxiety on Him, because He cares for you. — 1 Peter 5:7",
     "es": "Echen toda su ansiedad en Él, porque Él cuida de ustedes. — 1 Pedro 5:7"},
    {"pt": "O Senhor é bom, um refúgio em tempo de angústia. — Naum 1:7",
     "en": "The Lord is good, a refuge in times of trouble. — Nahum 1:7",
     "es": "El Señor es bueno, un refugio en tiempo de angustia. — Nahúm 1:7"},
    {"pt": "Deus é amor, e quem permanece no amor permanece em Deus. — 1 João 4:16",
     "en": "God is love, and whoever abides in love abides in God. — 1 John 4:16",
     "es": "Dios es amor, y quien permanece en el amor permanece en Dios. — 1 Juan 4:16"},
    {"pt": "A oração eficaz do justo pode muito em seus efeitos. — Tiago 5:16",
     "en": "The effective prayer of a righteous person can accomplish much. — James 5:16",
     "es": "La oración eficaz del justo puede mucho. — Santiago 5:16"},
    {"pt": "Bem-aventurados os misericordiosos, porque alcançarão misericórdia. — Mateus 5:7",
     "en": "Blessed are the merciful, for they shall obtain mercy. — Matthew 5:7",
     "es": "Bienaventurados los misericordiosos, porque alcanzarán misericordia. — Mateo 5:7"},
    {"pt": "A palavra de Deus é viva e eficaz e mais penetrante que qualquer espada. — Hebreus 4:12",
     "en": "The word of God is living and active, sharper than any two-edged sword. — Hebrews 4:12",
     "es": "La palabra de Dios es viva y eficaz, y más cortante que cualquier espada. — Hebreos 4:12"},
    {"pt": "O Senhor guarda todos os que o amam. — Salmo 145:20",
     "en": "The Lord preserves all who love Him. — Psalm 145:20",
     "es": "El Señor guarda a todos los que le aman. — Salmo 145:20"},
    {"pt": "A graça do nosso Senhor Jesus Cristo esteja com todos. Amém. — 1 Coríntios 16:23-24",
     "en": "The grace of our Lord Jesus Christ be with you all. Amen. — 1 Corinthians 16:23-24",
     "es": "La gracia de nuestro Señor Jesucristo esté con todos. Amén. — 1 Corintios 16:23-24"},
]
EMAIL_TITULO = {
    "pt": "Seu acesso à corrente de oração",
    "en": "Your access to the prayer chain",
    "es": "Tu acceso a la cadena de oración",
}
ERRO_LINK_RECENTE = {
    "pt": "Você já recebeu um link há pouco. Aguarde um minuto ou confira sua caixa de entrada e o spam.",
    "en": "You already received a link. Wait a minute or check your inbox and spam.",
    "es": "Ya recibiste un enlace. Espera un minuto o revisa tu correo y la carpeta de spam.",
}
EMAIL_CORPO = {
    "pt": "Seu pedido foi recebido.\n\nPara orar por alguém ou contar o seu testemunho, acesse seu link privado:\n{link}\n\nNão precisa de senha. Guarde este e-mail ou solicite outro a qualquer momento no site.\n\nOre e Deus Responderá",
    "en": "Your request was received.\n\nTo pray for someone or share your testimony, use your private link:\n{link}\n\nNo password needed. You can request another link on the site at any time.\n\nPray and God Will Answer",
    "es": "Tu petición fue recibida.\n\nPara orar por alguien o contar tu testimonio, usa tu enlace privado:\n{link}\n\nSin contraseña. Puedes pedir otro enlace en el sitio cuando quieras.\n\nOra y Dios Responderá",
}


EMAIL_ASSUNTO_ORACAO = {
    "pt": "Alguém está orando por você",
    "en": "Someone is praying for you",
    "es": "Alguien está orando por ti",
}
EMAIL_ORACAO = {
    "pt": "{nome} está orando por você.\n\nEsta é uma corrente de oração: sem vínculo, mas com caridade.\n\nOre e Deus Responderá",
    "en": "{nome} is praying for you.\n\nThis is a prayer chain: no bond, but with charity.\n\nPray and God Will Answer",
    "es": "{nome} está orando por ti.\n\nEsta es una cadena de oración: sin vínculo, pero con caridad.\n\nOra y Dios Responderá",
}


def enviar_email(destinatario, assunto, corpo):
    """Envia o link privado por e-mail. Brevo (HTTPS) ou SMTP como fallback."""
    if not destinatario:
        return False
    if BREVO_KEY and EMAIL_FROM:
        try:
            import html as html_lib
            payload = {
                "sender": {"name": "Ore e Deus Responderá", "email": EMAIL_FROM},
                "to": [{"email": destinatario}],
                "subject": assunto,
                "htmlContent": "<pre style='font-family:Arial,sans-serif;font-size:15px'>" +
                               html_lib.escape(corpo) + "</pre>",
            }
            req = urllib.request.Request(
                "https://api.brevo.com/v3/smtp/email",
                data=json.dumps(payload).encode(),
                headers={"api-key": BREVO_KEY, "Content-Type": "application/json"},
                method="POST")
            with urllib.request.urlopen(req, timeout=20) as r:
                json.load(r)
            return True
        except Exception as e:
            ULTIMO_ERRO_EMAIL[0] = str(e)[:300]
            print("E-mail Brevo não enviado:", str(e)[:200], flush=True)
            return False
    if not (EMAIL_HOST and EMAIL_USER and EMAIL_PASS):
        return False
    try:
        import smtplib
        from email.mime.text import MIMEText
        msg = MIMEText(corpo, "plain", "utf-8")
        msg["Subject"] = assunto
        msg["From"] = EMAIL_FROM
        msg["To"] = destinatario
        if EMAIL_PORT == 465:
            smtp = smtplib.SMTP_SSL(EMAIL_HOST, EMAIL_PORT, timeout=20)
        else:
            smtp = smtplib.SMTP(EMAIL_HOST, EMAIL_PORT, timeout=20)
            smtp.starttls()
        with smtp:
            smtp.login(EMAIL_USER, EMAIL_PASS)
            smtp.send_message(msg)
        return True
    except Exception as e:
        ULTIMO_ERRO_EMAIL[0] = str(e)[:300]
        print("E-mail não enviado:", str(e)[:200], flush=True)
        return False

# 24 orações gerais: entregues a quem não encontra ainda o pedido de outra pessoa.
ORACOES_GERAIS = [
    ("Ore pela paz no coração de cada pessoa, para que encontre descanso em Cristo.",
     "Pray for peace in every heart, that each one may find rest in Christ.",
     "Ora por la paz en cada corazón, para que encuentre descanso en Cristo."),
    ("Ore pela saúde dos doentes, para que o Senhor lhes conceda cura e conforto.",
     "Pray for the sick, that the Lord grant them healing and comfort.",
     "Ora por los enfermos, para que el Señor les conceda sanidad y consuelo."),
    ("Ore pelas famílias, para que vivam em amor, perdão e união.",
     "Pray for families, that they live in love, forgiveness and unity.",
     "Ora por las familias, para que vivan en amor, perdón y unidad."),
    ("Ore pelas crianças, para que cresçam no conhecimento e no temor do Senhor.",
     "Pray for children, that they grow in the knowledge and fear of the Lord.",
     "Ora por los niños, para que crezcan en el conocimiento y temor del Señor."),
    ("Ore por todas as pessoas que ainda não conhecem a Jesus Cristo.",
     "Pray for all who do not yet know Jesus Christ.",
     "Ora por todos los que todavía no conocen a Jesucristo."),
    ("Ore pela igreja, para que seja fiel, santa e cheia de misericórdia.",
     "Pray for the church, that it be faithful, holy and full of mercy.",
     "Ora por la iglesia, para que sea fiel, santa y llena de misericordia."),
    ("Ore pelos pastores e líderes espirituais, para que tenham sabedoria e integridade.",
     "Pray for pastors and spiritual leaders, that they have wisdom and integrity.",
     "Ora por los pastores y líderes espirituales, para que tengan sabiduría e integridad."),
    ("Ore pelas pessoas desempregadas, para que encontrem trabalho digno e esperança.",
     "Pray for the unemployed, that they find dignified work and hope.",
     "Ora por los desempleados, para que encuentren trabajo digno y esperanza."),
    ("Ore pelas pessoas que sofrem de ansiedade e tristeza, para que sintam a presença de Deus.",
     "Pray for those suffering from anxiety and sadness, that they feel God's presence.",
     "Ora por quienes sufren ansiedad y tristeza, para que sientan la presencia de Dios."),
    ("Ore pelos casamentos, para que sejam fortalecidos no amor e na fidelidade.",
     "Pray for marriages, that they be strengthened in love and faithfulness.",
     "Ora por los matrimonios, para que sean fortalecidos en el amor y la fidelidad."),
    ("Ore pelos jovens, para que escolham o bem e permaneçam firmes na fé.",
     "Pray for young people, that they choose what is good and stand firm in faith.",
     "Ora por los jóvenes, para que elijan lo bueno y permanezcan firmes en la fe."),
    ("Ore pelos idosos, para que tenham saúde, paz e companhia.",
     "Pray for the elderly, that they have health, peace and companionship.",
     "Ora por los ancianos, para que tengan salud, paz y compañía."),
    ("Ore pelas pessoas presas, para que encontrem arrependimento e renovação.",
     "Pray for those in prison, that they find repentance and renewal.",
     "Ora por los presos, para que encuentren arrepentimiento y renovación."),
    ("Ore por todas as pessoas que viajam, para que cheguem em segurança.",
     "Pray for all who travel, that they arrive safely.",
     "Ora por todos los que viajan, para que lleguen seguros."),
    ("Ore pelos estudantes, para que tenham sabedoria, foco e serenidade.",
     "Pray for students, that they have wisdom, focus and serenity.",
     "Ora por los estudiantes, para que tengan sabiduría, enfoque y serenidad."),
    ("Ore pelos médicos e profissionais de saúde, para que sejam instrumentos de cura.",
     "Pray for doctors and health professionals, that they be instruments of healing.",
     "Ora por los médicos y profesionales de salud, para que sean instrumentos de sanación."),
    ("Ore pelas pessoas que cuidam de outras, para que não desanimem e sejam fortalecidas.",
     "Pray for caregivers, that they do not lose heart and be strengthened.",
     "Ora por quienes cuidan de otros, para que no desmayen y sean fortalecidos."),
    ("Ore pelos governantes, para que busquem a justiça e a paz.",
     "Pray for rulers, that they seek justice and peace.",
     "Ora por los gobernantes, para que busquen la justicia y la paz."),
    ("Ore pelos missionários e pela expansão do evangelho em toda a terra.",
     "Pray for missionaries and the spread of the gospel throughout the earth.",
     "Ora por los misioneros y la expansión del evangelio en toda la tierra."),
    ("Ore pelas pessoas em luto, para que encontrem consolo no Deus de toda consolação.",
     "Pray for those who mourn, that they find comfort in the God of all comfort.",
     "Ora por los que están de luto, para que encuentren consuelo en el Dios de todo consuelo."),
    ("Ore por quem é perseguido por causa da fé, para que permaneça firme e sem medo.",
     "Pray for those persecuted for their faith, that they remain firm and fearless.",
     "Ora por quienes son perseguidos por causa de la fe, para que permanezcan firmes."),
    ("Ore pelos pobres e necessitados, para que tenham alimento, abrigo e esperança.",
     "Pray for the poor and needy, that they have food, shelter and hope.",
     "Ora por los pobres y necesitados, para que tengan alimento, refugio y esperanza."),
    ("Ore pela unidade de todos os cristãos, para que sejam um em Cristo.",
     "Pray for the unity of all Christians, that they be one in Christ.",
     "Ora por la unidad de todos los cristianos, para que sean uno en Cristo."),
    ("Ore por um avivamento espiritual, para que o Espírito Santo renove a terra.",
     "Pray for spiritual revival, that the Holy Spirit renew the earth.",
     "Ora por un avivamiento espiritual, para que el Espíritu Santo renueve la tierra."),
]

CRISTAOS = [
    "deus", "jesus", "cristo", "orar", "oracao", "oração", "oramos", "orando",
    "ore", "oremos", "orai", "ora", "amen", "amém", "biblia", "bíblia",
    "evangelho", "igreja", "espirito", "espírito", "graca", "graça", "senhor", "fe", "salmo",
    "batismo", "batizado", "convers", "cristao", "cristão", "louvado", "gloria", "glória",
    "obrigado", "parabens", "parabéns", "milagre", "curado", "curada", "resposta",
]
CONTRARIOS_FORTES = [
    "alá", "islam", "islamismo", "maomé", "maome", "buda", "budista", "hindu", "xamanismo",
    "espiritismo", "kardec", "umbanda", "candomblé", "candomble", "macumba", "reiki",
    "horóscopo", "horoscopo", "astrologia", "tarot", "cartomante", "bruxaria", "bruxo",
    "feitico", "feitiço", "feiti", "magia negra", "satanás", "satanas", "lucifer",
    "deus não existe", "deus nao existe", "jesus é mentira", "jesus e mentira",
    "bíblia é falsa", "biblia e falsa", "odeio deus", "amaldiçoo", "amaldicoo",
    "porn", "orgasmo", "incesto", "matar", "assassinar", "suicid", "automutila",
    "vingan", "tráfico", "trafico", "roubo", "golpe", "droga",
    "universo", "lei da atração", "lei da atracao", "energia", "chakra",
    "carma", "karma", "reencarnação", "reencarnacao", "meditação", "meditacao",
    "tora", "torah", "talmude", "talmud", "judaismo", "judaísmo",
]
CONTRARIOS_CONTEXTUAIS = ["diabo", "tentação", "tentacao", "sexo"]

# Palavrões e ofensas: nunca aprovados (pedido -> convertido; testemunho -> bloqueado).
OFENSAS = [
    "merda", "bosta", "caralho", "foda", "foda-se", "foder", "fode", "fodelhe",
    "cu", "cuzão", "cuzao", "babaca", "idiota", "ídiota", "imbecil", "estupido",
    "estúpido", "cretino", "trouxa", "otario", "ótario", "canalha", "safado",
    "vagabundo", "puta", "putaria", "filho da puta", "vai se foder", "pica",
    "piroca", "caceta", "boceta", "xana", "viado", "bicha", "lixo", "escória",
    "escoria", "imundo", "nojento", "podre", "infeliz", "burro", "analfabeto",
]
CONTRARIOS_FORTES = CONTRARIOS_FORTES + OFENSAS


def normalizar(s):
    """Remove acentos e caixa: 'Ídiota' e 'idiota' viram a mesma coisa."""
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower())
                   if not unicodedata.combining(c))


def contem_termos(texto_norm, termos):
    """Busca com limite de palavra nos termos curtos para evitar falsos positivos."""
    achados = []
    for termo in termos:
        alvo = normalizar(termo)
        if not alvo:
            continue
        if len(alvo) <= 4 and " " not in alvo:
            if re.search(r"\b" + re.escape(alvo) + r"\b", texto_norm):
                achados.append(termo)
        elif alvo in texto_norm:
            achados.append(termo)
    return achados


def gh_headers():
    return {"Authorization": "Bearer " + GH_TOKEN, "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json"}


def gh_get():
    url = "https://api.github.com/repos/%s/contents/%s" % (GH_REPO, GH_PATH)
    with urllib.request.urlopen(urllib.request.Request(url, headers=gh_headers()), timeout=25) as r:
        d = json.load(r)
    return base64.b64decode(d["content"]).decode("utf-8"), d["sha"]


def gh_put(conteudo, sha):
    url = "https://api.github.com/repos/%s/contents/%s" % (GH_REPO, GH_PATH)
    corpo = json.dumps({"message": "Atualizar dados da corrente",
                        "content": base64.b64encode(conteudo.encode("utf-8")).decode(),
                        "sha": sha}).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=corpo, headers=gh_headers(), method="PUT"), timeout=25) as r:
        return json.load(r)


def carregar():
    vazio = {"pessoas": [], "pedidos": [], "entregas": [], "testemunhos": [], "oracoes_confirmadas": []}
    if GH_TOKEN:
        try:
            texto, sha = gh_get()
            SHA[0] = sha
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
            except Exception as e:
                print("Falha ao salvar no GitHub:", e, flush=True)


DB = carregar()
DB.setdefault("oracoes_confirmadas", [])
DB.setdefault("wa_eventos", [])
DB.setdefault("push", [])
DB.setdefault("mensagens", [])


def semear_oracoes():
    """Garante que as 24 orações gerais estejam sempre disponíveis."""
    existentes = {p.get("id") for p in DB["pedidos"]}
    for i, (pt, en, es) in enumerate(ORACOES_GERAIS, 1):
        ident = "geral-%02d" % i
        if ident in existentes:
            continue
        DB["pedidos"].append({
            "id": ident, "autor": ident, "nome": "Pedido geral", "texto": pt,
            "texto_i18n": {"pt": pt, "en": en, "es": es},
            "status": "aprovado", "geral": True, "versos": VERSOS,
        })
    salvar(DB)


semear_oracoes()


def filtro_ia(texto, tipo):
    if not GEMINI_KEY:
        return None
    regra = ("Se for pedido de oração cristão, responda APROVADO. Se o texto ou a pessoa "
             "estiver fora dos padrões cristãos, responda CONVERTIDO para pedidos e REJEITADO "
             "para testemunhos. Responda apenas uma palavra.") if tipo == "pedido" else (
             "Se for testemunho cristão, responda APROVADO; se não for, REJEITADO. "
             "Responda apenas uma palavra.")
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
    t = normalizar(texto)
    n_cr = len(contem_termos(t, CRISTAOS))
    fortes = contem_termos(t, CONTRARIOS_FORTES)
    contextuais = contem_termos(t, CONTRARIOS_CONTEXTUAIS)
    if tipo == "testemunho":
        # Fora dos padrões bíblicos: não publicado.
        if fortes or contextuais or not n_cr:
            return "rejeitado"
        return "aprovado"
    # Pedidos: o que não bate com o padrão vira oração pela conversão da pessoa.
    # Termos como "diabo" não bastam sozinhos se há contexto cristão ("ore... em Cristo").
    if fortes or (contextuais and not n_cr) or not n_cr:
        return "convertido"
    return "aprovado"


def traduzir(texto, origem, destino):
    """Traduz o pedido para o idioma de quem vai orar. Se falhar, devolve o original."""
    if origem == destino:
        return texto
    try:
        import urllib.parse
        q = urllib.parse.urlencode({"client": "gtx", "sl": origem, "tl": destino,
                                    "dt": "t", "q": texto})
        req = urllib.request.Request("https://translate.googleapis.com/translate_a/single?" + q,
                                     headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=12) as r:
            d = json.load(r)
        return "".join(bloco[0] for bloco in d[0]) or texto
    except Exception as e:
        print("Tradução indisponível:", e, flush=True)
        return texto


def enviar_whatsapp(telefone, mensagem, lang="pt"):
    """Envia aviso pelo WhatsApp Cloud API da Meta. Silencioso se não configurado."""
    if not (WA_TOKEN and WA_PHONE_ID and telefone):
        return False
    numero = re.sub(r"\D", "", telefone)
    if not numero:
        return False
    corpo = {"messaging_product": "whatsapp", "to": numero, "type": "text",
             "text": {"body": mensagem[:4000]}}
    if WA_TEMPLATE:
        corpo = {"messaging_product": "whatsapp", "to": numero, "type": "template",
                 "template": {"name": WA_TEMPLATE,
                              "language": {"code": {"pt": "pt_BR", "en": "en_US", "es": "es_ES"}.get(lang, "pt_BR")},
                              "components": [{"type": "body", "parameters": [{"type": "text", "text": mensagem[:4000]}]}]}}
    try:
        req = urllib.request.Request(
            "https://graph.facebook.com/%s/%s/messages" % (WA_VERSION, WA_PHONE_ID),
            data=json.dumps(corpo).encode(),
            headers={"Authorization": "Bearer " + WA_TOKEN, "Content-Type": "application/json"},
            method="POST")
        with urllib.request.urlopen(req, timeout=20) as r:
            json.load(r)
        return True
    except Exception as e:
        print("WhatsApp não enviado:", str(e)[:200], flush=True)
        return False


def enviar_push(sub, titulo, corpo, url=None, tag="geral"):
    """Envia uma notificação ao navegador inscrito. Remove inscrições inválidas."""
    if not (VAPID_PUBLIC_KEY and VAPID_PRIVATE_KEY):
        return False
    dados = json.dumps({"title": titulo, "body": corpo, "tag": tag,
                        "icon": "/favicon-pt.png", "badge": "/favicon-pt.png",
                        "data": {"url": url or "/"}})
    try:
        webpush(
            subscription_info={"endpoint": sub["endpoint"],
                               "keys": {"p256dh": sub["p256dh"], "auth": sub["auth"]}},
            data=dados,
            vapid_private_key=VAPID_PRIVATE_KEY,
            vapid_claims={"sub": VAPID_SUBJECT},
            timeout=15,
            ttl=86400,
        )
        return True
    except WebPushException as e:
        print("Push não enviado:", str(e)[:200], flush=True)
        if e.response is not None and getattr(e.response, "status_code", 0) in (404, 410):
            DB["push"] = [x for x in DB["push"] if x["id"] != sub["id"]]
        return False
    except Exception as e:
        print("Push erro:", str(e)[:200], flush=True)
        return False


def push_para_pessoa(pessoa_id, titulo, corpo, url=None, tag="geral"):
    """Envia a mesma notificação a todos os dispositivos da pessoa (se houver)."""
    subs = [s for s in DB["push"] if s.get("pessoa") == pessoa_id]
    if not subs:
        return 0
    return sum(1 for s in subs if enviar_push(s, titulo, corpo, url, tag))


def push_biblica_diaria(hoje):
    """Uma palavra bíblica curta por dia para cada dispositivo inscrito."""
    enviados = 0
    for sub in DB["push"]:
        if sub.get("ultima_biblica") == hoje:
            continue
        lang = sub.get("lang", "pt")
        # escolha estável e variada: muda com o dia e com o dispositivo
        semente = int(sub["id"][:4], 16) if re.fullmatch(r"[0-9a-f]+", sub["id"][:4]) else 0
        mensagem = MENSAGENS_BIBLICAS[
            (datetime.date.today().toordinal() + semente % 7) % len(MENSAGENS_BIBLICAS)
        ].get(lang, MENSAGENS_BIBLICAS[0]["pt"])
        if enviar_push(sub, PUSH_TITULO_BIBLICA.get(lang, PUSH_TITULO_BIBLICA["pt"]), mensagem, "/", "biblica"):
            sub["ultima_biblica"] = hoje
            enviados += 1
    return enviados


def enviar_mensagem(msg):
    """Envia uma mensagem agendada por notificação e/ou WhatsApp."""
    texto = msg.get("texto", "").strip()
    if not texto:
        return {"push": 0, "zap": 0}
    pushes = 0
    if msg.get("canal") in ("push", "ambos"):
        for sub in DB["push"]:
            lang = sub.get("lang", "pt")
            if enviar_push(sub, PUSH_TITULO_BIBLICA.get(lang, PUSH_TITULO_BIBLICA["pt"]),
                           texto, "/", "mensagem"):
                pushes += 1
    zaps = 0
    if msg.get("canal") in ("zap", "ambos"):
        dest = msg.get("destinatarios") or []
        if isinstance(dest, str):
            dest = ["todos"] if dest.strip().lower() == "todos" else [dest]
        if "todos" in dest:
            numeros = [p.get("zap", "") for p in DB["pessoas"] if p.get("zap")]
        else:
            numeros = dest
        for numero in numeros:
            if enviar_whatsapp(numero, texto, msg.get("lang", "pt")):
                zaps += 1
    msg["status"] = "enviado"
    msg["enviado"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    msg["push_enviados"] = pushes
    msg["zap_enviados"] = zaps
    return {"push": pushes, "zap": zaps}


def texto_pedido(pedido, lang="pt", para_autor=False):
    i18n = pedido.get("texto_i18n") or {}
    if pedido.get("geral"):
        return i18n.get(lang, pedido.get("texto", ""))
    # Quem pediu sempre vê o texto original; quem ora vê a versão convertida.
    if pedido.get("status") == "convertido" and not para_autor:
        texto = CONVERSAO.get(lang, CONVERSAO["pt"])
        for marcador in ("{nome}", "{name}", "{nombre}"):
            texto = texto.replace(marcador, pedido.get("nome", ""))
        return texto
    return i18n.get(lang, pedido.get("texto", ""))


def primeiro_nome(nome):
    """Nunca expõe sobrenome: pega apenas a primeira palavra."""
    return (nome or "").strip().split()[0] if (nome or "").strip() else ""


def autor_pedido(pedido, lang="pt"):
    if pedido.get("geral"):
        return AUTOR_GERAL.get(lang, AUTOR_GERAL["pt"])
    return primeiro_nome(pedido.get("nome", ""))


def ja_entregue(pedido, pessoa):
    return any(e["pedido"] == pedido and e["pessoa"] == pessoa for e in DB["entregas"])


def entregar(pedido, pessoa, canal):
    if ja_entregue(pedido, pessoa):
        return
    DB["entregas"].append({"id": secrets.token_hex(6), "pedido": pedido, "pessoa": pessoa,
                           "canal": canal, "data": datetime.datetime.now(datetime.timezone.utc).isoformat()})


def escolher_pedido(pessoa_id):
    """Corrente um-a-um: primeiro pedidos de pessoas; só depois os gerais."""
    candidatos = [r for r in DB["pedidos"]
                  if r["status"] in ("aprovado", "convertido")
                  and r["autor"] != pessoa_id
                  and not ja_entregue(r["id"], pessoa_id)]
    reais = [r for r in candidatos if not r.get("geral")]
    # Corrente: cada pessoa recebe o pedido mais recente (da pessoa anterior).
    if reais:
        return reais[-1]
    return candidatos[0] if candidatos else None


def semana():
    iso = datetime.date.today().isocalendar()
    return "%d-W%02d" % (iso.year, iso.week)


def travado(fn):
    def wrapper(self, *args, **kwargs):
        with LOCK:
            return fn(self, *args, **kwargs)
    return wrapper


TIPOS_MIME = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
              ".js": "application/javascript; charset=utf-8", ".png": "image/png",
              ".ico": "image/x-icon", ".json": "application/manifest+json; charset=utf-8",
              ".mp3": "audio/mpeg"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def json(self, obj, code=200, headers=None):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        for chave, valor in (headers or {}).items():
            self.send_header(chave, valor)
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
        if p == "/entrar":
            # Link mágico: grava o acesso em cookie e volta ao endereço limpo.
            token = (q.get("token") or [""])[0]
            if not token or not any(x["token"] == token for x in DB["pessoas"]):
                return self.json({"erro": "Link inválido."}, 401)
            cookies = ["ore_token=%s; Max-Age=31536000; Path=/; SameSite=Lax" % token]
            aba = (q.get("aba") or [""])[0]
            if aba in ("testemunho", "orar", "pedir"):
                cookies.append("ore_aba=%s; Max-Age=120; Path=/; SameSite=Lax" % aba)
            self.send_response(302)
            self.send_header("Location", "/")
            for cookie in cookies:
                self.send_header("Set-Cookie", cookie)
            self.end_headers()
            return
        if p == "/api/whatsapp/webhook":
            # Verificação inicial do webhook pedida pela Meta.
            if (q.get("hub.verify_token") or [""])[0] == WA_VERIFY:
                desafio = (q.get("hub.challenge") or [""])[0]
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.end_headers()
                self.wfile.write(desafio.encode())
                return
            return self.json({"erro": "Token inválido."}, 403)
        if p == "/api/biblia/dia":
            lang = (q.get("lang") or ["pt"])[0]
            if lang not in TRADUCOES_BIBLIA:
                lang = "pt"
            dia = datetime.date.today().timetuple().tm_yday
            if dia > 365:
                dia = 365
            item = PLANO_BIBLIA[dia-1] if len(PLANO_BIBLIA) >= dia else {}
            chave = (dia, lang)
            texto, versao = BIBLIA_CACHE.get(chave, ("", TRADUCOES_BIBLIA[lang][1]))
            if not texto and item.get("capitulos"):
                trad, versao = TRADUCOES_BIBLIA[lang]
                pedacos = []
                for entrada in item["capitulos"]:
                    livro, cap = entrada.split(":", 1)
                    try:
                        url = "https://bible-api.com/data/%s/%s/%s" % (trad, livro, cap)
                        dados = json.load(urllib.request.urlopen(url, timeout=12))
                        pedacos.extend(v["text"].strip() for v in dados.get("verses", []))
                        import time as _t
                        _t.sleep(0.35)  # respeita o limite da API gratuita
                    except Exception as e:
                        print("Bíblia indisponível:", str(e)[:120], flush=True)
                        if not pedacos:
                            break
                texto = "\n".join(pedacos)
                BIBLIA_CACHE[chave] = (texto, versao)
            return self.json({
                "dia": dia, "lang": lang, "ref": item.get("ref", ""),
                "titulo": (item.get("titulo") or {}).get(lang, ""),
                "tema": (item.get("tema") or {}).get(lang, ""),
                "devocional": (item.get("devocional") or {}).get(lang, ""),
                "texto": texto, "versao": versao,
            })
        if p == "/api/mensagens/enviar":
            if not CRON_SECRET or (q.get("token") or [""])[0] != CRON_SECRET:
                return self.json({"erro": "Não autorizado."}, 401)
            agora = datetime.datetime.now(datetime.timezone.utc)
            enviadas = 0
            for msg in DB["mensagens"]:
                if msg.get("status") != "pendente" or not msg.get("agendado"):
                    continue
                try:
                    quando = datetime.datetime.fromisoformat(msg["agendado"])
                    if quando.tzinfo is None:
                        quando = quando.replace(tzinfo=datetime.timezone.utc)
                except Exception:
                    continue
                if quando <= agora:
                    enviar_mensagem(msg)
                    enviadas += 1
            salvar(DB)
            return self.json({"enviadas": enviadas})
        if p == "/api/push/chave":
            return self.json({"chave": VAPID_PUBLIC_KEY, "ativo": bool(VAPID_PUBLIC_KEY and VAPID_PRIVATE_KEY)})
        if p == "/robots.txt":
            return self.arquivo_base("robots.txt", "text/plain; charset=utf-8")
        if p == "/sitemap.xml":
            return self.arquivo_base("sitemap.xml", "application/xml; charset=utf-8")
        if p == ADMIN_PATH:
            return self.arquivo("admin.html", {"X-Robots-Tag": "noindex, nofollow"})
        PUBLICOS = ("/style.css", "/app.js", "/i18n.js", "/sw.js", "/manifest.json",
                    "/plano.json", "/ambiente.mp3",
                    "/faixa.png", "/faixa-pt.png", "/faixa-en.png", "/faixa-es.png",
                    "/logo-pt.png", "/logo-en.png", "/logo-es.png",
                    "/favicon-pt.png", "/favicon-en.png", "/favicon-es.png",
                    "/og-pt.png", "/og-en.png", "/og-es.png",
                    "/og-image.png", "/favicon.png", "/logo.png")
        if p in PUBLICOS:
            return self.arquivo(p[1:])
        if p in ("/sobre", "/contato", "/privacidade", "/termos"):
            return self.arquivo(p[1:] + ".html")
        if p == "/api/config":
            return self.json({"notice": NOTICE, "versos": VERSOS})
        if p == "/api/testimonies":
            itens = []
            for t in DB["testemunhos"]:
                if t["status"] != "aprovado":
                    continue
                pessoa = next((x for x in DB["pessoas"] if x["id"] == t["pessoa"]), {})
                itens.append({"nome": primeiro_nome(pessoa.get("nome", "")),
                              "data": t["data"], "texto": t["texto"]})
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
                    # Sem data: a data é apenas da pessoa que pediu, nunca de quem ora.
                    recebidos.append({"id": r["id"], "texto": texto_pedido(r, lang),
                                      "autor": autor_pedido(r, lang), "versos": r["versos"],
                                      "confirmado": any(c["pedido"] == r["id"] and c["pessoa"] == pessoa["id"]
                                                        for c in DB["oracoes_confirmadas"])})
            meus_pedidos = []
            for r in DB["pedidos"]:
                if r.get("geral") or r["autor"] != pessoa["id"]:
                    continue
                if r["status"] not in ("aprovado", "convertido", "revisar"):
                    continue
                meus_pedidos.append({
                    "id": r["id"], "texto": texto_pedido(r, lang, para_autor=True),
                    "data": (r.get("data") or "")[:10], "status": r["status"],
                    "tem_testemunho": any(t.get("pedido_id") == r["id"] for t in DB["testemunhos"]),
                })
            confirmacoes = []
            for c in DB["oracoes_confirmadas"]:
                pedido = next((x for x in DB["pedidos"] if x["id"] == c["pedido"]), None)
                if not pedido or pedido["autor"] != pessoa["id"]:
                    continue
                quem = next((x for x in DB["pessoas"] if x["id"] == c["pessoa"]), None)
                confirmacoes.append({"nome": primeiro_nome(quem["nome"]) if quem else "",
                                     "data": (c.get("data") or "")[:10]})
            return self.json({"nome": primeiro_nome(pessoa["nome"]), "recebidos": recebidos,
                              "meus_pedidos": meus_pedidos, "confirmacoes_recebidas": confirmacoes,
                              "pode_testemunhar": len(meus_pedidos) > 0},
                             headers={"Set-Cookie": "ore_token=%s; Max-Age=31536000; Path=/; SameSite=Lax" % pessoa["token"]})
        if p == "/api/lembretes":
            if not CRON_SECRET or (q.get("token") or [""])[0] != CRON_SECRET:
                return self.json({"erro": "Não autorizado."}, 401)
            hoje = datetime.date.today().isoformat()
            enviados = 0
            for pessoa in DB["pessoas"]:
                if pessoa.get("ultimo_lembrete") == hoje:
                    continue
                # Só lembra quem recebeu um pedido e ainda não marcou que orou.
                pendente = any(
                    e["pessoa"] == pessoa["id"] and not any(
                        c["pedido"] == e["pedido"] and c["pessoa"] == pessoa["id"]
                        for c in DB["oracoes_confirmadas"])
                    for e in DB["entregas"])
                if not pendente:
                    continue
                link = SITE_URL + "/entrar?token=" + pessoa["token"] + "&aba=orar"
                n = push_para_pessoa(pessoa["id"],
                                     PUSH_TITULO_LEMBRETE["pt"], PUSH_LEMBRETE["pt"], link, "lembrete")
                zap_ok = enviar_whatsapp(pessoa["zap"], WA_LEMBRETE["pt"].format(link=link), "pt")
                if n or zap_ok:
                    pessoa["ultimo_lembrete"] = hoje
                    enviados += 1
            # Palavra bíblica curta, uma por dia, para todos os inscritos.
            biblicas = push_biblica_diaria(hoje)
            salvar(DB)
            return self.json({"enviados": enviados, "biblicas": biblicas})
        if p == "/api/admin":
            if (q.get("token") or [""])[0] != os.environ.get("ADMIN", "330216"):
                return self.json({"erro": "Não autorizado."}, 401)
            return self.json(DB)
        return self.json({"erro": "Não encontrado."}, 404)

    @travado
    def do_POST(self):
        p = urlparse(self.path).path
        if p == "/api/push/inscrever":
            d = self.corpo()
            endpoint = (d.get("endpoint") or "").strip()
            keys = d.get("keys") or {}
            if not endpoint or not keys.get("p256dh") or not keys.get("auth"):
                return self.json({"erro": "Dados de notificação incompletos."}, 400)
            cookies = self.headers.get("Cookie", "")
            m = re.search(r"ore_token=([^;]+)", cookies)
            token = m.group(1) if m else (d.get("token") or "")
            pessoa = next((x for x in DB["pessoas"] if x["token"] == token), None)
            existente = next((s for s in DB["push"] if s["endpoint"] == endpoint), None)
            if existente:
                existente["pessoa"] = pessoa["id"] if pessoa else ""
                existente["lang"] = d.get("lang", "pt")
                existente["ultima_biblica"] = None
            else:
                DB["push"].append({"id": secrets.token_hex(6), "endpoint": endpoint,
                                   "p256dh": keys["p256dh"], "auth": keys["auth"],
                                   "pessoa": pessoa["id"] if pessoa else "",
                                   "lang": d.get("lang", "pt"), "ultima_biblica": None,
                                   "data": datetime.datetime.now(datetime.timezone.utc).isoformat()})
            salvar(DB)
            return self.json({"ok": True})
        if p == "/api/push/desinscrever":
            d = self.corpo()
            endpoint = (d.get("endpoint") or "").strip()
            antes = len(DB["push"])
            DB["push"] = [s for s in DB["push"] if s["endpoint"] != endpoint]
            if len(DB["push"]) != antes:
                salvar(DB)
            return self.json({"ok": True})
        if p == "/api/admin/mensagens":
            d = self.corpo()
            if d.get("token") != os.environ.get("ADMIN", "330216"):
                return self.json({"erro": "Não autorizado."}, 401)
            texto = (d.get("texto") or "").strip()
            if not texto:
                return self.json({"erro": "Escreva a mensagem."}, 400)
            canal = d.get("canal", "ambos")
            if canal not in ("push", "zap", "ambos"):
                canal = "ambos"
            dest = d.get("destinatarios", "todos")
            if isinstance(dest, str):
                dest = [x.strip() for x in re.split(r"[\n,;]+", dest) if x.strip()] or ["todos"]
            agendado = (d.get("agendado") or "").strip() or None
            msg = {"id": secrets.token_hex(6), "texto": texto, "canal": canal,
                   "destinatarios": dest, "agendado": agendado, "status": "pendente",
                   "lang": d.get("lang", "pt"),
                   "criado": datetime.datetime.now(datetime.timezone.utc).isoformat()}
            if d.get("enviar_agora"):
                resultado = enviar_mensagem(msg)
            DB["mensagens"].append(msg)
            salvar(DB)
            return self.json({"ok": True, "id": msg["id"], "resultado": resultado if d.get("enviar_agora") else None})
        if p == "/api/admin/mensagens/acao":
            d = self.corpo()
            if d.get("token") != os.environ.get("ADMIN", "330216"):
                return self.json({"erro": "Não autorizado."}, 401)
            msg = next((m for m in DB["mensagens"] if m["id"] == d.get("id")), None)
            if not msg:
                return self.json({"erro": "Mensagem não encontrada."}, 404)
            op = d.get("operacao")
            if op == "enviar":
                resultado = enviar_mensagem(msg)
            elif op == "excluir":
                DB["mensagens"].remove(msg)
            else:
                return self.json({"erro": "Ação inválida."}, 400)
            salvar(DB)
            return self.json({"ok": True, "resultado": resultado if op == "enviar" else None})
        if p == "/api/whatsapp/webhook":
            d = self.corpo()
            for entrada in d.get("entry", []):
                for ch in entrada.get("changes", []):
                    valor = ch.get("value", {}) or {}
                    for st in valor.get("statuses", []):
                        ev = {"id": st.get("id"), "status": st.get("status"),
                              "dest": st.get("recipient_id"), "erro": st.get("errors"),
                              "ts": st.get("timestamp")}
                        print("WA status:", ev, flush=True)
                        DB["wa_eventos"].append(ev)
                        DB["wa_eventos"] = DB["wa_eventos"][-100:]
                        salvar(DB)
                    for msg in valor.get("messages", []):
                        print("WA mensagem recebida:", msg.get("from"), flush=True)
            return self.json({"ok": True})
        if p == "/api/login":
            d = self.corpo()
            nome = primeiro_nome((d.get("nome") or "").strip())
            email = (d.get("email") or "").strip().lower()
            lang = d.get("lang", "pt")
            if not nome or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                return self.json({"erro": "Informe seu nome e um e-mail válido."}, 400)
            pessoa = next((x for x in DB["pessoas"] if x["email"] == email), None)
            if not pessoa:
                pessoa = {"id": secrets.token_hex(6), "nome": nome, "email": email,
                          "zap": "", "token": secrets.token_urlsafe(32), "semana": None}
                DB["pessoas"].append(pessoa)
            agora = datetime.datetime.now(datetime.timezone.utc)
            ultimo = pessoa.get("ultimo_envio")
            if ultimo:
                try:
                    if (agora - datetime.datetime.fromisoformat(ultimo)).total_seconds() < 10:
                        return self.json({"erro": "Aguarde alguns segundos e tente novamente."}, 429)
                except Exception:
                    pass
            link = SITE_URL + "/entrar?token=" + pessoa["token"]
            if enviar_email(pessoa["email"], EMAIL_TITULO.get(lang, EMAIL_TITULO["pt"]),
                            EMAIL_CORPO.get(lang, EMAIL_CORPO["pt"]).format(link=link)):
                pessoa["ultimo_envio"] = agora.isoformat()
                salvar(DB)
            return self.json({"ok": True})
        if p == "/api/reenviar":
            d = self.corpo()
            email = (d.get("email") or "").strip().lower()
            lang = d.get("lang", "pt")
            pessoa = next((x for x in DB["pessoas"] if x["email"] == email), None)
            if not pessoa:
                # Não revelamos se o e-mail existe, por privacidade.
                return self.json({"ok": True})
            agora = datetime.datetime.now(datetime.timezone.utc)
            ultimo = pessoa.get("ultimo_envio")
            if ultimo:
                try:
                    if (agora - datetime.datetime.fromisoformat(ultimo)).total_seconds() < 60:
                        return self.json({"erro": ERRO_LINK_RECENTE.get(lang, ERRO_LINK_RECENTE["pt"])}, 429)
                except Exception:
                    pass
            link = SITE_URL + "/entrar?token=" + pessoa["token"] + "&aba=testemunho"
            if enviar_email(pessoa["email"], EMAIL_TITULO.get(lang, EMAIL_TITULO["pt"]),
                            EMAIL_CORPO.get(lang, EMAIL_CORPO["pt"]).format(link=link)):
                pessoa["ultimo_envio"] = agora.isoformat()
                salvar(DB)
            return self.json({"ok": True})
        if p == "/api/confirmar-oracao":
            d = self.corpo()
            pessoa = next((x for x in DB["pessoas"] if x["token"] == d.get("token")), None)
            if not pessoa:
                return self.json({"erro": "Link inválido."}, 401)
            pedido_id = d.get("pedido_id")
            if not any(e["pedido"] == pedido_id and e["pessoa"] == pessoa["id"] for e in DB["entregas"]):
                return self.json({"erro": "Você não recebeu este pedido."}, 400)
            ja = any(c["pedido"] == pedido_id and c["pessoa"] == pessoa["id"]
                     for c in DB["oracoes_confirmadas"])
            if not ja:
                DB["oracoes_confirmadas"].append({
                    "id": secrets.token_hex(6), "pedido": pedido_id, "pessoa": pessoa["id"],
                    "data": datetime.datetime.now(datetime.timezone.utc).isoformat()})
                pedido = next((x for x in DB["pedidos"] if x["id"] == pedido_id), None)
                autor = next((x for x in DB["pessoas"] if x["id"] == pedido["autor"]), None) if pedido else None
                if autor:
                    lang = d.get("lang", "pt")
                    enviar_email(autor["email"],
                                 EMAIL_ASSUNTO_ORACAO.get(lang, EMAIL_ASSUNTO_ORACAO["pt"]),
                                 EMAIL_ORACAO.get(lang, EMAIL_ORACAO["pt"]).format(
                                     nome=primeiro_nome(pessoa["nome"])))
                salvar(DB)
            return self.json({"ok": True, "nome": primeiro_nome(pessoa["nome"])})
        if p == "/api/orar":
            # Só quem entrou pode orar. Quem não tem pedido recebe uma oração geral.
            d = self.corpo()
            if not any(x["token"] == d.get("token") for x in DB["pessoas"]):
                return self.json({"erro": "Entre com seu e-mail para orar."}, 401)
            lang = d.get("lang", "pt")
            opcao = random.choice(ORACOES_GERAIS)
            textos = {"pt": opcao[0], "en": opcao[1], "es": opcao[2]}
            return self.json({"texto": textos.get(lang, opcao[0]),
                              "autor": AUTOR_GERAL.get(lang, AUTOR_GERAL["pt"]),
                              "versos": VERSOS})
        if p == "/api/pedido":
            d = self.corpo()
            nome, email, zap, texto = [(d.get(k) or "").strip() for k in ("nome", "email", "whatsapp", "texto")]
            nome = primeiro_nome(nome)
            lang = d.get("lang", "pt")
            if not nome or not email or not zap or len(texto) < 5 or not d.get("consent"):
                return self.json({"erro": "Preencha todos os campos."}, 400)
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                return self.json({"erro": "Informe um e-mail válido."}, 400)
            status = classificar(texto, "pedido")
            pessoa = next((x for x in DB["pessoas"] if x["email"] == email.lower() or x["zap"] == zap), None)
            if not pessoa:
                pessoa = {"id": secrets.token_hex(6), "nome": nome, "email": email.lower(),
                          "zap": zap, "token": secrets.token_urlsafe(32), "semana": None}
                DB["pessoas"].append(pessoa)
            if status != "rejeitado":
                i18n = {lang: texto}
                for outro_lang in ("pt", "en", "es"):
                    if outro_lang != lang:
                        i18n[outro_lang] = traduzir(texto, lang, outro_lang)
                DB["pedidos"].append({"id": secrets.token_hex(6), "autor": pessoa["id"],
                                      "nome": nome, "texto": texto, "texto_i18n": i18n,
                                      "status": status, "versos": VERSOS,
                                      "data": datetime.datetime.now(datetime.timezone.utc).isoformat()})
            proximo = escolher_pedido(pessoa["id"])
            if proximo:
                entregar(proximo["id"], pessoa["id"], "site")
                push_para_pessoa(pessoa["id"],
                                 PUSH_TITULO_PEDIDO.get(lang, PUSH_TITULO_PEDIDO["pt"]),
                                 PUSH_PEDIDO.get(lang, PUSH_PEDIDO["pt"]),
                                 SITE_URL + "/?aba=orar", "pedido")
            # Já recebeu um pedido agora: não entregar outro pela rotina semanal.
            pessoa["semana"] = semana()
            salvar(DB)
            link = SITE_URL + "/entrar?token=" + pessoa["token"] + "&aba=testemunho"
            enviar_whatsapp(pessoa["zap"], WA_MENSAGENS.get(lang, WA_MENSAGENS["pt"]).format(link=link), lang)
            enviar_email(pessoa["email"], EMAIL_TITULO.get(lang, EMAIL_TITULO["pt"]),
                         EMAIL_CORPO.get(lang, EMAIL_CORPO["pt"]).format(link=link))
            # A confirmação mostra uma oração geral; o pedido da corrente fica
            # somente na aba "Orar por alguém" — nunca o mesmo nas duas telas.
            geral = random.choice(ORACOES_GERAIS)
            textos_gerais = {"pt": geral[0], "en": geral[1], "es": geral[2]}
            return self.json({"status": status, "token": pessoa["token"],
                              "pedido": {"texto": textos_gerais.get(lang, geral[0]),
                                         "autor": AUTOR_GERAL.get(lang, AUTOR_GERAL["pt"]),
                                         "versos": VERSOS}})
        if p == "/api/testemunho":
            d = self.corpo()
            pessoa = next((x for x in DB["pessoas"] if x["token"] == d.get("token")), None)
            if not pessoa:
                return self.json({"erro": "Link inválido."}, 401)
            pedido_id = d.get("pedido_id")
            pedido = next((x for x in DB["pedidos"] if x["id"] == pedido_id), None)
            if not pedido or pedido.get("geral") or pedido["autor"] != pessoa["id"]:
                return self.json({"erro": "Você só pode contar a resposta do seu próprio pedido."}, 400)
            texto = (d.get("texto") or "").strip()
            data = (d.get("data") or "").strip()
            if len(texto) < 5:
                return self.json({"erro": "Escreva o testemunho."}, 400)
            lang = d.get("lang", "pt")
            padrao, exemplo, mensagem = FORMATOS_DATA.get(lang, FORMATOS_DATA["pt"])
            if not re.fullmatch(padrao, data):
                return self.json({"erro": mensagem}, 400)
            status = classificar(texto, "testemunho")
            if status == "rejeitado":
                return self.json({"erro": "Este testemunho não foi aceito pelo filtro de conteúdo cristão."}, 400)
            DB["testemunhos"].append({"id": secrets.token_hex(6), "pessoa": pessoa["id"],
                                      "pedido_id": pedido_id, "data": data,
                                      "texto": texto, "status": status})
            salvar(DB)
            return self.json({"ok": True})
        if p == "/api/admin/acao":
            d = self.corpo()
            if d.get("token") != os.environ.get("ADMIN", "330216"):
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
