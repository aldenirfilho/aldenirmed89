# Rotina de auditoria do AldenirMed 360X

Abra [Actions → Auditoria contínua do AldenirMed 360X](https://github.com/aldenirfilho/aldenirmed89/actions/workflows/auditoria-continua-360x.yml) e selecione uma execução. O resumo mostra as verificações e as ações em ordem de prioridade. O relatório fica disponível por até 30 dias como artefato Markdown. Para uma nova leitura, escolha **Run workflow** na branch `main`. Os menus permitem selecionar um agente e filtrar a lista de ações por prioridade. Para revisar o monitor, por exemplo, escolha **visitas** e **todas**.

O GitHub Actions verifica o código em cada pull request para `main` e a cada atualização de `main`. A execução agendada para 06h43 de Fortaleza, todos os dias, e a execução manual em `main` também consultam os destinos públicos do diretório e o contador. Os horários reais podem variar. Nenhum agente faz commit, altera as páginas, envia mensagens, cria issues ou publica conteúdo.

| Agente | O que verifica |
|---|---|
| `rotas` | Rotas, aliases, manifests e consistência do registro editorial com os validadores do site. Confere também os hashes SHA-256 registrados para os dois blogs e as capas do ecossistema. |
| `capas` | Blog gerado em dia, capa WebP com texto alternativo e miniatura por post. Cada estudo em Mensagens que Importam deve ter uma entrada em `capas-estudos`, texto alternativo e SVG local aceito pelo validador. Verifica também as capas de cada atualização no Portal Vivo. Identifica cópias pelos bytes e revisa o peso das imagens. |
| `ecossistema` | Destinos 360X, ligações duplicadas ou ausentes no mapa, painel em dia, rotas internas e presença dos links no HTML mesmo sem JavaScript. |
| `acessibilidade` | Idioma, título, viewport para celular, IDs repetidos e atributo alt no HTML das páginas canônicas, posts e monitor. |
| `visitas` | Seleção de páginas, configuração e validade do arquivo diário agregado pelo mesmo código do monitor. A consulta pública verifica resposta, formato e permissão de leitura do navegador, sem incluir as contagens no relatório. |

## Como agir

1. **P1** indica inconsistência local ou agente incapaz de concluir a verificação. A execução falha. Confira o caminho e a ação indicados, atualize a fonte original e regenere os arquivos necessários.
2. **P2** pede revisão. Uma consulta externa inconclusiva, uma capa idêntica à de outro post ou um agregado defasado há mais de dois dias entram aqui. Abra os destinos no navegador e confira a origem do dado antes de alterar o cadastro.
3. **P3** propõe melhorias. Os limites iniciais de 350 KiB por capa e 80 KiB por miniatura são alertas de desempenho. Compare legibilidade no celular e tamanho do arquivo antes de recomprimir.
4. Repita a verificação, abra o resultado em um navegador e confira o fluxo de publicação independente. Um relatório limpo não atesta revisão médica, acessibilidade completa ou publicação no GitHub Pages.

## Uso local

Na raiz do checkout, com Python 3.9 ou mais recente e Node.js 20 ou mais recente, execute os comandos necessários.

```bash
python3 scripts_admin/audit_360x.py
python3 scripts_admin/audit_360x.py --agent visitas --agent ecossistema --online
python3 scripts_admin/audit_360x.py --priority P1 --json
python3 -m unittest discover -s tests -p test_audit_360x.py
```

O filtro de prioridade altera apenas a lista de ações. O código de saída continua 1 se qualquer agente selecionado registrar P1. Sem `--online`, as verificações usam apenas as fontes locais. O modo online consulta por HTTPS as páginas cadastradas dos domínios permitidos, sem seguir redirecionamentos e sem executar o JavaScript das páginas. Uma resposta direta válida não comprova a disponibilidade de recursos internos.

O estado `indisponível` do arquivo agregado diário corresponde a `unavailable` no JSON. A resposta do contador público é verificada à parte. Nenhum desses estados permite deduzir pessoas únicas nem preencher lacunas com zero. Consulte o [monitor de visitas](https://aldenirfilho.github.io/aldenirmed89/18_Centro_Tripulacao/painel-visitas.html) para avaliar os números e a cobertura disponíveis.

As verificações do site gerado permanecem no fluxo [Deploy GitHub Pages](https://github.com/aldenirfilho/aldenirmed89/actions/workflows/deploy-seguro.yml). A revisão semanal preserva o histórico e a conferência dos downloads. A rotina acima funciona sobre as fontes e não precisa de um build nem de credenciais de métricas.
