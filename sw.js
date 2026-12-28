"use strict";

const CACHE_PREFIX = "antigravity-root-";
const CACHE_NAME = `${CACHE_PREFIX}v74`;
// Índices mutáveis precisam refletir o último acervo, mantendo fallback offline.
const LIBRARY_MANIFEST_PATHS = new Set([
  "biblioteca_catalogo.json",
  "biblioteca_documentos_manifest.json",
  "biblioteca_previews.json",
  "biblioteca_brain_connections.json",
  "biblioteca_inbox_manifest_auto.json",
  "biblioteca_taxonomia_temas.json",
  "livros_360x_publicacao.json"
].map((filename) => new URL(
  `./02_Biblioteca_IA_Engine/data/${filename}`,
  self.registration.scope
).pathname));
const STUDY_CATALOG_PATHS = new Set([
  "./data/mnemonicos.json", "./data/desafios.json", "./data/study-search.json",
  "./questoes/data/hub_qbanks.js"
].map(relative => new URL(relative, self.registration.scope).pathname));
const TEMI_800_PAGE = "./questoes/temi_800_imagens_questoes.html";
const SHELL_ASSETS = [
  "./assets/icons/360x-v1/favicon.ico",
  "./assets/icons/360x-v1/icon-32.png",
  "./assets/icons/360x-v1/icon-64.png",
  "./assets/icons/360x-v1/icon-192.png",
  "./assets/icons/360x-v1/icon-512.png",
  "./assets/icons/360x-v1/icon-1024.png",
  "./assets/icons/360x-v1/apple-touch-icon-180.png",
  "./assets/icons/360x-v1/apple-touch-icon-167.png",
  "./assets/icons/360x-v1/apple-touch-icon-152.png",
  "./assets/icons/360x-v1/apple-touch-icon-120.png",

  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/icons/neuro-64.png",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/icons/neuro-192.png",

  "./",
  "./index.html",
  "./offline.html",
  "./manifest.webmanifest",
  "./assets/aldenirmed89-mystic.css",
  "./assets/home-360x.css",
  "./assets/home-360x.js",
  "./assets/home-fluida.css",
  "./assets/home-fluida.js",
  "./assets/site-navigation.js",
  "./assets/site-navigation.css",
  "./assets/digital-focus.css",
  "./assets/digital-focus.js",
  "./assets/brand-360x/identity.css",
  "./assets/brand-360x/codice-aeroespacial.css",
  "./assets/brand-360x/logo-360x.webp",
  "./ecossistema/index.html",
  "./ecossistema/assets/styles.css?v=turbo-360x-20261228",
  "./ecossistema/assets/app.js?v=20261228",
  "./canal/index.html",
  "./canal/data/aulas.json",
  "./assets/icons/aldenirmed89-aerospace-orbital-192.png",
  "./ecossistema/painel.html",
  "./ecossistema/assets/painel.css",
  "./ecossistema/assets/painel.js",
  "./ecossistema/mapa.html",
  "./ecossistema/assets/mapa.css",
  "./ecossistema/assets/mapa.js",
  "./ecossistema/assets/mapa-theme.js",
  "./ecossistema/data/mapa-conexoes.json",
  "./ecossistema/data/sites-360x.json",
  "./ecossistema/data/catalog.json",
  "./assets/site-analytics.css",
  "./assets/site-analytics.js",
  "./assets/daily-reach.js",
  "./18_Centro_Tripulacao/assets/associacao.css",
  "./18_Centro_Tripulacao/assets/associacao.css?v=71",
  "./18_Centro_Tripulacao/assets/associacao.js",
  "./18_Centro_Tripulacao/assets/associacao.js?v=71",
  "./18_Centro_Tripulacao/assets/automatic-report.js",
  "./assets/reading-modes/reading-modes.css",
  "./assets/reading-modes/reading-modes.js",
  "./assets/fonts/opendyslexic/OpenDyslexic-Regular.woff2",
  "./assets/fonts/opendyslexic/OpenDyslexic-Bold.woff2",
  "./assets/brand-360x/aldenirmed-360x-launch-card.png",
  "./assets/brand-360x/aldenirmed-360x-mark.svg",
  "./assets/brand-360x/icons/aldenirmed-360x-192.png",
  "./assets/icons/antigravity-consultas-192.png",
  "./assets/icons/antigravity-consultas-512.png",
  "./assets/icons/apple-touch-icon.png",
  "./favicon.ico"
];
const WARM_ASSETS = [
  "./data/site-analytics.json",
  "./blog-plantao/data/posts.json",
  "./blog-plantao/data/posts.en.json",
  "./01_Modulos_Clinicos/Bacterias_Super_Resistentes/index.html",
  "./01_Modulos_Clinicos/Bacterias_Super_Resistentes/assets/styles.css",
  "./01_Modulos_Clinicos/Bacterias_Super_Resistentes/assets/app.js",
  "./01_Modulos_Clinicos/Bacterias_Super_Resistentes/assets/theme-bootstrap.js",
  "./questoes/temi_integrado_2026_questoes.html",
  "./questoes/data/qbank_temi_integrado_2026.js",

  "./18_Centro_Tripulacao/painel-visitas.html",
  "./18_Centro_Tripulacao/conectar.html",
  "./18_Centro_Tripulacao/divulgacao.html",
  "./18_Centro_Tripulacao/assets/daily-metrics-core.js",
  "./18_Centro_Tripulacao/assets/daily-metrics.js",
  "./18_Centro_Tripulacao/assets/visit-counter.js",
  "./18_Centro_Tripulacao/assets/daily-metrics-core.js?v=20261218",
  "./18_Centro_Tripulacao/assets/daily-metrics.js?v=20261218",
  "./18_Centro_Tripulacao/assets/share.js",
  "./18_Centro_Tripulacao/data/daily-visits.json",
  "./02_Biblioteca_IA_Engine/data/biblioteca_ingestao_20260911.json",
  "./02_Biblioteca_IA_Engine/assets/local-folders.mjs?v=7de1bbf2284d29e5",
  "./02_Biblioteca_IA_Engine/assets/private-study-schema.mjs?v=56324c4420b8ed2a",
  "./02_Biblioteca_IA_Engine/assets/private-study-engine.mjs?v=1a98da03f270c5fd",
  "./02_Biblioteca_IA_Engine/assets/private-study-ui.mjs?v=90f86f65a178b569",
  "./02_Biblioteca_IA_Engine/assets/private-study.css?v=360d5fb4c1c17fd4",
  "./01_Modulos_Clinicos/Pneumologia_Critica/protocolos-2026/app.mjs?v=9ab7b28347a122c1",
  "./01_Modulos_Clinicos/Pneumologia_Critica/protocolos-2026/learning.mjs?v=1d8f5c49faf603b5",
  "./01_Modulos_Clinicos/Pneumologia_Critica/protocolos-2026/private-study-bridge.mjs?v=8aa33cebb3d4054f",
  "./02_Biblioteca_IA_Engine/assets/trilhas-clinicas/manifest.json",
  "./02_Biblioteca_IA_Engine/assets/trilhas-clinicas/renal-turbo-360x.webp",
  "./02_Biblioteca_IA_Engine/assets/trilhas-clinicas/ventilacao-turbo-360x.webp",
  "./02_Biblioteca_IA_Engine/assets/trilhas-clinicas/sepse-turbo-360x.webp",
  "./02_Biblioteca_IA_Engine/assets/trilhas-clinicas/micoses-turbo-360x.webp",
  "./02_Biblioteca_IA_Engine/assets/trilhas-clinicas/igg4-turbo-360x.webp",
  "./02_Biblioteca_IA_Engine/assets/trilhas-clinicas/tb-turbo-360x.webp",
  "./02_Biblioteca_IA_Engine/assets/clinical-study-sections.css?v=4207c6d6b4f2f03a",
  "./02_Biblioteca_IA_Engine/assets/clinical-study-sections.mjs?v=81301204b5e92a88",
  "./02_Biblioteca_IA_Engine/assets/clinical-study-topics.mjs?v=d54403641ae6b147",
  "./02_Biblioteca_IA_Engine/index.html",

  "./24_Semiologia/index.html",
  "./24_Semiologia/assets/semio.css",
  "./24_Semiologia/assets/theme.js",
  "./24_Semiologia/Cardiovascular/index.html",
  "./24_Semiologia/Cardiovascular/assets/app.js",
  "./24_Semiologia/Cardiovascular/data/course.js",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/icons/neuro-180.png",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/neuro-app.css",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/neuro-app.js",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/manifest.webmanifest",

  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/aprofundamento.css?v=1.1.4",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/aprofundamento.js?v=1.1.3",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/atlas-estudo.js?v=1.1.3",
  "./01_Modulos_Clinicos/Neuro_Semiologia_Topografica/index.html",
  "./01_Modulos_Clinicos/Neuro_Semiologia_Topografica/redirect.js",
  "./data/site_manifest.json",
  "./ecossistema/assets/styles.css",
  "./ecossistema/assets/app.js",
  "./15_Radar_Cientifico/index.html",
  "./15_Radar_Cientifico/data/radar.js",
  "./15_Radar_Cientifico/data/radar-history.json",
  "./16_Diretorio_Medico/index.html",
  "./16_Diretorio_Medico/data/sites.js",
  "./17_Portal_Vivo/index.html",
  "./17_Portal_Vivo/data/posts.js",
  "./17_Portal_Vivo/data/posts.json",
  "./17_Portal_Vivo/data/publication-history.json",
  "./18_Centro_Tripulacao/index.html",
  "./18_Centro_Tripulacao/config.example.js",
  "./18_Centro_Tripulacao/assets/app.js",
  "./18_Centro_Tripulacao/assets/app.js?v=71",
  "./18_Centro_Tripulacao/assets/styles.css",
  "./18_Centro_Tripulacao/data/public-metrics.json",
  "./19_Integridade_Editorial/index.html",
  "./19_Integridade_Editorial/data/revision-log.json",
  "./19_Integridade_Editorial/data/legal-sources.json",
  "./19_Integridade_Editorial/DOCUMENTACAO_PROTETIVA.md",
  "./19_Integridade_Editorial/CHECKLIST_PUBLICACAO.md",
  "./19_Integridade_Editorial/PROTOCOLO_INCIDENTES.md",
  "./20_Conheca_Aldenir/index.html",
  "./20_Conheca_Aldenir/config.js",
  "./20_Conheca_Aldenir/assets/styles.css",
  "./20_Conheca_Aldenir/assets/app.js",
  "./20_Conheca_Aldenir/data/content/public-documents.json",
  "./20_Conheca_Aldenir/data/content/public-feed.json",
  "./21_Central_Ativacao/index.html",
  "./21_Central_Ativacao/assets/app.js",
  "./21_Central_Ativacao/assets/styles.css",
  "./21_Central_Ativacao/data/roadmap.json",
  "./22_Microparticulas_Ativas_ACRA/index.html",
  "./22_Microparticulas_Ativas_ACRA/assets/theme-bootstrap.js",
  "./22_Microparticulas_Ativas_ACRA/assets/styles.css",
  "./22_Microparticulas_Ativas_ACRA/assets/app.js",
  "./22_Microparticulas_Ativas_ACRA/assets/visuals/pocus-choque-mapa-acra-v1.jpg",
  "./22_Microparticulas_Ativas_ACRA/assets/visuals/real-pocus-ccby/ausencia-sliding-barcode.jpg",
  "./22_Microparticulas_Ativas_ACRA/assets/visuals/real-pocus-ccby/choque-cardiogenico-ve-b-lines.jpg",
  "./22_Microparticulas_Ativas_ACRA/assets/visuals/real-pocus-ccby/choque-obstrutivo-vd-dilatado.jpg",
  "./22_Microparticulas_Ativas_ACRA/assets/visuals/real-pocus-ccby/derrame-pericardico-swinging-heart.jpg",
  "./22_Microparticulas_Ativas_ACRA/assets/visuals/real-pocus-ccby/expansao/efast-morrison-normal-hemoperitonio.jpg",
  "./22_Microparticulas_Ativas_ACRA/assets/visuals/real-pocus-ccby/expansao/fluido-doppler-carotideo-seriado.jpg",
  "./22_Microparticulas_Ativas_ACRA/assets/visuals/real-pocus-ccby/expansao/pulmao-padroes-essenciais.jpg",
  "./22_Microparticulas_Ativas_ACRA/assets/visuals/real-pocus-ccby/expansao/tvp-veia-femoral-nao-compressivel.jpg",
  "./22_Microparticulas_Ativas_ACRA/data/pocus-choque-acra.json",
  "./22_Microparticulas_Ativas_ACRA/data/ios-widget-formats.json",
  "./22_Microparticulas_Ativas_ACRA/data/visual-assets.json",
  "./22_Microparticulas_Ativas_ACRA/module.manifest.json",
  "./assets/editorial-attribution.css",
  "./data/editorial/editorial-provenance.json",
  "./data/theme-catalog.json",
  "./en/index.html",
  "./en/assets/theme.css",
  "./en/assets/theme.js",
  "./en/radar/index.html",
  "./en/radar/app.js",
  "./en/radar/radar.css",
  "./en/radar/data/radar.en.js",
  "./01_Modulos_Clinicos/Hematologia_Critica/index.html",
  "./01_Modulos_Clinicos/Hematologia_Critica/assets/app.js",
  "./01_Modulos_Clinicos/Hematologia_Critica/assets/styles.css",
  "./01_Modulos_Clinicos/Hematologia_Critica/data/catalog.js",
  "./01_Modulos_Clinicos/Reumatologia_Critica/index.html",
  "./01_Modulos_Clinicos/Reumatologia_Critica/assets/theme.css",
  "./01_Modulos_Clinicos/Reumatologia_Critica/data/catalog.js",
  "./01_Modulos_Clinicos/Sepse_Choque_Septico/index.html",
  "./01_Modulos_Clinicos/Sepse_Choque_Septico/assets/styles.css",
  "./01_Modulos_Clinicos/Sepse_Choque_Septico/assets/theme-bootstrap.js",
  "./01_Modulos_Clinicos/Sepse_Choque_Septico/assets/visual-runtime.js",
  "./01_Modulos_Clinicos/Sepse_Choque_Septico/assets/acra-runtime.js",
  "./01_Modulos_Clinicos/Sepse_Choque_Septico/assets/acra-controller.js",
  "./01_Modulos_Clinicos/Sepse_Choque_Septico/assets/app.js",
  "./01_Modulos_Clinicos/Sepse_Choque_Septico/data/catalog.js",
  "./01_Modulos_Clinicos/Sepse_Choque_Septico/data/acra-bundle.js",
  "./01_Modulos_Clinicos/Infectologia_Critica/index.html",
  "./01_Modulos_Clinicos/Infectologia_Critica/data/catalog.js",
  "./01_Modulos_Clinicos/Infectologia_Critica/resistencia-antimicrobianos/index.html",
  "./01_Modulos_Clinicos/Infectologia_Critica/resistencia-antimicrobianos/resistencia.html",
  "./01_Modulos_Clinicos/Infectologia_Critica/resistencia-antimicrobianos/fungos-virus-prions.html",
  "./01_Modulos_Clinicos/Infectologia_Critica/resistencia-antimicrobianos/farmacologia.html",
  "./01_Modulos_Clinicos/Infectologia_Critica/resistencia-antimicrobianos/sessao.html",
  "./01_Modulos_Clinicos/Infectologia_Critica/resistencia-antimicrobianos/data/catalog.js",
  "./01_Modulos_Clinicos/Infectologia_Critica/resistencia-antimicrobianos/assets/app.js",
  "./01_Modulos_Clinicos/Infectologia_Critica/resistencia-antimicrobianos/assets/theme-bootstrap.js",
  "./01_Modulos_Clinicos/Infectologia_Critica/resistencia-antimicrobianos/assets/styles.css",
  "./01_Modulos_Clinicos/Pneumologia_Critica/index.html",
  "./01_Modulos_Clinicos/Pneumologia_Critica/data/catalog.js",
  "./01_Modulos_Clinicos/Hepatite_Alcool_Associada/index.html",
  "./01_Modulos_Clinicos/Hepatite_Alcool_Associada/styles.css",
  "./01_Modulos_Clinicos/Hepatite_Alcool_Associada/app.js",
  "./01_Modulos_Clinicos/Hepatite_Alcool_Associada/module.manifest.json",
  "./01_Modulos_Clinicos/TCE_Grave_CRASH/index.html",
  "./01_Modulos_Clinicos/TCE_Grave_CRASH/assets/styles.css",
  "./01_Modulos_Clinicos/TCE_Grave_CRASH/assets/app.js",
  "./01_Modulos_Clinicos/TCE_Grave_CRASH/data/catalog.js",
  "./01_Modulos_Clinicos/TCE_Grave_CRASH/data/visual-assets.json",
  "./01_Modulos_Clinicos/TCE_Grave_CRASH/module.manifest.json",
  "./01_Modulos_Clinicos/TCE_Grave_CRASH/CHECKLIST_OPERACIONAL.md",
  "./01_Modulos_Clinicos/AVC_Turbo_TEMI/index.html",
  "./01_Modulos_Clinicos/AVC_Turbo_TEMI/assets/style.css",
  "./01_Modulos_Clinicos/AVC_Turbo_TEMI/assets/app.js",
  "./01_Modulos_Clinicos/AVC_Turbo_TEMI/assets/data.js",
  "./01_Modulos_Clinicos/AVC_Turbo_TEMI/assets/nihss.js",
  "./01_Modulos_Clinicos/AVC_Turbo_TEMI/assets/tools.js",
  "./01_Modulos_Clinicos/AVC_Turbo_TEMI/assets/images/21_compartimentos_vetor.svg",
  "./01_Modulos_Clinicos/AVC_Turbo_TEMI/data/visual-assets.json",
  "./01_Modulos_Clinicos/AVC_Turbo_TEMI/module.manifest.json",
  "./01_Modulos_Clinicos/AVC_Turbo_TEMI/CHECKLIST_OPERACIONAL.md",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/index.html",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/aprofundamento.html",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/aprofundamento.css",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/theme-bootstrap.js?v=1.1.3",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/aprofundamento.js",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/atlas-estudo.js",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/styles.css",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/app.js",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/assets/theme-bootstrap.js",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/data/content.js",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/data/visual-assets.json",
  "./01_Modulos_Clinicos/Semiologia_Neurologica_Topografica/module.manifest.json",
  "./01_Modulos_Clinicos/Dermatologia_Critica/index.html",
  "./01_Modulos_Clinicos/Dermatologia_Critica/assets/styles.css",
  "./01_Modulos_Clinicos/Dermatologia_Critica/assets/app.js",
  "./01_Modulos_Clinicos/Dermatologia_Critica/data/catalog.js",
  "./01_Modulos_Clinicos/Sindrome_Coronariana_Aguda/index.html",
  "./01_Modulos_Clinicos/Sindrome_Coronariana_Aguda/assets/styles.css",
  "./01_Modulos_Clinicos/Sindrome_Coronariana_Aguda/assets/app.js",
  "./01_Modulos_Clinicos/Sindrome_Coronariana_Aguda/data/catalog.js",
  "./01_Modulos_Clinicos/Emergencias_Cardiopulmonares/index.html",
  "./01_Modulos_Clinicos/Emergencias_Cardiopulmonares/assets/styles.css",
  "./01_Modulos_Clinicos/Emergencias_Cardiopulmonares/assets/app.js",
  "./01_Modulos_Clinicos/Emergencias_Cardiopulmonares/data/catalog.js",
  "./01_Modulos_Clinicos/Almanaque_ECG/index.html",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/styles.css",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/app.js",
  "./01_Modulos_Clinicos/Almanaque_ECG/data/catalog.js",
  "./01_Modulos_Clinicos/Almanaque_ECG/data/catalog-31-60.js",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/01_ecg_normal.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/02_iam_anterior_extenso.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/03_infarto_posterior.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/04_pericardite_aguda.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/05_hipercalemia.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/06_hipocalemia.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/07_bav_total.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/08_hipotermia_osborn.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/09_torsades_de_pointes.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/10_sobrecarga_vd_tep.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/11_bav_primeiro_grau.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/12_bav_mobitz_i.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/13_bav_mobitz_ii.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/14_bloqueio_ramo_direito.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/15_bloqueio_ramo_esquerdo.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/16_sgarbossa_modificado.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/17_padrao_wellens.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/18_padrao_de_winter.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/19_repolarizacao_precoce.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/20_hipercalcemia.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/21_hipocalcemia.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/22_hipomagnesemia.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/23_hipermagnesemia.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/24_fibrilacao_atrial.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/25_flutter_atrial.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/26_tsv_regular.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/27_pre_excitacao_wpw.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/28_taquicardia_ventricular.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/29_brugada_tipo_1.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/30_tamponamento_alternancia.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/31_bradicardia_sinusal.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/32_taquicardia_sinusal.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/33_pausa_sinusal.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/34_ritmo_juncional.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/35_ritmo_idioventricular_acelerado.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/36_fibrilacao_ventricular.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/37_assistolia.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/38_atividade_eletrica_sem_pulso.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/39_tv_polimorfica_qt_normal.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/40_fa_pre_excitada.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/41_taquicardia_atrial_multifocal.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/42_extrassistoles_ventriculares_r_sobre_t.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/43_iam_inferior.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/44_infarto_ventriculo_direito.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/45_iam_lateral.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/46_isquemia_subendocardica_dinamica.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/47_st_depressao_difusa_avr.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/48_ondas_t_hiperagudas.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/49_bloqueio_fascicular_anterior.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/50_bloqueio_fascicular_posterior.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/51_bloqueio_bifascicular.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/52_bloqueio_ramo_alternante.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/53_bav_alto_grau_2_para_1.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/54_marcapasso_captura_adequada.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/55_falha_captura_marcapasso.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/56_falha_sensibilidade_marcapasso.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/57_efeito_digitalico.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/58_bloqueio_canal_sodio.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/59_qt_longo_adquirido.png",
  "./01_Modulos_Clinicos/Almanaque_ECG/assets/images/60_ondas_t_cerebrais.png",
  "./01_Modulos_Clinicos/_shared_critical/assets/critical.css",
  "./01_Modulos_Clinicos/_shared_critical/assets/critical-theme.js",
  "./01_Modulos_Clinicos/_shared_critical/assets/critical.js",
  "./mnemonicos/index.html",
  "./mnemonicos/styles.css",
  "./mnemonicos/app.js",
  "./mnemonicos/app.js?v=15c088af9f9bedc8",
  "./mnemonicos/styles.css?v=1c3ed9280a087243",
  "./data/mnemonicos.json?v=20261102",
  "./assets/js/study-search-core.mjs",
  "./data/study-search.json",
  "./questoes/explorar.html",
  "./questoes/assets/study-search.css",
  "./questoes/assets/study-search.mjs",
  "./questoes/temi_novembro_2026_questoes.html",
  "./questoes/data/qbank_temi_novembro_2026.js",
  TEMI_800_PAGE,
  "./questoes/assets/temi800-figuras.js",
  "./questoes/temi_simulado_2026.html",
  "./questoes/assets/temi-simulado-2026.css?v=2",
  "./questoes/assets/temi-simulado-2026.js",
  "./questoes/data/qbank_temi_800_2026.js",
  "./docs_usuario/index.html",
  "./docs_usuario/guide-reader.css",
  "./docs_usuario/guide-reader.js",
  "./docs_usuario/OPERACAO_CONTINUA/index.html",
  "./docs_usuario/OPERACAO_CONTINUA.md",
  "./docs_usuario/ALIMENTAR_CONTEUDO_SITE/index.html",
  "./docs_usuario/ALIMENTAR_CONTEUDO_SITE.md",
  "./docs_usuario/ROTINA_DIARIA_30_MIN/index.html",
  "./docs_usuario/ROTINA_DIARIA_30_MIN.md",
  "./docs_usuario/RADAR_CIENTIFICO_OPERACAO/index.html",
  "./docs_usuario/RADAR_CIENTIFICO_OPERACAO.md",
  "./docs_usuario/PORTAL_VIVO_PUBLICACAO/index.html",
  "./docs_usuario/PORTAL_VIVO_PUBLICACAO.md",
  "./docs_usuario/CENTRO_TRIPULACAO/index.html",
  "./docs_usuario/CENTRO_TRIPULACAO.md",
  "./docs_usuario/PROXIMAS_ETAPAS/index.html",
  "./docs_usuario/PROXIMAS_ETAPAS.md",
  "./docs_usuario/ACESSO_DOCK_MAC/index.html",
  "./docs_usuario/ACESSO_DOCK_MAC.md",
  "./docs_usuario/ACESSO_WINDOWS/index.html",
  "./docs_usuario/ACESSO_WINDOWS.md",
  "./docs_usuario/ACESSO_IPHONE/index.html",
  "./docs_usuario/ACESSO_IPHONE.md"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    (async () => {
      const cache = await caches.open(CACHE_NAME);
      // Revalidar o núcleo nesta versão, inclusive nomes de arquivo sem versão.
      const core = SHELL_ASSETS.map(path =>
        new Request(new URL(path, self.registration.scope), { cache: "reload" })
      );
      await cache.addAll(core);
      await Promise.allSettled(
        WARM_ASSETS.map((asset) => cache.add(asset))
      );
      await self.skipWaiting();
    })()
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    (async () => {
      const keys = await caches.keys();
      await Promise.all(
        keys
          .filter((key) => key.startsWith(CACHE_PREFIX) && key !== CACHE_NAME)
          .map((key) => caches.delete(key))
      );
      await self.clients.claim();
    })()
  );
});

