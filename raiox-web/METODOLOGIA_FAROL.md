# Raio-X do Anúncio: modelo farol (padrão oficial 33hosts)

Modelo aprovado em 10/dez/2026 e revisado no mesmo dia. Substitui o formato antigo de
18 blocos e 6 fases. Vale para todo Raio-X novo, manual ou pela automação de e-mail.

## Princípios

1. **Objetivo e direto.** O relatório mostra como o anúncio está e como deve ficar, lado
   a lado, sem análise que enche linguiça.
2. **Farol de 3 sinais que entram na nota:** Muito bom (verde, manter), Razoável
   (amarelo, dá para melhorar), Muito ruim (vermelho, corrigir primeiro).
   **Dois sinais em cinza ficam fora da nota:**
   - **Não verificado:** o que não aparece de fora do anúncio (Interação com o hóspede,
     Reserva Imediata, política de cancelamento sem datas). "Conferir no painel."
   - **Decisão da operação:** o que está em "Decisões da casa".
3. **Separar "não encontrei" de "não existe".** Só se chama algo de ausente ou em branco
   depois de procurar no lugar onde o Airbnb mostra aquele campo (ver Pipeline).
4. **Entregar o resultado, nunca a receita.** A coluna "O ideal" traz o texto pronto.
   Não explicar método, contagens, limites, percentuais de preço ou benchmarks.
   Exceção: no título, dizer qual critério falhou.
5. **Texto literal.** "Como o seu está" cita o que está escrito no anúncio. "O ideal"
   traz o texto substituto ou "Manter exatamente como está."
6. **Sem travessões, sem emojis, sem nomes de pessoas** (hóspedes, anfitriões,
   coanfitriões, equipe). Linguagem simples. Dado não confirmado: [VALIDAR].
7. **Marca:** o termo "Anfitriões profissionais" foi descontinuado e não aparece em
   nenhum material. O gerador bloqueia o PDF se ele aparecer.
8. **Estabilidade:** a mesma entrada dá o mesmo resultado. Se o anúncio não mudou entre
   duas rodadas, a avaliação não muda.

## Decisões da casa

Arquivo `decisoes/<id_do_anuncio>.json`, preenchido pela operação antes de rodar (formato
em `decisoes/README.md`). Exemplos: "Reserva Imediata desligada por escolha", "Sem
máquina de lavar", "Política Moderada", "Título aprovado".

- Aparecem como **Decisão da operação**, em cinza, num quadro na página 2.
- Não penalizam a nota e nunca viram "corrigir".
- **Cancelamento é decisão de negócio:** nunca sugerir "política flexível" como o ideal.
  No máximo, como opção, com prós e contras.

## Título

Critérios fixos (`relatorio_farol.avaliar_titulo`):
- até 50 caracteres;
- começa pelo diferencial mais forte da casa;
- cita o bairro ou a praia;
- só traz informação confirmada no anúncio (capacidade, piscina, distância, térrea etc.);
- não usa "Airbnb", clichê, termo não comprovável ("luxo", "pé na areia", "pertinho"),
  emoji nem travessão.

Regras:
- Se cumpre todos os critérios: **Muito bom, "Manter exatamente como está"**. Nenhuma
  sugestão.
- Se falha: dizer qual critério falhou e sugerir **um único título** que corrige só esse
  ponto, sem reescrever o resto. A sugestão também passa pelos critérios.
- Cada palavra da sugestão precisa ter apoio nos dados do anúncio. Nunca inventar vista,
  "pé na areia", "luxo" ou distância.
- **Título aprovado fica fixo:** entra em Decisões da casa e as rodadas seguintes não
  sugerem outro, a não ser que a casa mude (item importante novo, capacidade).

## Enxoval (regra fixa)

Os imóveis 33hosts **não fornecem enxoval**: roupa de cama, toalhas de banho e toalhas de
praia. **Nunca recomendar esses itens.** O caminho é a Terra Cotton, que aluga o enxoval.
Foto com cama posta é ilustrativa e não é defeito. O texto padrão da comodidade "Itens
básicos de praia" ("toalhas, cadeiras e guarda-sol") é escrito pelo Airbnb e não é erro do
anúncio. O gerador bloqueia o PDF se algum desses itens for recomendado.

