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
Ativado em 02/12/2026 com o **número de teste da Meta** (nenhum número pessoal é usado como remetente).
- App Meta: `Ore e Deus Respondera` (ID `926780870430032`)
- Portfólio empresarial: `Ore e Deus Respondera`
- Número de teste: `+1 555-159-5765` — Phone Number ID `1494439730415797`
- WABA (teste): `1621442299277143`
- Conta de mensagens: `1686852583107001` (aparece como "Identificação da conta de mensagens" no painel)

Variáveis no Render (nunca commitar o token neste repositório):
- `WA_TOKEN` — token de usuário gerado no Graph API Explorer com as permissões
  `whatsapp_business_messaging` e `whatsapp_business_management`
- `WA_PHONE_ID` — ID do número de teste acima
- `WA_VERSION` — `v25.0`
- `WA_TEMPLATE` — (opcional) nome de modelo aprovado; vazio envia texto simples
- `SITE_URL` — (opcional) endereço público do site

O número de teste só envia para até 5 destinatários cadastrados no painel
`Casos de uso → Conectar no WhatsApp → Etapa 1. Experimente → Gerenciar lista de números de telefone`.
Cada destinatário confirmado recebe um código de 5 dígitos. Para renovar o token,
use o Graph API Explorer (`developers.facebook.com/tools/explorer`) com o mesmo app
e as duas permissões acima; se o painel não listar o número de teste, registrar via
`POST /v25.0/{PHONE_NUMBER_ID}/register` com `{"messaging_product":"whatsapp","pin":"123456"}`.

### Webhook de status (03/12/2026)
`GET/POST /api/whatsapp/webhook` — verificação com `WA_VERIFY`
(padrão `ore-wa-verify-330216`). A Meta chama essa URL e envia os status de entrega;
os últimos 100 eventos ficam em `DB["wa_eventos"]` (visíveis no `/api/admin`).
Configurado em `Etapa 2. Configuração de produção → Configurar webhooks`.

### Limitação atual da Meta
A API aceita as mensagens (HTTP 200 com `wamid`), mas o webhook reporta falha:
- `131047` — "Re-engagement message": texto simples só pode ser enviado até
  24 h depois de o destinatário ter respondido ao número.
- `130497` — "Business account is restricted from messaging users in this country":
  a Meta restringe mensagens para o Brasil a partir de contas novas/não verificadas
  (cross-country messaging restriction). Não há solução por código: é preciso
  verificação da empresa ou intervenção do suporte da Meta.

Chamado aberto em 03/12/2026 no **Suporte Direto** (`business.facebook.com/direct-support/`),
tipo `Dev: Cloud API` → `Messages API and Webhook`, pedindo a remoção da restrição
de país. A Meta costuma responder em poucos dias; quando liberar, o envio passa
a funcionar sem mudanças no código.

**Atenção ao token:** o token gerado no Graph API Explorer expira em cerca de 24 h
(erro 190 / `Session has expired`). Para renovar: abra
`developers.facebook.com/tools/explorer`, selecione o app, as duas permissões,
clique em `Generate Access Token`, autorize e atualize `WA_TOKEN` no Render.
O webhook (`/api/whatsapp/webhook`) continua ativo e registra os status em
`DB["wa_eventos"]`.

Enquanto isso, os avisos por **e-mail (Brevo)** continuam funcionando normalmente.
O envio de WhatsApp já está pronto e passará a entregar assim que a Meta liberar
a conta. Detalhes técnicos em `https://developers.facebook.com/docs/whatsapp/cloud-api/support/error-codes/`.

### Página do Facebook
Criada em 02/12/2026: `Ore e Deus Responderá` (categoria Igreja Cristã),
para permitir o acesso ao Meta Business Suite e futuremente divulgar vídeos,
pedidos e testemunhos.

O aviso é enviado quando a pessoa pede oração. O lembrete diário
(`.github/workflows/lembretes.yml`, 12h) vai somente para quem recebeu um
pedido e ainda não marcou que orou — nunca cobra testemunho. A mensagem é
motivacional e voluntária, com link para a aba "Orar por alguém".
Cadastre o segredo `CRON_SECRET` no GitHub com o mesmo valor da variável
`CRON_SECRET` do Render.

## Avisos no dispositivo (Web Push)
Na primeira visita aparece **uma única vez** um convite pequeno explicando as
mensagens de Cristo: a pessoa pode aceitar ou fechar com o **×**. Depois disso ele
não aparece mais. Para ativar/desativar quando quiser, há um botão discreto **◌**
no **rodapé** do site. A confirmação aparece em uma mensagem que some sozinha.
Depois que a pessoa aceita a permissão do navegador, o site registra a inscrição
em `DB["push"]` e pode enviar três tipos de notificação, **sem app, sem telefone
e sem custo**:
- **Pedido confiado** — quando alguém recebe um pedido para orar: convite gentil
  para orar quando quiser e marcar a caixa "Orei". Sem obrigação.
