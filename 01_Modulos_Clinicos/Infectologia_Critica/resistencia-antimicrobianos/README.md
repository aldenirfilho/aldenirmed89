# Infectologia — registro científico e consulta educacional

Abra `index.html`. Módulo integrado ao AldenirMed89, com catálogo de patógenos, farmacologia, custos condicionais e leituras completas.

Pesquisa original10/10e 18/10/2026; edição31/10/2026. Prévia educacional em revisão médica, sem homologação clínica/institucional. Dados editáveis em `data/catalog.json`; fontes e correções por registro. O arquivo `sessao.html` registra o escopo científico da conversa sem dados pessoais ou instruções internas.


## Atualização de 20/12/2026

`sem-opcoes-e-custos.html` acrescenta prevenção, cuidado de adultos na UTI sem terapia ativa utilizável e simulação de custos CMED PF 20% (lista 09/12/2026). Mantém prévia educacional e revisão médica humana pendente. O catálogo de outubro e suas datas são preservados.

Dados auditáveis: `data/custos-antibacterianos-2026-12.json`; cópia JavaScript para uso local sem rede. Simulações usam centavos inteiros da caixa, sem arredondamento intermediário do preço unitário. Não recebem dados de pacientes nem calculam prescrição.

## Paradoxos do gasto e do cuidado — 20/12/2026

A âncora `sem-opcoes-e-custos.html#paradoxos` aplica o método público do Conselho dos Paradoxos à gestão do cuidado: situações para auditoria, proteção da capacidade assistencial, contraprova, denominadores e regra de pausa. Não executa um agente autônomo nem afirma ter auditado hospitais.

O comparador em `assets/paradoxos-cuidado.js` distingue consumo evitável proposto, liberação de caixa, parcela sem liberação de caixa e investimento adicional. Usa centavos inteiros e arredondamento monetário apenas nos resultados; três cenários fictícios demonstram saldo positivo, ganho sem caixa e cenário adverso. Não calcula vidas salvas, prescrição ou decisão de negar acesso. Valores ficam somente na página, sem transmissão ou armazenamento.

Síntese e fontes: `data/textos/paradoxos-cuidado-2026-12-20.md`. A razão econômica OCDE é uma estimativa internacional, não uma projeção local. Mantida a revisão médica humana pendente. Verificação: `node tests/test_paradoxos_cuidado.js` a partir da raiz do repositório.
