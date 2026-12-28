# Changelog — RespiraSense ICU

## v3.4.0

- Versão em inglês em `en/`, gerada da página em português por `scripts_admin/build_english_respira.py`: mesmas contas, só o texto muda.
- Botão de troca de idioma e uso offline nas duas línguas.

## v3.3.0

- Campo vazio deixa de contar como zero: acabam os falsos alertas de choque e hipoxemia.
- Pplat, VT ou Ppico igual a zero contam como não medidos; ΔP usa a PEEP total.
- SARA só é classificada com os critérios clínicos marcados.
- Tabela de PEEP alta corrigida em FiO₂ 60% e 70% (20 cmH₂O).
- Simulador em regime estável, com PRVC desacelerado, PEEP correta na expiração e auto-PEEP em cmH₂O.
- Potência mecânica com fórmula própria em PCV e PRVC.
- Nova aba: ajuste no ventilador VG70 e FR para a PaCO₂ alvo.

## v3.0.0-antigravity

- Conversão consolidada para módulo HTML estático.
- Adicionado Service Worker para funcionamento offline.
- Adicionado PWA manifest completo com ícones.
- Adicionado botão de instalação PWA.
- Adicionado status online/offline.
- Adicionado manifesto modular para integração com homepage.
- Adicionados snippets de integração para homepage.
- Adicionado prompt pronto para Google Antigravity.
- Mantida compatibilidade GitHub Pages.

## v2.0 original

- App Streamlit com banco SQLite local, snapshots, auditoria, validação, gasometria, VM protetora e simulador.
