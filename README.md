![Aldenir Rocha — Medicina, educação e inteligência artificial](docs_usuario/PORTFOLIO_GITHUB/banner.svg)

# AldenirMed89 · Educação médica

> Plataforma médica educacional, interativa e **continuamente alimentada**, focada em **Medicina Intensiva**, **Clínica Médica avançada**, **emergência**, **enfermaria**, **POCUS** e **preparação para provas de título (TEMI/AMIB e R3)**.

🌐 **Site público:** https://aldenirfilho.github.io/aldenirmed89/
👤 **Autoria/curadoria médica:** Dr. Aldenir Rocha — CRM-CE 16587 · RQE Clínica Médica 11846 · Mestre em Ciências da Saúde (UFC)

## 🧭 Comece por aqui

**Clínica Médica, terapia intensiva e aprendizagem acessível**, reunidas em um portal de estudo e experimentação educacional do **Projeto 360X**.

| Quero… | Acesso |
|---|---|
| Explorar a plataforma médica | [🩺 Abrir AldenirMed 360X](https://aldenirfilho.github.io/aldenirmed89/) |
| Ler o jornal do dia e as pílulas de estudo | [📰 Jornal Diário 360](https://aldenirfilho.github.io/aldenirmed89/jornal-360/) |
| Ler os Axiomas 360X do autor e baixar os e-books em PDF | [⚜️ Créditos do autor](https://aldenirfilho.github.io/aldenirmed89/creditos-autor/) |
| Usar os apps conectados (Códice 360X e FocusAI 360X) | [📱 Apps 360](https://aldenirfilho.github.io/aldenirmed89/#apps-360) · [📖 FocusAI Reader 360X](https://aldenirfilho.github.io/aldenirmed89/apps/focusai-360/) |
| Baixar e instalar apps | [⬇️ Central de downloads](https://aldenirfilho.github.io/aldenirmed89/#downloads) |
| Abrir o painel completo de projetos e conexões | [🔗 Painel integrado 360X](https://aldenirfilho.github.io/aldenirmed89/ecossistema/painel.html) |
| Conhecer os agentes e as habilidades autorais | [🤖 Catálogo visual 2026](https://aldenirfilho.github.io/aldenirmed89/ecossistema/agentes-habilidades/) |
| Conhecer as iniciativas do ecossistema | [🌐 Abrir Ecossistema 360X](https://aldenirfilho.github.io/aldenirmed89/ecossistema/) |
| Encontrar um repositório por área | [🗂️ Ver o portfólio GitHub organizado](docs_usuario/PORTFOLIO_GITHUB/README.md) |
| Conhecer o autor e os destaques | [👤 Apresentação profissional](docs_usuario/PORTFOLIO_GITHUB/PERFIL.md) |

**🛠️ Escopo:** plataforma educacional em evolução. Cada módulo informa seu estado de revisão; a publicação de código ou conteúdo não equivale a validação clínica.

---

## 📰 Jornal Diário 360 · como publicar uma nova edição

1. Copie os três PDFs da edição para `jornal-360/edicoes/` (`Jornal_Diario_360_AAAA-MM-DD.pdf`, `Pilulas_do_Dia_360_AAAA-MM-DD.pdf`, `Arcanos_360_Sessao_Extra_AAAA-MM-DD.pdf`).
2. Acrescente a edição no início de `jornal-360/data/edicoes.json` (manchetes, pílulas, Arcanos e correções).
3. Rode `python3 scripts_admin/build_jornal_360.py` — gera `jornal-360/index.html` e atualiza o bloco do jornal na página inicial.
4. O CI confere com `python3 scripts_admin/build_jornal_360.py --check`.

## ⚜️ Créditos do Autor · como acrescentar um axioma ou e-book

1. Axioma novo: acrescente o objeto no fim da lista `axiomas` de `creditos-autor/data/axiomas.json` (número seguinte, eixo do catálogo, enunciado do autor sem alteração e comentário da edição).
2. E-book novo: copie o PDF para `creditos-autor/ebooks/` e registre título, páginas, data e `sha256` em `ebooks`.
3. Rode `python3 scripts_admin/build_creditos_autor.py` — gera `creditos-autor/index.html` e atualiza o bloco de créditos da página inicial.
4. O CI confere com `python3 scripts_admin/build_creditos_autor.py --check`; registre arquivos novos em `data/editorial/registry.json`.

## ♿ Acesso rápido e manutenção

- [🍎 Instalar no Mac pelo Safari, sem bloqueio do Gatekeeper](docs_usuario/ACESSO_DOCK_MAC/)
- [🪟 Baixar o acesso rápido para Windows](downloads/Antigravity-Consultas-Windows.zip)
- [📘 Instalar no Windows sem privilégios administrativos](docs_usuario/ACESSO_WINDOWS/)
- [📱 Baixar os ícones para iPhone](downloads/Antigravity-Consultas-iPhone-Icones.zip)
- [📘 Adicionar o AldenirMed89 à Tela de Início do iPhone](docs_usuario/ACESSO_IPHONE/)
- [🧭 Alimentar cada seção e bloco do site, passo a passo](docs_usuario/ALIMENTAR_CONTEUDO_SITE/)
- [🔄 Alimentar Feed, Biblioteca, módulos e apps com segurança](docs_usuario/OPERACAO_CONTINUA/)
- [📚 Abrir a central HTML de guias](docs_usuario/)
- [🩸 Abrir Hematologia Crítica](01_Modulos_Clinicos/Hematologia_Critica/index.html)
- [🧬 Abrir Reumatologia Crítica](01_Modulos_Clinicos/Reumatologia_Critica/index.html)
- [🧠 Abrir Delirium na UTI e Enfermaria](01_Modulos_Clinicos/Delirium_UTI/index.html)
- [🧠 Abrir TCE grave — Protocolo CRASH](01_Modulos_Clinicos/TCE_Grave_CRASH/index.html)
- [🧠 Abrir AVC agudo — Turbo TEMI (isquêmico, HIC e HSA, edição 1.1 auditada)](01_Modulos_Clinicos/AVC_Turbo_TEMI/index.html)
- [🫀 Abrir RCP — Turbo TEMI 360° (prévia educacional em revisão médica)](01_Modulos_Clinicos/RCP_Turbo_TEMI/index.html)
- [🧾 Relatório da auditoria do módulo AVC (11/09/2026)](docs_usuario/AUDITORIA_AVC_TURBO_TEMI_2026-09-11.md)
- [🧭 Semiologia Neurológica: visão geral](01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/index.html)
- [📚 Semiologia Topográfica: 19 seções, 28 casos e 40 flashcards](01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/aprofundamento.html)
- [🎨 Logotipo aeroespacial: pacote macOS, iOS, Windows e Android](downloads/AldenirMed89-Identidade-Multiplataforma.zip)
- [🧪 Log consolidado da homologação do Delirium](docs_usuario/HOMOLOGACAO_DELIRIUM_UTI_2026-07-25.md)

O controle **☀️ Visualização clara** ativa a **Visualização Clara**: fundo branco real, tipografia
azul-marinho de alto contraste e acentos aeroespaciais preservados. Ela funciona
na página inicial, no modo offline, na página 404 e nos **módulos acessíveis
pela Home**: **UpDown Hub**, **Biblioteca IA**, **Calculadoras UTI**,
**RespiraSense ICU**, **RespiraCrit**, **Simulador TEMI**, **Card Feed Médico**,
**Ebooks**, **Questões Comentadas**, **Transcrições**, **POCUS**, **RenalDose**,
**SAPS 3**, **Hematologia Crítica**, **Reumatologia Crítica**, **Delirium
UTI/Enfermaria**, **TCE grave — Protocolo CRASH** e **AVC agudo — Turbo TEMI**. As três PWAs
instaláveis — **AldenirMed89**, **Card Feed Médico** e **RespiraSense ICU** — e os
atalhos de Mac, Windows e iPhone que abrem a plataforma também recebem a
preferência. A impressão e a exportação para PDF usam uma folha branca
otimizada.

Nos aplicativos destacados pela página inicial e pelo Hub de Apps, o mesmo
estado global acompanha **RespiraCrit**, **Vasoativas**, **RenalDose**,
**SAPS 3**, **Vasculites Decision**, o **Hub de Calculadoras** e as calculadoras
de **sódio/disnatremia** e **bicarbonato/albumina**. Gráficos e curvas são
redesenhados com cores próprias para o fundo branco; fórmulas, regras clínicas
e dados permanecem inalterados. Documentos, imagens e arquivos para download
mantêm sua aparência e resolução nativas.

O painel **♿** reúne o mesmo controle, texto ampliado, alto contraste, redução
de movimento, instalação PWA e os pacotes de acesso rápido. As preferências
ficam somente no navegador, sem conta, nuvem ou telemetria, e podem variar
entre aparelhos ou perfis.

O botão **Aa Leitura**, no canto inferior esquerdo de toda página pública,
abre os **📖 Modos de leitura**, que valem para o site inteiro e podem ser
combinados:

| Eixo | Opção | O que faz |
|---|---|---|
| Fonte | **OpenDyslexic** | Fonte livre (SIL OFL, servida do próprio site) com espaçamento ampliado, itálico trocado por sublinhado pontilhado e texto alinhado à esquerda |
| Formatação | **Códice** | Obsidiana, marfim e ouro do Códice 360X, títulos em versalete serifado e links em ciano orbital |
| Formatação | **Pergaminho** | Papel envelhecido, tinta sépia, serifa de livro e capitular no primeiro parágrafo |

Os modos são injetados pelo build em todo HTML público
(`scripts_admin/build_public_site.py` → `assets/reading-modes/`), atuam só na
tela (impressão e PDF não mudam), preservam imagens, vídeos, gráficos e SVG, e
mantêm contraste AAA (≥ 7:1). A preferência fica em
`localStorage["antigravity:reading-modes:v1"]` e acompanha as outras abas.

---

## 🎯 O que é este projeto

Um **acervo clínico vivo** que transforma material bruto (artigos, diretrizes, PDFs, DOCX, aulas, análises de IA) em **páginas didáticas, originais e seguras para publicação**, conectadas entre si por raciocínio clínico — não em capítulos isolados, mas em uma **rede de decisões**.

Serve a **três públicos** ao mesmo tempo:

| Público | Uso |
|---|---|
| 🩺 **O autor (plantão/UTI)** | Consulta rápida à beira-leito, condutas, doses, checklists |
| 🎓 **Estudantes e residentes** | Estudo estruturado, flashcards, questões TEMI/R3, mnemônicos |
| 🌍 **Comunidade médica** | Fonte de pesquisa aberta com potencial de monetização futura |

### Princípios editoriais
- **Prático** — feito para decisão real (prescrição, diferencial, fluxo de emergência).
- **Didático** — tabelas, algoritmos, flashcards, checklists, mnemônicos, questões comentadas.
- **TDAH-friendly** — blocos curtos, leitura visual, hierarquia clara, recuperação rápida.
- **Original e seguro** — sem cópia literal de fonte protegida; reescrita autoral.
- **Atualizável** — estrutura preparada para receber conteúdo de forma contínua.

---

## 🧱 Arquitetura real (modelo de 2 camadas)

O projeto é **estático puro** (HTML/CSS/JS), publicado no GitHub Pages. Não exige
Node no navegador; o CI usa scripts Python para gerar catálogos, validar e montar
um artefato público por allowlist.

```
┌──────────────────────────────────────────────────────────────┐
│  CAMADA 1 — FONTE CANÔNICA (Markdown-first)                    │
│  Conteúdo clínico em .md com frontmatter YAML.                 │
│  É a "verdade" de cada tema. Vive em 01_UpDown_Hub/.           │
└──────────────────────────────────────────────────────────────┘
                          │  (revisão médica obrigatória)
                          ▼
┌──────────────────────────────────────────────────────────────┐
│  CAMADA 2 — SITE ESTÁTICO PÚBLICO                              │
│  HTML/CSS/JS + apps interativos + dashboards + calculadoras.   │
│  Montado e publicado pelo workflow .github/workflows/.         │
└──────────────────────────────────────────────────────────────┘
```

> ⚠️ **O deploy é montado a partir da RAIZ do repositório** por
> `.github/workflows/deploy-seguro.yml`, que copia uma *allowlist* de pastas
> públicas para uma pasta temporária `site/` e a publica. A pasta `site/` **não
> deve ser versionada** (é regenerada a cada push).

### Fluxo de produção (pipeline oficial)

```
Material bruto (PDF/DOCX/aula/IA)
      └─▶ Biblioteca IA Engine        ← acervo indexado
            └─▶ Prompt UpDown          ← transformação autoral
                  └─▶ .md canônico     ← fonte da verdade
                        └─▶ REVISÃO MÉDICA (obrigatória)  🛡️
                              └─▶ HTML público + apps + cards
                                    └─▶ linkagem no hub + Mapa Vivo
```

---

## 🗂️ Mapa de pastas (o que é cada coisa)

| Pasta | Função | Público? |
|---|---|---|
| `index.html` | Homepage / central de comando | ✅ |
| `06_Infra_Site_E_Assets/` | **CSS, JS e data da homepage** (home-landing.*) | ✅ (assets) |
| `assets/` · `css/` · `js/` | Assets globais compartilhados | ✅ (assets) |
| `data/` | Manifests que dirigem o site: `connections.json` (Mapa Vivo D3), `topics.json`, `route_aliases.json`, `site_manifest.json` | ✅ (dados) |
| `01_UpDown_Hub/` | **UpDown Hub** — conteúdo .md canônico + leitores | ✅ |
| `02_Biblioteca_IA_Engine/` | Acervo de documentos (PDF/DOCX) com busca | ✅ |
| `03_Calculadoras_UTI/` | Hub de calculadoras de plantão | ✅ |
| `03_Calculadoras_E_Apps/` | Alias legado para calculadoras | ✅ |
| `04_Ebooks_Intensiva_Clinica/` | Ebooks, manuais e guias longos de Terapia Intensiva e Clínica Médica Interna | ✅ |
| `05_Midia_E_Feed/` | Feed de cards visuais (PWA, service worker) | ✅ |
| `07_Questoes_Comentadas/` | Questões comentadas, simulados, casos clínicos, OSCE, CSV e Anki | ✅ |
| `08_Transcricoes/` | Transcrições de aulas, vídeos, podcasts, reuniões e discussões clínicas | ✅ |
| `09_POCUS_Hub/` | POCUS/USG beira-leito: aulas, vídeos, artigos, imagens, modelos, dicas e links | ✅ |
| `01_Modulos_Clinicos/` | Módulos clínicos em HTML, incluindo **AVC agudo Turbo TEMI** (edição 1.1 auditada), **TCE grave CRASH**, **Hematologia Crítica**, **Reumatologia Crítica** e **Delirium UTI/Enfermaria** (emergências, diagnóstico difícil, ventilação e Turbo TEMI) | ✅ |
| `questoes/` | Banco de questões TEMI/R3 — rota canônica | ✅ |
| `02_Banco_Questoes_TEMI/` | Alias legado com redirect para `questoes/` | ✅ |
| `les-autoanticorpos/` | Módulo LES — autoanticorpos | ✅ |
| `apps/` · `biblioteca/` · `updown/` · `calculadoras/` · `desafios/` · `mnemonicos/` · `card-feed/` · `respirasense-icu/` | Wrappers de rota amigável/legado (redirects) | ✅ |
| `imagens/` | Galeria visual / infográficos | ✅ |
| `15_Radar_Cientifico/` | Estação Radar Diário — curadoria de novidades científicas | ✅ |
| `16_Diretorio_Medico/` | Estação Diretório Médico | ✅ |
| `17_Portal_Vivo/` | Portal Vivo — hub de publicação viva | ✅ |
| `18_Centro_Tripulacao/` | Centro da Tripulação — portal comunitário estático, privacy-first (backend em NO-GO, ver `docs_usuario/PROXIMAS_ETAPAS.md`) | ✅ |
| `19_Integridade_Editorial/` | Superfície pública da política editorial e integridade de conteúdo | ✅ |
| `20_Conheca_Aldenir/` | Canal público de reflexões/biografia do idealizador (somente conteúdo aprovado) | ✅ |
| `21_Central_Ativacao/` | Central de Ativação — roadmap operacional público | ✅ |
| `22_Microparticulas_Ativas_ACRA/` | Micropartículas Ativas ACRA — POCUS no choque | ✅ |
| `23_Cosmos_NEXUS/` | Linha de produtos/apps experimentais (ex.: Máquina Turbo TEMI 360X) | ✅ |
| `en/` | Edição em inglês (escopo parcial, em expansão por lotes) | ✅ |
| `docs_usuario/` | Guias de acesso/operação em HTML para o proprietário e usuários | ✅ |
| `data/` (raiz) | Manifests globais que já aparecem na tabela acima | ✅ |
| `admin/` | Painéis administrativos estáticos (ex.: desafios) | ✅ |
| `downloads/` | Pacotes de acesso rápido (macOS/Windows/iPhone) | ✅ |
| `macos-webapp/` · `windows/` | Fontes dos instaladores/atalhos nativos (macOS e Windows) | 🔒 NÃO (build interno) |
| `tests/` | Suíte de testes automatizados (`unittest` + `node`) usada pelo CI | 🔒 NÃO |
| `scripts/` · `scripts_admin/` | Scripts de validação, build e automação usados pelo CI | 🔒 NÃO |
| `public_site/` | **Mirror legado e obsoleto**, gerado por `scripts_admin/sync_public_site.py` (script antigo, pré-`build_public_site.py`). Não é usado pelo deploy real desde a correção documentada em `.github/workflows/deploy-seguro.yml` ("site fantasma duplicado"). Mantido apenas para não perder histórico; não deve receber edições manuais. Candidato a remoção controlada em uma tarefa dedicada. | 🔒 NÃO (legado) |
| `admin/desafios.html`, `data/_aplicados/` | Artefatos administrativos internos | 🔒 NÃO |
| — | — | — |
| `00_INBOX_ATUALIZACAO/` | **Bastidor**: entradas de IA, rascunhos, kits | 🔒 NÃO |
| `99_ARQUIVO_HISTORICO/` | Backups e histórico | 🔒 NÃO (gitignored) |
| `_SUPORTE_PROJETO/` · `docs_projeto/` | Documentação interna | 🔒 NÃO |
| `scripts_admin/` | Scripts utilitários (sync, validação) | 🔒 NÃO |
| `ANTIGRAVITY_INSTRUCTIONS.md` | **Manual operacional único do agente** | 🔒 NÃO |

### Alimentação contínua dos novos diretórios

Cada hub usa `inbox/` como **staging local privado e ignorado pelo Git**. Depois
dos gates de LGPD, licença e revisão clínica, copie somente a versão aprovada para
`public/`. A pasta `links/` recebe links externos revisados. Em seguida, rode o
scanner do próprio diretório para atualizar `data/catalogo.json`.

Formatos aceitos: PDF, EPUB/MOBI/AZW3, DOC/DOCX/RTF/Pages, XLS/XLSX/Numbers, CSV/TSV, MD/Markdown, PPT/PPTX/Keynote, TXT/SRT/VTT, HTML/HTM, APKG/Anki, imagens, vídeos, áudios e compactados.

```bash
for d in 04_Ebooks_Intensiva_Clinica 07_Questoes_Comentadas 08_Transcricoes 09_POCUS_Hub; do
  (cd "$d" && bash scan_inbox.sh)
done
```

> O nome `scan_inbox.sh` foi preservado por compatibilidade, mas o scanner atual
> lê somente `public/`. Consulte o
> [`Guia de inserção segura`](08_Documentacao_Projeto/GUIA_INSERCAO_SEGURA_DOCUMENTOS.md)
> antes de adicionar qualquer documento.

---

## 🛡️ Regras de segurança INVIOLÁVEIS

1. **Nunca expor dados de pacientes.** Todo conteúdo é anonimizado.
2. **Nunca versionar/publicar bastidores** — `inbox/`, prompts internos,
   instruções do agente e pastas `_private/`. O workflow e o portão bloqueiam
   esses arquivos no artefato público.
3. **Nunca apagar/mover** PDF, DOCX, MD, HTML, PNG, JSON ou ZIP sem autorização explícita do autor.
4. **Nenhum HTML clínico vai ao ar sem revisão médica** do Dr. Aldenir.
5. **Apoio cognitivo, não prescrição.** Toda dose/diluição exige checagem dupla no protocolo institucional local.
6. **Sem cópia literal** de fonte protegida por direitos autorais — reescrita autoral sempre.

---

## 🤖 Para o agente Antigravity / Gemini

Antes de qualquer alteração no repositório, **leia `ANTIGRAVITY_INSTRUCTIONS.md`** (manual operacional único, com o plano de manutenção em etapas, portões de autorização e regras de segurança). Esse arquivo substitui e consolida os antigos `ANTIGRAVITY_AUDIT_MAP.md` e `ANTIGRAVITY_TASK_QUEUE.md`.

---

## 📜 Licença e aviso

Conteúdo educacional autoral. **Não substitui julgamento clínico individual.** Os autores não se responsabilizam por eventos adversos decorrentes do uso. Diretrizes de referência: AMIB, Surviving Sepsis Campaign, AHA/ASA, EULAR/ACR, ADA (sempre verificar a versão vigente).

### Aplicativos com identidade por seção

A Semiologia Neurológica tem logotipo e instalação próprios. Veja o [padrão de identidade e metas para as demais seções](docs_usuario/PADRAO_APPS_POR_SECAO.md).

### AVC agudo — Turbo TEMI

`01_Modulos_Clinicos/AVC_Turbo_TEMI/` publica a edição 1.1 do módulo de AVC
isquêmico, hemorragia intracerebral e HSA: dez percursos, NIHSS item a item,
Fisher/Hunt–Hess/WFNS, ABC/2 e ICH Score, 16 roteiros de deterioração, 17 fichas,
7 casos, 25 questões, 30 flashcards e 21 figuras. A edição 1.0 passou por
auditoria independente em 11/09/2026 (relatório em `docs_usuario/`); o módulo
circula como prévia pública em revisão médica. O app **AVC Agudo** de 2025
(`01_Modulos_Clinicos/AVC_Agudo/`) permanece publicado e ligado ao novo módulo.
A fonte editável é o pacote auditado, fora do repositório; a pasta é regenerada por
`scripts_admin/gerar_modulo_avc_turbo_temi.py`.

### Semiologia

A seção `24_Semiologia/index.html` reúne Neurológica e Cardiovascular. O módulo cardiovascular traz exame clínico, 30 áudios identificados por origem, 20 casos, 49 flashcards e estudo offline. Documentação: [Semiologia](24_Semiologia/README.md) e [Cardiovascular](24_Semiologia/Cardiovascular/README.md). Conteúdo em prévia educacional, com revisão médica formal pendente.

### RCP — Turbo TEMI 360°

`01_Modulos_Clinicos/RCP_Turbo_TEMI/` reúne a sessão de reanimação cardiopulmonar
por ambiente, algoritmos interativos, medicamentos, causas reversíveis, cuidados
pós-parada, imagens e recuperação ativa. A base é AHA/ERC 2025, com corte
documental em 03/11/2026 e distinção entre diretriz, divergência, uso de resgate e
incerteza. A fonte canônica está em
`01_UpDown_Hub/content/intensiva/rcp-turbo-temi-360.md`. Publicação como **prévia
educacional em revisão médica**, sem declaração de revisão clínica humana ou
homologação institucional; doses e diluições exigem conferência no protocolo local.


