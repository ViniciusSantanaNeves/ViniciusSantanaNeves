# Decisões da casa

Um arquivo por anúncio: `<id_do_anuncio>.json`, preenchido pela operação antes de rodar o Raio-X.
O que está aqui aparece como "Decisão da operação" (cinza), não penaliza a nota e não vira "corrigir".

Cada decisão:
- `item`: nome curto da decisão
- `decisao`: o texto que aparece no relatório
- `linha`: item da planilha afetado (por exemplo "Reserva Imediata", "Política de cancelamento", "Título"), ou null
- `comodidade`: item da lista-mestre (comodidades.py) afetado, por exemplo "Máquina de lavar", ou null

Título aprovado: `{"item": "Título", "decisao": "Aprovado em <data>", "linha": "Título", "comodidade": null}`.
Com isso, as próximas rodadas não sugerem outro título, a não ser que a casa mude.
