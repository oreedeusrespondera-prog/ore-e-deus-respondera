/* Traduções do site. PT é o padrão; EN e ES são completas. */
const IDIOMAS = {
  pt: {
    nome1: "Ore e", nome2: "Deus", nome3: "responderá",
    nome_completo: "Ore e Deus Responderá",
    titulo_pagina: "Ore e Deus Responderá — corrente de oração",
    descricao_pagina: "Corrente de oração gratuita: escreva seu pedido, receba o pedido de outra pessoa e ore por ela.",
    notice: "Aviso: seu e-mail e WhatsApp nunca são divulgados. Apenas seu primeiro nome aparece para quem ora.",
    inicio: "Corrente de oração",
    sem_pedido_test: "Você ainda não tem pedido registrado. Use a aba \"Pedir oração\" e volte depois para contar a resposta.",
    hero: "Alguém está esperando sua oração — e alguém está orando por você.",
    aba_pedir: "Pedir oração", aba_orar: "Orar por alguém", aba_testemunho: "Contar testemunho",
    esta_orando: "{nome} está orando por você.",
    orei_por_este: "Orei por este pedido",
    ver_para_orar: "Ver pedido para orar", ir_pedir: "Pedir oração",
    pedidos_recebidos: "Pedidos recebidos para oração",
    sem_token_orar: "Entre com seu e-mail para orar por alguém. Quem pediu poderá saber que você está orando.",
    login_nota: "Entre com seu nome e e-mail. Enviamos o link para você entrar — sem senha. Se não chegar, confira o spam.",
    entrar: "Entrar", sair: "Sair",
    avisos_titulo: "Receba palavras de Cristo no seu dispositivo",
    avisos_ativar: "Ativar mensagens de Cristo",
    avisos_desativar: "Desativar mensagens",
    avisos_nota: "Uma palavra bíblica por dia para lembrar você do amor de Cristo e fortalecer sua fé, além de lembretes gentis dos pedidos confiados a você. Orar é sempre voluntário — nada de cobrança.",
    avisos_ativo: "Mensagens de Cristo ativadas. Você receberá a palavra bíblica diária e lembretes gentis.",
    avisos_inativo: "Notificações desativadas.",
    avisos_indisponivel: "Este navegador não permite notificações. Abra o site no Chrome, Edge, Firefox ou Safari.",
    avisos_erro_push: "Não foi possível ativar. No Brave: abra brave://settings/privacy, ative \"Use Google services for push messaging\" e reinicie o navegador. Ou use Chrome, Edge ou Firefox.",
    modal_titulo: "Uma palavra de Cristo para o seu dia",
    modal_p1: "Gostaríamos de enviar ao seu dispositivo uma palavra da Bíblia por dia, para lembrar você do amor de Cristo e fortalecer sua fé.",
    modal_p2: "Também avisamos com carinho quando um pedido de oração for confiado a você — e lembramos de marcar a caixa \"Orei\", se quiser. Orar é sempre voluntário: nunca cobramos nada.",
    modal_p3: "É gratuito, sem app, sem telefone e sem cobrança. Você pode desativar quando quiser.",
    modal_aceitar: "Aceitar mensagens de Cristo",
    modal_agora_nao: "Agora não",
    leitura_titulo: "Leitura do dia", leitura_ler: "Ler a leitura", leitura_devocional: "Ler o devocional",
    leitura_marcar: "Marquei a leitura", leitura_marcado: "✓ Leitura marcada",
    leitura_progresso: "{n} de 365 dias lidos", leitura_biblia_completa: "A Bíblia toda em um ano",
    devocional_titulo: "Devocional de hoje", leitura_sem_texto: "O texto da leitura está temporariamente indisponível. O devocional de hoje continua disponível.",
    musica_ativa: "Música de oração: ligada", musica_inativa: "Música de oração: desligada",
    toast_avisos_on: "Avisos de Cristo ativados neste dispositivo.",
    toast_avisos_off: "Avisos desativados neste dispositivo.",
    calendario_abrir: "Calendário de leituras", calendario_titulo: "Calendário de leituras",
    calendario_hoje: "Ir para hoje",
    calendario_dica: "Toque em um dia para marcar ou desmarcar a leitura lida.",
    sem_token_testemunho: "Você pode contar somente a resposta do seu próprio pedido. Digite o e-mail que usou no cadastro para receber seu link de acesso.",
    primeiro_nome: "Primeiro nome", email: "E-mail", whatsapp: "WhatsApp",
    seu_pedido: "Seu pedido",
    consent: "Autorizo compartilhar meu pedido com outra pessoa, com meu primeiro nome.",
    enviar: "Enviar e receber um pedido",
    recebido: "Seu pedido foi recebido.",
    nenhum_recebido: "Você ainda não recebeu pedidos.",
    em_breve: "Em breve alguém orará por você.",
    meses: ["Janeiro","Fevereiro","Março","Abril","Maio","Junho","Julho","Agosto","Setembro","Outubro","Novembro","Dezembro"],
    meus_nota: "Escolha qual dos seus pedidos foi atendido, informe a data e conte o que aconteceu.",
    data_resposta: "Data da resposta", link_enviado: "Se o e-mail estiver cadastrado, o link foi enviado.",
    qual_pedido: "Qual pedido foi atendido?", escolha_pedido: "Escolha um pedido",
    data_invalida: "Use a data no formato dd-mm-aaaa.",
    testemunho: "Testemunho", enviar_testemunho: "Enviar testemunho",
    testemunho_enviado: "Testemunho recebido.",
    testemunhos: "Testemunhos", nenhum_testemunho: "Nenhum testemunho publicado ainda.",
    corrente: "Corrente de oração",
    sobre: "Sobre", privacidade: "Privacidade", termos: "Termos de uso", contato: "Contato", voltar: "Voltar",
    sobre_titulo: "Sobre o site",
    sobre_p1: "Ore e Deus Responderá é uma corrente de oração gratuita. Você escreve um pedido, recebe o pedido de outra pessoa e ora por ela — e alguém ora por você.",
    sobre_p2: "Não cobramos nada. Não vendemos oração, bênção, cargo espiritual nem qualquer benefício religioso. O site é mantido por anúncios, links de afiliados e patrocínios, e aceita doações voluntárias que nunca são obrigatórias.",
    sobre_p3: "Pedidos e testemunhos passam por um filtro de conteúdo cristão. Pedidos fora desse padrão são transformados em oração pela conversão da pessoa. Apenas o primeiro nome aparece para quem ora; e-mail e WhatsApp nunca são divulgados.",
    base_titulo: "Base bíblica",
    base_p1: "\"Orai uns pelos outros, para que sejais curados. A oração eficaz do justo pode muito em seus efeitos.\" — Tiago 5:16",
    base_p2: "\"Se dois de vós concordarem na terra acerca de qualquer coisa que pedirem, isso lhes será feito por meu Pai que está nos céus.\" — Mateus 18:19",
    contato_titulo: "Contato",
    contato_p1: "Para dúvidas, sugestões ou para solicitar a remoção dos seus dados, escreva para:",
    contato_p2: "Respondemos o mais breve possível. Não solicitamos dados pessoais por e-mail.",
    priv_titulo: "Política de Privacidade", priv_intro: "Esta política explica quais dados são coletados e como são usados.",
    priv_dados_t: "Dados coletados", priv_dados: "Primeiro nome, e-mail e WhatsApp, informados no cadastro; o texto dos pedidos e dos testemunhos; e a data dos testemunhos.",
    priv_uso_t: "Como usamos", priv_uso: "Para identificá-lo, entregar pedidos de outras pessoas e permitir que você informe respostas. Seu primeiro nome aparece para a pessoa que ora. Seu e-mail e WhatsApp nunca são exibidos a outros usuários.",
    priv_armaz_t: "Armazenamento", priv_armaz: "Os dados ficam em um repositório privado, acessível somente à operação do site. Não vendemos nem compartilhamos dados com terceiros, exceto quando exigido por lei.",
    priv_ads_t: "Anúncios", priv_ads: "Usamos serviços de publicidade (como o Google AdSense) para manter o site gratuito. Esses serviços podem usar cookies para exibir anúncios. Nenhum anúncio é exibido dentro de pedidos ou testemunhos.",
    priv_dir_t: "Seus direitos", priv_dir: "Você pode pedir a correção ou exclusão dos seus dados a qualquer momento, escrevendo para oreedeusrespondera@gmail.com.",
    termos_titulo: "Termos de Uso",
    termos_grat_t: "Gratuidade", termos_grat: "O uso é totalmente gratuito. Não há assinatura, mensalidade, taxa ou cobrança por participar. Nenhum benefício espiritual é vendido. Doações, se feitas, são voluntárias e nunca condicionam o acesso.",
    termos_corrente_t: "Corrente de oração", termos_corrente: "Ao enviar um pedido, você autoriza que seu texto e seu primeiro nome sejam compartilhados com outra pessoa, para que ela ore por você. Da mesma forma, você recebe pedidos de outras pessoas para orar. A participação na oração é livre e sem qualquer registro de confirmação.",
    termos_conteudo_t: "Conteúdo", termos_conteudo: "Pedidos e testemunhos são revisados por um filtro de conteúdo cristão. Pedidos fora desse padrão são transformados em uma oração pela conversão da pessoa, para que tenha um encontro real com Cristo. Testemunhos não cristãos são barrados.",
    termos_test_t: "Testemunhos", termos_test: "Testemunhos só são publicados após confirmação de identidade por meio do link pessoal enviado no cadastro.",
    termos_resp_t: "Responsabilidade", termos_resp: "O site é um espaço de fé e apoio fraterno, não substitui orientação médica, psicológica, jurídica ou pastoral profissional.",
    versos: [
      { ref: "Tiago 5:16", texto: "Orai uns pelos outros, para que sejais curados. A oração eficaz do justo pode muito em seus efeitos." },
      { ref: "2 Coríntios 1:11", texto: "com a ajuda das vossas orações por nós, para que, por muitos, sejam dadas graças a Deus por nós." },
      { ref: "Mateus 18:19", texto: "Se dois de vós concordarem na terra acerca de qualquer coisa que pedirem, isso lhes será feito por meu Pai que está nos céus." }
    ]
  },
  en: {
    nome1: "Pray and", nome2: "God", nome3: "will answer",
    nome_completo: "Pray and God Will Answer",
    titulo_pagina: "Pray and God Will Answer — prayer chain",
    descricao_pagina: "Free prayer chain: write a request, receive someone else's request and pray for them.",
    notice: "Notice: your e-mail and WhatsApp are never disclosed. Only your first name appears to the person who prays.",
    inicio: "Prayer chain",
    sem_pedido_test: "You have no request yet. Use the \"Request prayer\" tab and come back to share the answer.",
    hero: "Someone is waiting for your prayer — and someone is praying for you.",
    aba_pedir: "Request prayer", aba_orar: "Pray for someone", aba_testemunho: "Share a testimony",
    esta_orando: "{nome} is praying for you.",
    orei_por_este: "I prayed for this request",
    ver_para_orar: "See request to pray for", ir_pedir: "Request prayer",
    pedidos_recebidos: "Requests received for prayer",
    sem_token_orar: "Sign in with your e-mail to pray for someone. The person who asked will know you are praying.",
    login_nota: "Enter your name and e-mail. We send you a sign-in link — no password. If it doesn't arrive, check your spam.",
    entrar: "Sign in", sair: "Sign out",
    avisos_titulo: "Receive words of Christ on your device",
    avisos_ativar: "Enable messages of Christ",
    avisos_desativar: "Disable messages",
    avisos_nota: "One Bible verse a day to remind you of Christ's love and strengthen your faith, plus gentle reminders of requests entrusted to you. Praying is always voluntary — no charge.",
    avisos_ativo: "Messages of Christ enabled. You'll receive the daily Bible verse and gentle reminders.",
    avisos_inativo: "Notifications disabled.",
    avisos_indisponivel: "This browser does not allow notifications. Open the site in Chrome, Edge, Firefox or Safari.",
    avisos_erro_push: "Could not enable. In Brave: open brave://settings/privacy, turn on \"Use Google services for push messaging\" and restart the browser. Or use Chrome, Edge or Firefox.",
    modal_titulo: "A word from Christ for your day",
    modal_p1: "We'd like to send a Bible verse to your device each day, to remind you of Christ's love and strengthen your faith.",
    modal_p2: "We also gently let you know when a prayer request is entrusted to you — and remind you to mark \"I prayed\", if you wish. Praying is always voluntary: we never charge anything.",
    modal_p3: "It's free, no app, no phone number and no charge. You can turn it off whenever you want.",
    modal_aceitar: "Accept messages of Christ",
    modal_agora_nao: "Not now",
    leitura_titulo: "Today's reading", leitura_ler: "Read the passage", leitura_devocional: "Read the devotional",
    leitura_marcar: "Mark as read", leitura_marcado: "✓ Reading marked",
    leitura_progresso: "{n} of 365 days read", leitura_biblia_completa: "The whole Bible in one year",
    devocional_titulo: "Today's devotional", leitura_sem_texto: "The reading text is temporarily unavailable. Today's devotional is still available.",
    musica_ativa: "Prayer music: on", musica_inativa: "Prayer music: off",
    toast_avisos_on: "Messages of Christ enabled on this device.",
    toast_avisos_off: "Alerts disabled on this device.",
    calendario_abrir: "Reading calendar", calendario_titulo: "Reading calendar",
    calendario_hoje: "Go to today",
    calendario_dica: "Tap a day to mark or unmark the reading as read.",
    sem_token_testemunho: "You can only share the answer to your own request. Enter the e-mail you used to register to receive your access link.",
    primeiro_nome: "First name", email: "E-mail", whatsapp: "WhatsApp",
    seu_pedido: "Your request",
    consent: "I allow my request to be shared with another person, with my first name only.",
    enviar: "Send and receive a request",
    recebido: "Your request was received.",
    nenhum_recebido: "You have not received any requests yet.",
    em_breve: "Someone will pray for you soon.",
    meses: ["January","February","March","April","May","June","July","August","September","October","November","December"],
    meus_nota: "Choose which of your requests was answered, enter the date and tell what happened.",
    data_resposta: "Date of the answer", link_enviado: "If the e-mail is registered, the link was sent.",
    qual_pedido: "Which request was answered?", escolha_pedido: "Choose a request",
    data_invalida: "Use the date format mm/dd/yyyy.",
    testemunho: "Testimony", enviar_testemunho: "Send testimony",
    testemunho_enviado: "Testimony received.",
    testemunhos: "Testimonies", nenhum_testemunho: "No testimonies published yet.",
    corrente: "Prayer chain",
    sobre: "About", privacidade: "Privacy", termos: "Terms of use", contato: "Contact", voltar: "Back",
    sobre_titulo: "About the site",
    sobre_p1: "Pray and God Will Answer is a free prayer chain. You write a request, receive someone else's request and pray for them — and someone prays for you.",
    sobre_p2: "We charge nothing. We do not sell prayer, blessings, spiritual offices or any religious benefit. The site is maintained by ads, affiliate links and sponsorships, and accepts voluntary donations that are never required.",
    sobre_p3: "Requests and testimonies go through a Christian content filter. Requests outside that standard are turned into a prayer for that person's conversion. Only the first name is shown to the person who prays; e-mail and WhatsApp are never disclosed.",
    base_titulo: "Biblical basis",
    base_p1: "\"Pray for one another, that you may be healed. The effective, fervent prayer of a righteous person avails much.\" — James 5:16",
    base_p2: "\"If two of you agree on earth concerning anything that they ask, it will be done for them by My Father in heaven.\" — Matthew 18:19",
    contato_titulo: "Contact",
    contato_p1: "For questions, suggestions or to request removal of your data, write to:",
    contato_p2: "We reply as soon as possible. We never ask for personal data by e-mail.",
    priv_titulo: "Privacy Policy", priv_intro: "This policy explains what data is collected and how it is used.",
    priv_dados_t: "Data collected", priv_dados: "First name, e-mail and WhatsApp provided at sign-up; the text of requests and testimonies; and the date of testimonies.",
    priv_uso_t: "How we use it", priv_uso: "To identify you, deliver other people's requests and let you report answers. Your first name appears to the person who prays. Your e-mail and WhatsApp are never shown to other users.",
    priv_armaz_t: "Storage", priv_armaz: "Data is kept in a private repository, accessible only to the site's operation. We do not sell or share data with third parties, except when required by law.",
    priv_ads_t: "Advertising", priv_ads: "We use advertising services (such as Google AdSense) to keep the site free. These services may use cookies to display ads. No ad is shown inside requests or testimonies.",
    priv_dir_t: "Your rights", priv_dir: "You can request correction or deletion of your data at any time by writing to oreedeusrespondera@gmail.com.",
    termos_titulo: "Terms of Use",
    termos_grat_t: "Free of charge", termos_grat: "Use is completely free. There is no subscription, fee or charge to take part. No spiritual benefit is sold. Donations, if made, are voluntary and never condition access.",
    termos_corrente_t: "Prayer chain", termos_corrente: "By sending a request, you authorize that your text and first name be shared with another person so they can pray for you. Likewise, you receive requests from others to pray for. Taking part in prayer is free, with no confirmation record.",
    termos_conteudo_t: "Content", termos_conteudo: "Requests and testimonies are reviewed by a Christian content filter. Requests outside that standard are turned into a prayer for that person's conversion, that they may have a real encounter with Christ. Non-Christian testimonies are blocked.",
    termos_test_t: "Testimonies", termos_test: "Testimonies are published only after identity confirmation through the personal link sent at sign-up.",
    termos_resp_t: "Responsibility", termos_resp: "This site is a space of faith and fraternal support; it does not replace medical, psychological, legal or pastoral professional guidance.",
    versos: [
      { ref: "James 5:16", texto: "Pray for one another, that you may be healed. The effective, fervent prayer of a righteous person avails much." },
      { ref: "2 Corinthians 1:11", texto: "with the help of your prayers for us, so that many will give thanks on our behalf." },
      { ref: "Matthew 18:19", texto: "Again I say to you that if two of you agree on earth concerning anything that they ask, it will be done for them by My Father in heaven." }
    ]
  },
  es: {
    nome1: "Ora y", nome2: "Dios", nome3: "responderá",
    nome_completo: "Ora y Dios Responderá",
    titulo_pagina: "Ora y Dios Responderá — cadena de oración",
    descricao_pagina: "Cadena de oración gratuita: escribe una petición, recibe la petición de otra persona y ora por ella.",
    notice: "Aviso: tu correo y WhatsApp nunca se divulgan. Solo tu nombre de pila aparece para quien ora.",
    inicio: "Cadena de oración",
    sem_pedido_test: "Aún no tienes una petición. Usa la pestaña \"Pedir oración\" y vuelve para contar la respuesta.",
    hero: "Alguien está esperando tu oración — y alguien está orando por ti.",
    aba_pedir: "Pedir oración", aba_orar: "Orar por alguien", aba_testemunho: "Contar testimonio",
    esta_orando: "{nome} está orando por ti.",
    orei_por_este: "Oré por esta petición",
    ver_para_orar: "Ver petición para orar", ir_pedir: "Pedir oración",
    pedidos_recebidos: "Peticiones recibidas para oración",
    sem_token_orar: "Entra con tu correo para orar por alguien. La persona que pidió podrá saber que estás orando.",
    login_nota: "Escribe tu nombre y correo. Te enviamos el enlace para entrar — sin contraseña. Si no llega, revisa el spam.",
    entrar: "Entrar", sair: "Salir",
    avisos_titulo: "Recibe palabras de Cristo en tu dispositivo",
    avisos_ativar: "Activar mensajes de Cristo",
    avisos_desativar: "Desactivar mensajes",
    avisos_nota: "Una palabra bíblica al día para recordarte el amor de Cristo y fortalecer tu fe, además de recordatorios amables de las peticiones confiadas a ti. Orar siempre es voluntario — sin cobro.",
    avisos_ativo: "Mensajes de Cristo activados. Recibirás la palabra bíblica diaria y recordatorios amables.",
    avisos_inativo: "Notificaciones desactivadas.",
    avisos_indisponivel: "Este navegador no permite notificaciones. Abre el sitio en Chrome, Edge, Firefox o Safari.",
    avisos_erro_push: "No se pudo activar. En Brave: abre brave://settings/privacy, activa \"Use Google services for push messaging\" y reinicia el navegador. O usa Chrome, Edge o Firefox.",
    modal_titulo: "Una palabra de Cristo para tu día",
    modal_p1: "Nos gustaría enviar a tu dispositivo una palabra de la Biblia cada día, para recordarte el amor de Cristo y fortalecer tu fe.",
    modal_p2: "También te avisamos con cariño cuando una petición de oración se te confía — y te recordamos marcar la casilla \"Oré\", si quieres. Orar siempre es voluntario: nunca cobramos nada.",
    modal_p3: "Es gratis, sin app, sin teléfono y sin cobro. Puedes desactivarlo cuando quieras.",
    modal_aceitar: "Aceptar mensajes de Cristo",
    modal_agora_nao: "Ahora no",
    leitura_titulo: "Lectura del día", leitura_ler: "Leer la lectura", leitura_devocional: "Leer el devocional",
    leitura_marcar: "Marcar como leída", leitura_marcado: "✓ Lectura marcada",
    leitura_progresso: "{n} de 365 días leídos", leitura_biblia_completa: "Toda la Biblia en un año",
    devocional_titulo: "Devocional de hoy", leitura_sem_texto: "El texto de la lectura no está disponible temporalmente. El devocional de hoy sigue disponible.",
    musica_ativa: "Música de oración: activada", musica_inativa: "Música de oración: desactivada",
    toast_avisos_on: "Mensajes de Cristo activados en este dispositivo.",
    toast_avisos_off: "Avisos desactivados en este dispositivo.",
    calendario_abrir: "Calendario de lecturas", calendario_titulo: "Calendario de lecturas",
    calendario_hoje: "Ir a hoy",
    calendario_dica: "Toca un día para marcar o desmarcar la lectura como leída.",
    sem_token_testemunho: "Solo puedes contar la respuesta a tu propia petición. Escribe el correo que usaste al registrarte para recibir tu enlace de acceso.",
    primeiro_nome: "Nombre", email: "Correo electrónico", whatsapp: "WhatsApp",
    seu_pedido: "Tu petición",
    consent: "Autorizo compartir mi petición con otra persona, con mi nombre de pila.",
    enviar: "Enviar y recibir una petición",
    recebido: "Tu petición fue recibida.",
    nenhum_recebido: "Todavía no has recibido peticiones.",
    em_breve: "Pronto alguien orará por ti.",
    meses: ["Enero","Febrero","Marzo","Abril","Mayo","Junio","Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"],
    meus_nota: "Elige cuál de tus peticiones fue respondida, indica la fecha y cuenta lo que pasó.",
    data_resposta: "Fecha de la respuesta", link_enviado: "Si el correo está registrado, el enlace fue enviado.",
    qual_pedido: "¿Qué petición fue respondida?", escolha_pedido: "Elige una petición",
    data_invalida: "Usa la fecha en formato dd/mm/aaaa.",
    testemunho: "Testimonio", enviar_testemunho: "Enviar testimonio",
    testemunho_enviado: "Testimonio recibido.",
    testemunhos: "Testimonios", nenhum_testemunho: "Todavía no hay testimonios publicados.",
    corrente: "Cadena de oración",
    sobre: "Acerca de", privacidade: "Privacidad", termos: "Términos de uso", contato: "Contacto", voltar: "Volver",
    sobre_titulo: "Acerca del sitio",
    sobre_p1: "Ora y Dios Responderá es una cadena de oración gratuita. Escribes una petición, recibes la petición de otra persona y oras por ella — y alguien ora por ti.",
    sobre_p2: "No cobramos nada. No vendemos oración, bendición, cargo espiritual ni ningún beneficio religioso. El sitio se mantiene con anuncios, enlaces de afiliados y patrocinios, y acepta donaciones voluntarias que nunca son obligatorias.",
    sobre_p3: "Las peticiones y testimonios pasan por un filtro de contenido cristiano. Las peticiones fuera de ese estándar se transforman en oración por la conversión de la persona. Solo el nombre de pila aparece para quien ora; el correo y WhatsApp nunca se divulgan.",
    base_titulo: "Base bíblica",
    base_p1: "\"Orad unos por otros, para que seáis sanados. La oración eficaz del justo puede mucho.\" — Santiago 5:16",
    base_p2: "\"Si dos de vosotros se ponen de acuerdo en la tierra acerca de cualquier cosa que pidan, les será hecho por mi Padre que está en los cielos.\" — Mateo 18:19",
    contato_titulo: "Contacto",
    contato_p1: "Para dudas, sugerencias o para solicitar la eliminación de tus datos, escribe a:",
    contato_p2: "Respondemos lo antes posible. Nunca solicitamos datos personales por correo.",
    priv_titulo: "Política de Privacidad", priv_intro: "Esta política explica qué datos se recopilan y cómo se usan.",
    priv_dados_t: "Datos recopilados", priv_dados: "Nombre de pila, correo electrónico y WhatsApp proporcionados al registrarse; el texto de peticiones y testimonios; y la fecha de los testimonios.",
    priv_uso_t: "Cómo los usamos", priv_uso: "Para identificarte, entregar peticiones de otras personas y permitirte informar respuestas. Tu nombre de pila aparece para la persona que ora. Tu correo y WhatsApp nunca se muestran a otros usuarios.",
    priv_armaz_t: "Almacenamiento", priv_armaz: "Los datos se guardan en un repositorio privado, accesible solo para la operación del sitio. No vendemos ni compartimos datos con terceros, salvo que la ley lo exija.",
    priv_ads_t: "Anuncios", priv_ads: "Usamos servicios de publicidad (como Google AdSense) para mantener el sitio gratuito. Estos servicios pueden usar cookies para mostrar anuncios. Ningún anuncio se muestra dentro de peticiones o testimonios.",
    priv_dir_t: "Tus derechos", priv_dir: "Puedes pedir la corrección o eliminación de tus datos en cualquier momento, escribiendo a oreedeusrespondera@gmail.com.",
    termos_titulo: "Términos de Uso",
    termos_grat_t: "Gratuidad", termos_grat: "El uso es completamente gratuito. No hay suscripción, mensualidad, tarifa ni cobro por participar. No se vende ningún beneficio espiritual. Las donaciones, si se hacen, son voluntarias y nunca condicionan el acceso.",
    termos_corrente_t: "Cadena de oración", termos_corrente: "Al enviar una petición, autorizas que tu texto y tu nombre de pila se compartan con otra persona para que ore por ti. Del mismo modo, recibes peticiones de otras personas para orar. Participar en la oración es libre y sin registro de confirmación.",
    termos_conteudo_t: "Contenido", termos_conteudo: "Las peticiones y testimonios se revisan con un filtro de contenido cristiano. Las peticiones fuera de ese estándar se transforman en una oración por la conversión de la persona, para que tenga un encuentro real con Cristo. Los testimonios no cristianos se bloquean.",
    termos_test_t: "Testimonios", termos_test: "Los testimonios solo se publican tras confirmar la identidad mediante el enlace personal enviado al registrarse.",
    termos_resp_t: "Responsabilidad", termos_resp: "Este sitio es un espacio de fe y apoyo fraterno; no sustituye la orientación médica, psicológica, jurídica o pastoral profesional.",
    versos: [
      { ref: "Santiago 5:16", texto: "Oraos unos por otros, para que seáis sanados. La oración eficaz del justo puede mucho." },
      { ref: "2 Corintios 1:11", texto: "con la ayuda de vuestras oraciones por nosotros, para que muchos den gracias a Dios por nosotros." },
      { ref: "Mateo 18:19", texto: "Si dos de vosotros se ponen de acuerdo en la tierra acerca de cualquier cosa que pidan, les será hecho por mi Padre que está en los cielos." }
    ]
  }
};

