# Centro da Tripulação Antigravity

Portal estático, privacidade-first e plugável para a comunidade da missão. Ele
oferece:

- métricas **agregadas** de assinantes e visualizações gerais/por seção;
- conta por e-mail e senha por meio do Supabase Auth, quando configurado;
- assinatura diária com consentimento e cancelamento independente da conta;
- preferências de tema, idioma, avisos e perfil público opt-in;
- diretório de usuários e métricas administrativas, solicitados somente depois
  de sessão válida **e** confirmação de administrador pelo servidor;
- Portal de Escuta para agradecimento, sugestão, contribuição, informação,
  notificação, reclamação ou outra manifestação;
- manifestação anônima ou identificada, protocolo verificável e conversa
  assíncrona com a equipe;
- canal geral reservado a comentários, sugestões, pedidos, críticas e
  contribuições próprias ou devidamente autorizadas; materiais de terceiros sem
  direito/licença e dados clínicos identificáveis não devem ser enviados;
- Caderno do Idealizador privado e discreto, exibido somente quando o backend
  confirma `role=owner`, com responsabilidade editorial e verificação de
  credenciais em fluxo separado.

## Associação e audiência pública · 21/12/2026

- A primeira edição do Blog de Plantão pode ser solicitada na área de associados após a assinatura. A rotina das 19h45 de Fortaleza dá prioridade a uma postagem nova do canal. A confirmação de recebimento é voluntária.
- A busca em publicações recentes filtra títulos e seções marcadas neste dispositivo. Não altera a assinatura, a permissão de notificação nem o canal salvo.