// Falhas locais de armazenamento não devem descartar uma resposta válida da rede.
async function saveResponse(request, response) {
  try {
    const cache = await caches.open(CACHE_NAME);
    await cache.put(request, response.clone());
  } catch (_) {
    // Sem espaço ou acesso ao armazenamento. A resposta original segue para a página.
  }
}

async function cachedResponse(request) {
  try {
    const cache = await caches.open(CACHE_NAME);
    return await cache.match(request);
  } catch (_) {
    return undefined;
  }
}

async function networkFirst(request, url) {
  try {
    const response = await fetch(request);
    // Consultas e identificadores pertencem à navegação, não às chaves do cache.
    if (response.ok && !url.search) await saveResponse(request, response);
    return response;
  } catch (error) {
    // O navegador mantém a consulta para a página estática aplicar os filtros.
    const page = new URL(url.href);
    page.search = "";
    page.hash = "";
    const cached = await cachedResponse(page.href);
    if (cached) return cached;
    if (page.pathname.endsWith("/")) {
      const index = await cachedResponse(new URL("index.html", page).href);
      if (index) return index;
    }
    const offline = await cachedResponse("./offline.html");
    if (offline) return offline;
    throw error;
  }
}

async function cacheFirst(request) {
  if (request.headers.has("range")) return fetch(request);
  const cached = await cachedResponse(request);
  if (cached) return cached;

  const response = await fetch(request);
  if (response.ok && response.type === "basic") await saveResponse(request, response);
  return response;
}

