---
sdk: docker
app_port: 7860
---

# Ore e Deus Responderá — site publicado

Site em Python puro (sem dependências), no ar em:
**https://ore-e-deus-respondera-d0er.onrender.com**

## Administração (endereço secreto)
`/painel-b6b52a5e580fff75092d` — não está linkado em nenhum lugar do site.
Senha: `330216` (variável `ADMIN` no Render).

## Corrente
Cada pessoa recebe o pedido da pessoa anterior. Quem é a primeira recebe uma das
24 orações gerais (`ORACOES_GERAIS` em `app.py`). Nenhum pedido entregue contém data.
Cada pessoa conta apenas a resposta do seu próprio pedido, com data dd-mm-aaaa.

## Acesso ao testemunho por e-mail (link mágico)
Sem senha: a pessoa digita o e-mail cadastrado e recebe o link privado.
O Render bloqueia SMTP (portas 25/465/587), então o envio usa a API HTTPS da Brevo.
Defina no Render: `BREVO_KEY` (chave da API Brevo) e `EMAIL_FROM`
(ex.: `oreedeusrespondera@gmail.com`, remetente verificado na Brevo).
A Brevo gratuita permite 300 e-mails/dia, sem domínio próprio.
`EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USER` e `EMAIL_PASS` ficam como fallback SMTP.
O reenvio é limitado a 1 por minuto por e-mail.

## WhatsApp (API oficial da Meta)
Para ativar os avisos, defina no Render:
- `WA_TOKEN` — token de acesso do app do WhatsApp
- `WA_PHONE_ID` — ID do número de telefone do WhatsApp Business
- `WA_TEMPLATE` — (opcional) nome do modelo aprovado para mensagens fora da janela de 24 h
- `SITE_URL` — (opcional) endereço público do site

O aviso é enviado quando a pessoa pede oração. O lembrete diário
(`.github/workflows/lembretes.yml`, 12h) vai somente para quem recebeu um
pedido e ainda não marcou que orou — nunca cobra testemunho. A mensagem é
motivacional e voluntária, com link para a aba "Orar por alguém".
Cadastre o segredo `CRON_SECRET` no GitHub com o mesmo valor da variável
`CRON_SECRET` do Render.

## Idiomas
Português (padrão), inglês e espanhol. Escolha no canto superior direito.
O navegador detecta o idioma na primeira visita e a escolha fica salva.

## Filtro de conteúdo
Pedidos fora do padrão cristão são transformados em uma oração pela conversão
da pessoa (um encontro real com Cristo), em vez de serem recusados.
Testemunhos não cristãos são barrados.
O filtro é local (gratuito, sem chave). Se a variável `GEMINI_KEY` for definida,
o Google Gemini passa a fazer a classificação.

## Dados
Salvos no repositório privado `ore-e-deus-respondera-dados` via `DATA_TOKEN`.
Sobrevivem a reinícios e deploys.

## Outros arquivos
- `Dockerfile` — imagem de deploy.
- `render.yaml` —Blueprint do Render (plano free).
- `.github/workflows/keep-alive.yml` — ping a cada 5 min + commit mensal.

## Testar localmente
```
python app.py
```
Abra http://localhost:7860