- **Palavra para hoje** — uma mensagem bíblica curta por dia, para todos os
  inscritos, só para fortalecer no dia a dia.
- **Lembrete diário** — só para quem recebeu um pedido e não marcou que orou;
  texto voluntário, sem cobrança.

As mensagens são separadas por `tag` (`pedido`, `lembrete`, `biblica`).
A pessoa pode desativar com o botão no rodapé ou nas configurações do navegador.

Arquivos: `static/sw.js` (recebe e exibe), `static/manifest.json` (PWA),
`static/app.js` (inscrição), `/api/push/chave`, `/api/push/inscrever`,
`/api/push/desinscrever`. Chaves no Render: `VAPID_PUBLIC_KEY`,
`VAPID_PRIVATE_KEY` e `VAPID_SUBJECT`. O envio usa a biblioteca `pywebpush`
(instalada no Dockerfile). No iPhone é preciso adicionar o site à tela inicial.

## Mensagens agendadas (painel admin)
No painel secreto há uma seção **"Mensagens"** que funciona como uma planilha de
envios: você escreve a mensagem de Cristo, escolhe o canal (notificação, WhatsApp
ou ambos), os destinatários (um telefone por linha ou `todos`) e a data/hora.
Pode salvar agendada ou enviar na hora. Cada linha mostra status e quantos envios
foram aceitos.

O fluxo `.github/workflows/mensagens.yml` roda a cada 15 minutos e chama
`GET /api/mensagens/enviar?token=CRON_SECRET`, enviando o que venceu.
As mensagens por **notificação** chegam hoje; as de **WhatsApp** ficam sujeitas
à liberação da restrição de país pela Meta (chamado aberto no Suporte Direto).

## Leitura bíblica diária, devocional e música
Entre as abas e os testemunhos aparecem dois cartões separados, só com os temas:
**"Leitura do dia"** e **"Devocional de hoje"** (um devocional para cada dia do ano).
Cada um tem seu botão para ler sem sair do site. No cartão da leitura há
**"Calendário de leituras"**: a pessoa escolhe qualquer dia do ano e marca/desmarca
a leitura lida; o progresso aparece em n de 365. Nenhuma aba abre sozinha — o
conteúdo só aparece depois de clicar em Pedir oração, Orar por alguém ou Contar
testemunho. As portas da igreja se abrem em cada visita e o fundo sugere bancos e
vitrais.

O plano é o **Plano de Leitura da Bíblia em 1 ano da Bíbliaon**
(`https://www.bibliaon.com/plano_de_leitura_da_biblia_em_1_ano/`): 365 dias com três
capítulos na ordem dos livros mais Salmos ou Provérbios. A Bíblia inteira é concluída
em um ano, com Salmos e Provérbios revisitados. Cada dia tem um devocional breve
original (reflexão + oração) nos três idiomas.

O aviso de privacidade (e-mail e WhatsApp nunca divulgados) aparece apenas na aba
**"Pedir oração"**. O botão discreto **◌** de ativar/desativar avisos fica no rodapé.
Não há outros cartões ou alertas fixos na tela — só o essencial.

O texto bíblico vem da API gratuita **bible-api.com** (sem chave, CORS liberado,
limite de 15 requisições/30 s). A tradução acompanha o idioma do site e foi
atualizada para versões modernas disponíveis gratuitamente:
- PT — `bpm` **Bíblia Portuguesa Mundial** (domínio público, linguagem atual)
- EN — `bsb` **Berean Standard Bible** (2016–2021, domínio público)
- ES — `vbl` **Versión Biblia Libre** (2018–2020, CC BY-SA 4.0 — crédito exibido na leitura)

Versões mais conhecidas (ACF, NVI, Reina Valera 1960) são protegidas por direitos
autorais e não estão disponíveis nessa API gratuita; a antiga Almeida (`arc1911`)
foi removida pelo serviço em novembro de 2026 por dúvidas de licenciamento.

O servidor guarda o texto em cache no processo; se a API falhar, o devocional
continua disponível.

Há também um botão **♪** no cabeçalho que liga/desliga o instrumental: três hinos
tradicionais de domínio público (Amazing Grace, Silent Night e A Mighty Fortress),
somente música, sem voz (`static/ambiente.mp3`, sintetizada localmente). Por padrão
está **ligada** e começa no primeiro clique do usuário (regra dos navegadores);
a preferência fica salva no navegador.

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