- A associação em `#associacao` abre a área privada de associados com entrada pelo ChatGPT. A página estática envia apenas o canal como parâmetro `canal` ao abrir a área de associados. A conta com senha do Supabase é outro sistema e não gerencia esses cadastros.
- O [boletim próprio do AldenirMed 360X](https://associados-aldenirmed-360x.aldenirmed.chatgpt.site/?canal=todos#boletim) usa o Outlook e exige autorização específica após a associação. O botão do Centro abre o canal escolhido com a âncora `#boletim`. A assinatura acompanha o canal salvo e oferece um resumo diário apenas se houver novidades. Cancelar pelo site ou pelo link de cada e-mail preserva a associação. Encerrar a associação encerra também a assinatura própria. O site estático não registra e-mails nem confirma o consentimento.
- Para quem prefere uma assinatura externa sem conta no portal, o link do Simple Newsletter já leva o endereço Atom de produção do canal escolhido. Cada serviço externo gerencia suas confirmações e cancelamentos. A associação não importa nem cancela essas assinaturas. Os oito canais também aceitam leitores Atom e Blogtrottr. O GitHub permite acompanhar o boletim geral por Releases. Não se importam contatos. Não existe lista local de e-mails dos assinantes externos.
- O retorno da área de associados com `#avisos-blog`, `#avisos-todos` ou outro identificador válido pré-seleciona os assuntos sem gravar dados. É necessário tocar em Ativar avisos ou Salvar seções para aplicar a escolha.
- Na [área de associados](https://associados-aldenirmed-360x.aldenirmed.chatgpt.site/?canal=todos#aparelho) o visitante pode autorizar os avisos de seu canal por aparelho compatível, inclusive com o site fechado. No iPhone e no iPad, adicione essa área à Tela de Início e abra pelo ícone. O link do Centro só leva o canal e a âncora. Cada aparelho deve autorizar as notificações diretamente.
- Os avisos locais sem conta são opcionais, independentes e exigem uma página compatível aberta. Só essa modalidade mantém as escolhas no navegador. Use uma modalidade por aparelho para evitar alertas em dobro.
- Em **Comando**, o [painel de associados](https://associados-aldenirmed-360x.aldenirmed.chatgpt.site/admin) exige autenticação da conta titular. O painel é separado do diretório legado e mostra totais agregados. Diferencia assinaturas ativas, cancelamentos, envios aceitos pelo Outlook, devoluções e recebimentos confirmados pelo leitor. Um aceite do serviço de e-mail ou de notificações não comprova recebimento. As solicitações externas ficam separadas.
- O fluxo `avisos-360x.yml` consulta o JSON público do portal às horas cheias mais 11 e 41 minutos, após cada publicação bem-sucedida de push em `main` ou quando iniciado manualmente em `main`. Os horários podem sofrer atrasos. O acionamento manual também é real. A entrega ocorre no servidor de associados, que filtra os aparelhos inscritos. Cada execução encaminha a mesma edição pública para até oito lotes. Os lotes restantes aguardam a próxima execução. A credencial `ALDENIRMED_PUSH_DISPATCH` fica nos segredos das Ações do GitHub. Os registros só incluem contadores. Não se publica cadastro no repositório.
- A compilação gera os canais a partir do histórico em `main`. O boletim das Releases do GitHub das 19h17 de Fortaleza verifica a versão pública e só publica novidades editoriais. O disparo manual do workflow é uma simulação.
- O fechamento das 07h17 de Fortaleza usa o dia UTC anterior. Às 09h37 há uma segunda tentativa. Em ambos os horários, se o arquivo de ontem já estiver no histórico, a rotina termina antes de consultar o contador ou gravar outro relatório. O ramo `audiencia-diaria` contém somente agregados públicos por data. O monitor consulta esses dados automaticamente. O JSON de sessões e a ferramenta de CSV continuam separados, para consulta opcional.
- A métrica aproximada de alcance guarda apenas a data UTC mais recente em `aldenirmed360x:ultimo-dia-utc`, sem identificador. O evento comum é descontado do TOTAL do GoatCounter e inclui no máximo um sinal por navegador e dia em condições normais. Aba privada, vários dispositivos, bloqueios, conexões interrompidas e armazenamento compartilhado afetam a medida. A preferência de exclusão usa o sinal `skipgc` no domínio. O primeiro dia completo é 21/12/2026. Ausência do evento significa estimativa indisponível.
- A automação requer GitHub Actions com permissão de gravação nos dois fluxos específicos. Se a agenda atrasar, a próxima execução procura até duas datas sem resultado nos últimos 30 dias. A conferência manual de audiência atualiza as datas solicitadas sem alterar o site. Os feeds e o painel independem da criação de contas internas.

O fechamento usa as entradas de `routes` e `dailyRoutes` em `data/site-analytics.json`. Em `dailyGroups`, cada endereço adicional pertence a uma só seção. Os posts vêm do índice do blog. O comparativo ao vivo mantém sua lista curta de entradas. A ferramenta opcional de importação continua independente.

## Estado do sistema legado com senha (Supabase)

O repositório vem deliberadamente em `mode: "disconnected"`. Portanto:

- nenhuma conta com senha é criada ou simulada neste sistema;
- métricas de membros aparecem como `—`, não como números inventados;
- protocolos não são gerados localmente;
- somente preferências não sensíveis ficam no `localStorage`;
- token de sessão e chave de acompanhamento anônimo ficam apenas em memória;
  uma recarga encerra a sessão e a chave anônima precisa ser digitada novamente.

O arquivo `data/public-metrics.json` declara explicitamente esse estado.

### Matriz de capacidade do sistema legado com senha

| Estado | Capacidades |
|---|---|
| **Funciona agora** | Navegação entre painéis, visualização clara/escura, perfis visuais, preferências locais, layout responsivo e indicadores honestos `—` no modo desconectado. |
| **Preparado no código** | Adaptador de autenticação, perfis, assinatura, métricas, diretório, manifestações, Caderno privado, esquema SQL/RLS, gateways de envio identificado/telemetria autenticada com quota e template dry-run do boletim. Esses caminhos ainda precisam de homologação real. |
| **Bloqueado até infraestrutura segura** | Contas, e-mails, números de membros, protocolos, conversas, telemetria, diretório administrativo, documentos owner e verificação de credenciais. Gateways autenticados e quota SQL estão implementados em `supabase/`, mas não implantados. CAPTCHA, proteção anônima e provedor de e-mail permanecem pendentes. |

Idioma e notificações são preferências preparadas: ainda não traduzem este
Centro nem enviam alertas. Enquanto `enablePublicProfiles` for `false`, o opt-in
de perfil público permanece desabilitado e nenhum mural é apresentado.

Tema e perfil visual respeitam a preferência global
`antigravity:a11y:v1`: modo `light`, `dark` ou `system` e os mesmos IDs de
perfil usados pela Home. O botão **Claro/Escuro** no cabeçalho também atualiza
essa preferência compartilhada.

## Estrutura

```text
18_Centro_Tripulacao/
├── index.html
├── config.example.js
├── assets/
│   ├── app.js
│   └── styles.css
├── data/public-metrics.json
├── scripts/supabase-schema.sql
├── automation/
│   ├── send_daily_newsletter.mjs
│   ├── newsletter-workflow.example.yml
│   └── README.md
└── ATIVAR_BACKEND.md
```

## Segurança por desenho

- A senha existe apenas na variável do evento durante a chamada TLS ao
  Supabase Auth. O campo é limpo antes da requisição; ela não vai para
  `localStorage`, `sessionStorage`, logs ou banco da aplicação.
- Access token e chave anônima também não são persistidos em Web Storage.
- A `anon key` do Supabase é uma chave pública. A proteção real é RLS.
- A `service-role` ignora RLS e **jamais** pode estar em `index.html`,
  `config.js`, `app.js` ou qualquer bundle público.
- O diretório não é carregado nem renderizado até `session && isAdmin`.
- E-mail, assinatura, telemetria bruta e manifestações não são públicos.
- Perfil público é um opt-in separado e o RPC público devolve somente nome,
  atuação e data de ingresso — nunca e-mail.
- O frontend usa `textContent`/nós DOM, valida tamanhos e restringe destinos por
  allowlist. Não injeta HTML recebido do servidor.
- Manifestação anônima não pode ser listada. O acompanhamento exige protocolo e
  chave secreta, e a chave não é enviada por e-mail, persistida ou registrada
  em logs.
- Criação/consulta anônima e telemetria passam somente por Edge gateways
  allowlisted; os RPCs internos ficam revogados ao navegador.
- Nenhuma biografia, relato, currículo ou rascunho pessoal é salvo em arquivo
  estático. GitHub Pages não é um cofre; esses conteúdos pertencem somente às
  tabelas privadas com RLS.

Leia [ATIVAR_BACKEND.md](./ATIVAR_BACKEND.md) antes de conectar qualquer serviço.

## Evolução de 11/09/2026 — acesso gratuito

- `painel-visitas.html`: filtros diários, visitantes estimados por sessão e páginas acessadas; fonte indisponível nunca vira zero. JSON local importado permanece somente em memória.
- `conectar.html`: roteiro operacional progressivo para GoatCounter, Supabase Auth, associação gratuita, Portal de Escuta e boletim.
- `divulgacao.html`: textos copiáveis e lista de canais em CSV; nenhum contato ou envio é criado.
- `scripts_admin/import_goatcounter_daily.py` (na raiz): conversor local de CSV GoatCounter v2. Exclui bots/eventos e rotas fora do manifesto canônico. Deduplica sessões por dia entre páginas, remove identificadores e conserva SHA-256 da fonte. Recusa sobrescrever a saída.
- O acesso ao site permanece gratuito, sem previsão de cobrança. Nenhuma conta de infraestrutura ou rotina automática foi ativada.

O painel público lê o [contador GoatCounter](https://www.goatcounter.com/help/visitor-counter) sem credenciais. O ranking consulta as entradas declaradas em `data/site-analytics.json` e, sob demanda, as publicações em `blog-plantao/data/posts.json`. Cada período inclui o dia UTC em curso. O provedor agrega por hora com [limites inclusivos](https://github.com/arp242/goatcounter/blob/main/hit_list.go#L147-L161). Para cada dia encerrado, a série deduz a primeira hora do dia seguinte. As respostas têm cache de até quatro horas. Erro ou inconsistência não é zero. As contagens se referem a páginas e [não identificam pessoas](https://www.goatcounter.com/help/sessions).

O painel depende de um CSV real com sessões para estimar público diário. A importação local aceita CSV v2 e JSON agregado de até 5 MB. A lista de caminhos permitidos usa o manifesto, as páginas do monitor e os posts do blog. A política de scripts do painel permite apenas código do próprio site, sem coleta externa; as consultas ao contador usam parâmetros públicos independentes da importação. Ausência de coleta histórica não pode ser reconstruída. A soma entre dias é visitante-dia, nunca público único no período. O mecanismo Supabase existente continua independente: seu `pageSessionId` identifica carregamentos, não pessoas.

### Gateways autenticados implementados (ainda não implantados)

O pacote `supabase/` acrescenta duas Edge Functions e uma migração de quota. O núcleo valida a sessão real no Supabase Auth, vincula o envio ao UUID/e-mail retornado pelo provedor, exige consentimento, valida origem e limites, e aplica quota atômica por conta com HMAC rotativo por dia. Não loga corpos ou credenciais.

- `crew-manifestations`: somente submissão **identificada**, 5 por hora por conta. Leitura e respostas identificadas continuam pelos RPCs existentes protegidos por RLS.
- `crew-analytics`: somente carregamento autenticado do Centro, 60 tentativas por hora por conta, mantendo deduplicação existente por carregamento/dia. Não mede todo o público do site.
- Anônimo desativado por padrão (`enableAnonymousManifestations: false`): CAPTCHA, proteção contra abuso e homologação precisam preceder qualquer habilitação. Os gateways entregues recusam as ações anônimas.
- Não houve deploy, migração de banco nem teste com usuários reais. Consulte `supabase/README.md` e o guia público `conectar.html`.