function networkOnlyDownload(request) {
  return fetch(new Request(request, { cache: "no-store" }));
}

async function freshManifest(request) {
  try {
    const response = await fetch(request, { cache: "no-store" });
    if (!response.ok) throw new Error("Manifest unavailable");
    await saveResponse(request, response);
    return response;
  } catch (error) {
    const cached = await cachedResponse(request);
    if (cached) return cached;
    throw error; // A manifest request must never receive the HTML offline page.
  }
}

self.addEventListener("notificationclick", (event) => {
  if (event.notification.tag !== "aldenirmed360x-novidades") return;
  event.notification.close();
  const destination = new URL("18_Centro_Tripulacao/#associacao", self.registration.scope);
  event.waitUntil(self.clients.openWindow(destination.href));
});

self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET") return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  if (url.pathname.endsWith("/manifest.webmanifest") ||
      url.pathname.endsWith("/15_Radar_Cientifico/data/radar.js") ||
      url.pathname.endsWith("/15_Radar_Cientifico/data/radar-history.json") ||
      url.pathname.endsWith("/data/site-analytics.json") ||
      url.pathname.startsWith(new URL("18_Centro_Tripulacao/feeds/", self.registration.scope).pathname) ||
      url.pathname.endsWith("/canal/data/aulas.json") ||
      url.pathname.endsWith("/blog-plantao/data/posts.json") ||
      url.pathname.endsWith("/blog-plantao/data/posts.en.json") ||
      url.pathname.endsWith("/18_Centro_Tripulacao/data/daily-visits.json") ||
      url.pathname.endsWith("/18_Centro_Tripulacao/data/public-metrics.json") ||
      (url.pathname.endsWith("/ecossistema/data/catalog.json") ||
       url.pathname.endsWith("/ecossistema/data/sites-360x.json") ||
       url.pathname.endsWith("/ecossistema/data/mapa-conexoes.json")) ||
      LIBRARY_MANIFEST_PATHS.has(url.pathname) ||
      STUDY_CATALOG_PATHS.has(url.pathname)) {
    event.respondWith(freshManifest(request));
    return;
  }

  const downloadsPath = new URL("./downloads/", self.registration.scope).pathname;
  if (url.pathname.startsWith(downloadsPath)) {
    event.respondWith(networkOnlyDownload(request));
    return;
  }

  if (request.mode === "navigate") {
    event.respondWith(networkFirst(request, url));
    return;
  }

  event.respondWith(cacheFirst(request));
});

