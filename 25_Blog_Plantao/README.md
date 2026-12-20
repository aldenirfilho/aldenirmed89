# 🩺 Blog de Plantão UTI · fonte canônica

Cada post é um arquivo Markdown em `posts/`, com frontmatter. O HTML público
(`blog-plantao/`) é gerado por `scripts_admin/build_blog_plantao.py`.

## Publicar um post novo

1. Copie `MODELO_POST.md` para `posts/AAAA-MM-DD-HHMM-slug.md`
   (a data/hora no nome só organiza a pasta; quem manda é o campo `date`).
2. Preencha o frontmatter e escreva o texto (sem dados de pacientes).
3. Salve a ilustração sem dados de pacientes em `blog-plantao/<slug>/img/capa.webp` (1200 × 675) e uma versão leve em `mini.webp` (448 × 252). Associe o slug ao texto alternativo em `blog-plantao/data/capas.json`.
4. Gere e confira as páginas.
   ```bash
   python3 scripts_admin/build_blog_plantao.py
   python3 scripts_admin/build_english_home.py
   python3 scripts_admin/build_blog_plantao.py --check
   python3 scripts_admin/build_english_home.py --check
   ```
5. Faça commit de `25_Blog_Plantao/`, `blog-plantao/` `en/index.html` e `data/editorial/registry.json`.

O gerador:
- ordena os posts do mais recente para o mais antigo;
- cria a página de cada post, o índice com busca e filtro por tags e o feed `blog-plantao/data/posts.json`;
- acrescenta os caminhos novos ao item `release-blog-plantao-uti` do registro editorial (não mexe em aprovações);
- recusa post sem campo obrigatório, com slug repetido ou com link relacionado inexistente;
- ignora posts com `publicar: nao` (para guardar uma ideia sem publicar).

## Campos do frontmatter

| Campo | Obrigatório | Exemplo |
|---|---|---|
| `title` | sim | `"Milrinona no vasoespasmo após HSA"` |
| `slug` | sim | `milrinona-vasoespasmo-hsa` (minúsculas e hífens; vira a URL) |
| `date` | sim | `2026-12-09T09:45-03:00` (com hora e fuso) |
| `tags` | sim | `[neurointensivismo, HSA, TEMI]` |
| `tema` | sim | `Neurointensivismo` |
| `nivel` | sim | `básico`, `intermediário` ou `avançado` |
| `resumo` | sim | uma ou duas frases |
| `fontes_a_verificar` | sim | lista do que ainda precisa ser conferido |
| `links_relacionados` | sim | lista `"Título \| caminho/no/repo.html"` ou URL https |
| `revisao` | não | estado da revisão médica, aparece na página |
| `publicar` | não | `nao` para guardar sem publicar (padrão: publica) |

## Markdown aceito

Títulos `##`/`###`, parágrafos, listas, tabelas, citações `>`, blocos de código
(```` ``` ````), **negrito**, *itálico*, `código` e links `[texto](url)`.
Links internos usam o caminho a partir da raiz do repositório.
