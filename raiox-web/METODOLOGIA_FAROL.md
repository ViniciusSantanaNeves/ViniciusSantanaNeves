# Raio-X do Anúncio: modelo farol (padrão oficial 33hosts)

Modelo aprovado em 10/dez/2026. Substitui o formato antigo de 18 blocos e 6 fases.
Vale para todo Raio-X novo, manual ou pela automação de e-mail.

## Princípios

1. **Objetivo e direto.** Nada de análise que "enche linguiça". O relatório mostra
   como o anúncio está e como deve ficar, lado a lado.
2. **Farol de 3 sinais, nunca 4:** Muito bom (verde, manter), Razoável (amarelo,
   dá para melhorar), Muito ruim (vermelho, corrigir primeiro). Item que não aparece
   no anúncio público entra como Razoável, com "conferir no painel".
3. **Entregar o resultado, nunca a receita.** A coluna "O ideal" traz o texto pronto
   (título para colar, legenda redigida, seção da descrição escrita). Não explicar
   método, fórmula, contagem de caracteres, limites, percentuais de preço ou
   benchmarks. A receita é ativo da 33hosts.
4. **Texto literal.** "Como o seu está" cita exatamente o que está escrito no anúncio,
   entre aspas. "O ideal" traz exatamente o texto substituto, ou "Manter exatamente
   como está."
5. **Sem travessões, sem emojis, sem nomes de pessoas** (hóspedes, anfitriões,
   equipe). Linguagem simples. Dado não confirmado: [VALIDAR].

## Estrutura do PDF

1. **Capa** full-bleed no design system 33hosts.
2. **O essencial:** tese em 2 a 4 linhas, placar dos 3 faróis da planilha, legenda
   do farol, contexto do imóvel.
3. **A planilha do anúncio** (colunas Item, Farol, Como o seu está, O ideal). Só
   configuração do anúncio:
   - Título
   - Descrição, uma linha por seção do editor: Resumo, O espaço, Acesso do hóspede,
     Interação com o hóspede, Outras observações, Vizinhança, Como se locomover
     (extraídas por `secoes_descricao.py`). Seção em branco: farol vermelho e texto
     pronto no ideal.
   - Comodidades declaradas, Regras da casa, Horários e chegada, Capacidade e camas,
     Perfil do anfitrião, Avaliações, Reserva Imediata, Política de cancelamento.
   - Não entram: preço-base, itens de segurança, itens físicos da casa.
4. **Avaliações** (só quando o anúncio tem avaliações; coleta por
   `coletar_avaliacoes.js`): nota geral, notas por categoria no farol (4,9 ou mais
   verde, 4,7 a 4,89 amarelo, abaixo de 4,7 vermelho), pontos fortes (ponto e trecho
   dos hóspedes) e pontos críticos (trecho na coluna "Como o seu está", correção ou
   item a incluir em "O ideal"). Trechos sem nomes de pessoas.
5. **Fotografia, análise à parte:**
   - Capa atual x capa ideal (duas imagens lado a lado).
   - Pontos gerais (foto de capa, volume, luz).
   - **Foto a foto:** miniatura, farol, legenda atual literal (do tour de fotos) com
     nota de luz, ângulo e enquadramento, e em "O ideal" a legenda pronta para colar
     (ou "Manter legenda.") mais o ajuste da foto. Sem legenda: escrever a partir da
     leitura da foto.
   - Foto com cama posta é ilustrativa e não é defeito.
6. **Comodidades: o que faz diferença na reserva.** Grade só com item e selo, sem
   explicar o porquê. Base: lista-mestre `comodidades.py`, por categoria (Estrutura
   e conforto, Segurança, Praia, Cozinha, Quarto e banho). Selos: Já tem (verde) ou
   Recomendado (vermelho). Item que a casa tem mas não marca no anúncio aparece como
   Recomendado (basta marcar no painel).
   **Para agregar:** diferenciais não essenciais (itens de bebê, kit de banho,
   lazer, lava-louças). Selos: Já tem, Agregar (amarelo), Opcional (cinza).
7. **Desempenho:** Índice Raio-X de 0 a 100 (média de Anúncio, Fotos e Comodidades,
   calculada dos faróis), leitura de 2 a 3 frases sobre como o imóvel deve estar
   indo e 3 observações novas que não aparecem no resto do relatório (temporada,
   mercado emissor, diferencial competitivo, risco).
8. **CTA 33hosts:** "Este relatório é o começo. O resultado vem com a 33hosts."
   Leitura guiada de 20 minutos, implementação, novo Raio-X em 90 dias, convite para
   responder o e-mail. Sem plano de ação 30/60/90 (o relatório já diz o que fazer
   linha a linha). Imóvel operado pela 33hosts: parágrafo adaptado como
   auto-auditoria.

## Regras de conteúdo

- **Enxoval** não é item de compra. Só se cobra, na linha da descrição, o aviso de
  enxoval não incluso com aluguel pela parceira, quando ele faltar.
- **Itens de segurança** (detectores, extintor, primeiros socorros) ficam em
  Comodidades, não na planilha.
- **Cafeteira, secador, ferro, liquidificador e itens de praia** fazem diferença
  (não são "agregar").
- Imóveis de praia: lista completa de praia e de cozinha sempre presente.

## Pipeline

1. Radar do algoritmo: pesquisa rápida de mudanças do Airbnb antes de cada Raio-X.
2. Coleta: HTML de `/rooms/<id>` (título, comodidades, regras, descrição),
   `/rooms/<id>/photos` (legendas das fotos), fotos em `?im_w=960`,
   `node coletar_avaliacoes.js <id> <saida.json>` quando houver avaliações.
3. `python3 secoes_descricao.py <html>` para as seções da descrição.
4. Leitura visual de todas as fotos baixadas.
5. Montar o dicionário seguindo `exemplos/caso20_farol.py` e gerar com
   `relatorio_farol.render_html` + `relatorio_farol.gerar_pdf`
   (`CHROME_PATH=/opt/pw-browsers/chromium`).
6. QA: capa full-bleed, zero travessões, zero emojis, zero nomes de pessoas, sem
   páginas órfãs (renderizar e conferir as páginas).

Dependências: `python3 -m pip install -q cffi cryptography markdown pypdf pypdfium2 pillow`.

## E-mail de resposta

```
Olá!

Segue em anexo o Raio-X do Anúncio completo da casa <nome do pedido>.

Índice Raio-X: <N> de 100.
Resumo do farol: <X> itens muito bons, <Y> razoáveis e <Z> muito ruins.

Os três pontos de maior impacto:
1. ...
2. ...
3. ...

Na última página está o próximo passo: uma leitura guiada de 20 minutos com nosso
especialista. É só responder este e-mail com o melhor dia e horário.

Equipe 33hosts
```

O placar do e-mail é o da planilha do anúncio (página 2 do PDF).