## Estrutura do PDF

1. **Capa** full-bleed no design system 33hosts.
2. **O essencial:** tese, placar dos 3 faróis da planilha, linha "Fora da nota", legenda
   dos 5 sinais, quadro de Decisões da casa, contexto do imóvel.
3. **A planilha do anúncio** (Item, Farol, Como o seu está, O ideal). Só configuração:
   - Título (gerado pelos critérios fixos).
   - Descrição, uma linha por seção: Resumo, O espaço, Acesso do hóspede, Interação com o
     hóspede (sempre Não verificado: não aparece na página pública), Outras observações,
     Vizinhança e Como se locomover (lidas em "Onde você estará", botão "Mostrar mais").
   - Comodidades declaradas (lista completa), Regras da casa, Horários e chegada (lidos em
     "O que você deve saber"; não precisam estar na descrição), Capacidade e camas, Perfil
     do anfitrião, Avaliações, Reserva Imediata, Política de cancelamento.
   - Não entram: preço-base, itens de segurança, itens físicos da casa.
4. **Avaliações** (quando houver): notas por categoria no farol, pontos fortes e críticos.
5. **Fotografia:** capa atual x ideal (quando a capa precisa mudar), pontos gerais e
   **foto a foto**, com o número da foto na galeria, legenda atual literal, nota de luz,
   ângulo e enquadramento, legenda pronta e ajuste ("Retirar da galeria", "mover para o
   fim", "refazer").
6. **Comodidades** (lista-mestre `comodidades.py`, montada por `comodidades.situar` a
   partir da lista completa do anúncio): Já tem, Recomendado, Decisão da operação;
   "Para agregar" com Agregar e Opcional.
7. **Desempenho:** Índice Raio-X de 0 a 100, **calculado só com o que foi verificado**
   (Não verificado e Decisão ficam fora e são listados à parte), leitura de desempenho e 3
   observações novas.
8. **CTA 33hosts.** Imóvel operado pela 33hosts: `auto_auditoria: True`.

## Checagem antes de entregar (`relatorio_farol.validar`, roda sozinha)

O PDF não é gerado se houver:
- termo descontinuado ("Anfitriões profissionais");
- enxoval recomendado em qualquer lista;
- sugestão de "acrescentar" um item que já está na lista completa de comodidades, ou que
  aparece como "Já tem" em Comodidades (ex.: chuveiro externo, self check-in);
- comodidade marcada como Recomendado que já está declarada;
- política flexível como ideal de cancelamento.

Depois do PDF: capa full-bleed, zero travessões, zero emojis, zero nomes de pessoas, sem
páginas órfãs (renderizar e conferir as páginas).

## Pipeline

1. Radar do algoritmo: pesquisa rápida de mudanças do Airbnb.
2. Coleta:
   - HTML de `/rooms/<id>` (título, descrição) e `/rooms/<id>/photos` (legendas);
   - `node coletar_anuncio.js <id> pagina.json`: lista completa de comodidades, "Onde você
     estará" (Vizinhança e Como se locomover), "O que você deve saber" (horários, método de
     check-in, segurança, cancelamento), regras da casa e dados de resposta do anfitrião;
   - `node coletar_avaliacoes.js <id> avaliacoes.json` quando houver avaliações;
   - fotos em `?im_w=960`, na ordem da galeria (`fotos/foto-NN.jpg`).
3. `secoes_descricao.secoes_completas(html, pagina)` para as seções da descrição.
4. `decisoes/<id>.json`, se existir.
5. Leitura visual de todas as fotos baixadas.
6. Montar o caso seguindo `exemplos/caso19_farol.py` e gerar com
   `relatorio_farol.render_html` + `gerar_pdf` (`CHROME_PATH=/opt/pw-browsers/chromium`).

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

O placar do e-mail é o da planilha do anúncio (página 2 do PDF), sem os itens fora da nota.