let IDIOMA = "pt";
window.IDIOMA = IDIOMA;
window.IDIOMAS = IDIOMAS;

function detectarIdioma() {
  const salvo = localStorage.getItem("idioma");
  if (salvo && IDIOMAS[salvo]) return salvo;
  const nav = (navigator.language || "pt").toLowerCase();
  if (nav.startsWith("es")) return "es";
  if (nav.startsWith("en")) return "en";
  return "pt";
}

function t(chave) {
  const d = IDIOMAS[IDIOMA] || IDIOMAS.pt;
  return d[chave] !== undefined ? d[chave] : (IDIOMAS.pt[chave] !== undefined ? IDIOMAS.pt[chave] : chave);
}

function aplicarIdioma(lang) {
  IDIOMA = IDIOMAS[lang] ? lang : "pt";
  window.IDIOMA = IDIOMA;
  localStorage.setItem("idioma", IDIOMA);
  document.documentElement.lang = IDIOMA === "en" ? "en" : IDIOMA === "es" ? "es" : "pt-BR";
  document.querySelectorAll("[data-i18n]").forEach(el => {
    const v = t(el.getAttribute("data-i18n"));
    if (typeof v === "string") el.textContent = v;
  });
  document.querySelectorAll("[data-lang]").forEach(b => {
    b.classList.toggle("ativo", b.getAttribute("data-lang") === IDIOMA);
  });
  document.querySelectorAll("[data-i18n-key]").forEach(el => {
    el.textContent = IDIOMAS[IDIOMA][el.getAttribute("data-i18n-key")] || "";
  });
  // Emblema, favicon e imagem de compartilhamento também mudam de idioma.
  const icon = document.querySelector('link[rel="icon"]');
  if (icon) icon.href = "/favicon-" + IDIOMA + ".png";
  const og = document.querySelector('meta[property="og:image"]');
  if (og) og.content = location.origin + "/og-" + IDIOMA + ".png";
  document.title = t("titulo_pagina");
  const desc = document.querySelector('meta[name="description"]');
  if (desc) desc.content = t("descricao_pagina");
  const canonical = document.querySelector('link[rel="canonical"]');
  if (canonical) canonical.href = location.origin + "/?lang=" + IDIOMA;
  document.querySelectorAll("img[data-banner]").forEach(img => {
    img.src = "/faixa-" + IDIOMA + ".png";
  });
  document.querySelectorAll("img[data-logo]").forEach(img => {
    img.src = "/logo-" + IDIOMA + ".png";
  });
  document.dispatchEvent(new CustomEvent("idioma", { detail: IDIOMA }));
}

document.addEventListener("DOMContentLoaded", () => {
  aplicarIdioma(detectarIdioma());
  document.querySelectorAll("[data-lang]").forEach(b => {
    b.addEventListener("click", () => aplicarIdioma(b.getAttribute("data-lang")));
  });
});
