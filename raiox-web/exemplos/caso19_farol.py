# -*- coding: utf-8 -*-
"""
Exemplo de referência do modelo FAROL (padrão oficial, ver METODOLOGIA_FAROL.md):
Casa 3 Quartos com Piscina, Sertão de Juquehy (operação 33hosts, auto-auditoria).

Uso: python3 exemplos/caso19_farol.py <pasta_do_caso>
A pasta do caso precisa ter:
  pagina.json  (node coletar_anuncio.js <id> pagina.json)
  fotos/foto-01.jpg ... foto-14.jpg (na ordem da galeria)
O PDF é gravado na própria pasta. Para um caso novo, copie este arquivo e troque o conteúdo.
"""
import sys, os, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("CHROME_PATH", "/opt/pw-browsers/chromium")
import relatorio_farol
import comodidades

ID = "1821893999367358261"
BASE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
PAGINA = json.load(open(BASE / "pagina.json", encoding="utf-8"))          # coletar_anuncio.js
DECISOES = relatorio_farol.carregar_decisoes(ID)                         # decisoes/<id>.json
DEC_COMOD = {x["comodidade"]: x["decisao"] for x in DECISOES if x.get("comodidade")}

# Itens da lista-mestre confirmados pela descrição (não existem como comodidade no Airbnb)
TEM_DESCRICAO = {"Air fryer", "Filtro ou purificador de água", "Sanduicheira ou torradeira"}

SUG = comodidades.situar(PAGINA["comodidades"]["incluidas"], TEM_DESCRICAO, DEC_COMOD,
                         fora={"Banheira de hidromassagem"})
SUG["resumo"] = ("Comodidades que pesam na reserva de um imóvel de praia, cruzadas com a lista completa "
                 "de comodidades do anúncio. Item que a casa já tem mas não aparece no anúncio também "
                 "surge como Recomendado: nesse caso, basta marcar no painel.")

D = {
 "imovel": "Casa 3 Quartos com Piscina · Sertão de Juquehy · São Sebastião/SP",
 "tese": "O anúncio está bem configurado: descrição completa em todas as seções públicas, horários e regras claros, self check-in e câmera externa declarados. O que ainda pesa são os detectores de fumaça e monóxido ausentes, fotos repetidas na galeria e um título que abre pela localização.",
 "contexto": [
  {"campo": "Imóvel", "valor": "Casa térrea · Sertão de Juquehy · São Sebastião/SP · 1 km da praia · 120 m² em terreno de 210 m²"},
  {"campo": "Anúncio", "valor": "airbnb.com.br/rooms/1821893999367358261 · marcado como Novidade, sem avaliações públicas"},
  {"campo": "Capacidade", "valor": "10 hóspedes · 3 quartos no térreo · 8 camas · 2 banheiros e meio"},
  {"campo": "Diferenciais", "valor": "Casa térrea · piscina rasa para crianças · área gourmet com churrasqueira · self check-in"},
  {"campo": "Anfitrião", "valor": "Conta 33 Hosts · Superhost · 6 anos · 575 avaliações em outras acomodações, média 4,79"},
  {"campo": "Gestão", "valor": "Operação própria 33hosts: este relatório é uma auto-auditoria"},
 ],
 "decisoes": DECISOES,
 "titulo": {
  "atual": "Juquehy a 1 km da praia, casa térrea com piscina",
  "bairros": ["Juquehy"],
  "diferenciais": ["casa térrea", "térrea", "piscina"],
  "sugestao": "Casa térrea com piscina, Juquehy a 1 km da praia",
 },
 "comodidades_anuncio": PAGINA["comodidades"],
 "tabela": [
  {"item": "Descrição: resumo", "farol": "verde",
   "como_esta": "\"Casa térrea com piscina no Sertão de Juquehy, cercada de Mata Atlântica e a 1 km da praia.\nSão 3 quartos no térreo para até 10 pessoas (...)\nRoupa de cama e banho não inclusas: traga a sua ou alugue com a Terra Cotton.\"",
   "ideal": "Manter exatamente como está."},
  {"item": "Descrição: o espaço", "farol": "verde",
   "como_esta": "\"Esta casa foi pensada para quem busca contato com a natureza, tranquilidade e uma estadia prática em Juquehy (...)\" Segue cômodo a cômodo: equipamentos de praia, sala, cozinha, quartos, banheiros, área gourmet, estacionamento e lavanderia.",
   "ideal": "Manter exatamente como está."},
  {"item": "Descrição: acesso do hóspede", "farol": "verde",
   "como_esta": "\"O check-in é feito de forma autônoma (self check-in). Antes da chegada, você recebe todas as instruções de acesso à casa (...)\"",
   "ideal": "Manter exatamente como está."},
  {"item": "Descrição: interação com o hóspede", "farol": "nao_verificado",
   "como_esta": "Campo não aparece para o hóspede na página pública.",
   "ideal": "Conferir no painel. O texto de atendimento já aparece em Outras observações."},
  {"item": "Descrição: outras observações", "farol": "verde",
   "como_esta": "\"Enxoval: o imóvel não fornece roupa de cama e banho (...) As camas das fotos estão arrumadas apenas para demonstração.\" Também traz horários, atendimento, pets, câmera externa e quedas de energia.",
   "ideal": "Manter exatamente como está."},
  {"item": "Vizinhança", "farol": "verde",
   "como_esta": "\"A casa está localizada no Sertão de Juquehy, na Estrada Mario de Moraes, a cerca de 1 km da praia (...)\" Cita o centrinho, a cachoeira do sertão e os passeios de barco. (Onde você estará, Mostrar mais)",
   "ideal": "Manter exatamente como está."},
  {"item": "Como se locomover", "farol": "verde",
   "como_esta": "\"O ideal é vir de carro: a casa tem 2 vagas de garagem descobertas. A praia de Juquehy fica a cerca de 1 km (...) Os ônibus intermunicipais param na Rodovia Rio-Santos, na entrada de Juquehy.\"",
   "ideal": "Manter exatamente como está."},
  {"item": "Comodidades declaradas", "farol": "verde",
   "como_esta": "37 comodidades marcadas, entre elas: Piscina · Churrasqueira · Chuveiro externo · Self check-in com minicofre · Cafeteira · Ar-condicionado · Wi-Fi · Itens básicos de praia.",
   "ideal": "Manter exatamente como está."},
  {"item": "Regras da casa", "farol": "verde",
   "como_esta": "Até 10 hóspedes · Até 2 pets · Proibido fumar, inclusive vape · Sem festas ou eventos · Silêncio a partir das 21h · Regras de piscina e de saída publicadas.",
   "ideal": "Manter exatamente como está."},
  {"item": "Horários e chegada", "farol": "verde",
   "como_esta": "Check-in depois das 15:00 · Checkout antes das 10:00 · self check-in com cofre de chaves (O que você deve saber).",
   "ideal": "Manter exatamente como está."},
  {"item": "Capacidade e camas", "farol": "verde",
   "como_esta": "10 hóspedes · 3 quartos · 8 camas · 2 banheiros e meio, iguais no painel e na descrição.",
   "ideal": "Manter exatamente como está."},
  {"item": "Perfil do anfitrião", "farol": "verde",
   "como_esta": "Conta 33 Hosts · Superhost · 6 anos · 575 avaliações em outras acomodações, média 4,79 · Taxa de resposta 95%, responde em até 1 hora.",
   "ideal": "Manter exatamente como está."},
  {"item": "Avaliações", "farol": "amarelo",
   "como_esta": "Novidade · ainda sem avaliações públicas.",
   "ideal": "Três primeiras estadias com nota máxima."},
  {"item": "Reserva Imediata", "farol": "nao_verificado",
   "como_esta": "Não aparece de fora do anúncio.",
   "ideal": "Conferir no painel."},
  {"item": "Política de cancelamento", "farol": "nao_verificado",
   "como_esta": "O Airbnb só mostra a política com datas escolhidas.",
   "ideal": "Conferir no painel."},
 ],
 "fotos": {
  "resumo": "31 fotos publicadas, todas com legenda e com luz natural forte nas áreas externas. A capa já é a melhor foto da casa. O que pede ajuste: fotos repetidas, mistura de luz amarela e natural na sala e a área sob a pia à mostra na cozinha.",
  "capa": {"farol": "verde",
   "como_esta": "A capa mostra a piscina e a área gourmet, com céu azul e vegetação.",
   "ideal": "Manter a capa atual.",
   "foto_atual": 0, "foto_ideal": 0},
  "pontos": [
   {"item": "Volume da galeria", "farol": "verde",
    "como_esta": "31 fotos publicadas, todas com legenda.",
    "ideal": "Manter o volume atual."},
   {"item": "Fotos repetidas", "farol": "amarelo",
    "como_esta": "Três pares de fotos com o mesmo ângulo: fotos 7 e 8, 10 e 11, 13 e 14.",
    "ideal": "Uma foto por ângulo, com as repetidas retiradas da galeria."},
  ],
  "analise": [
   {"foto": 1, "farol": "verde",
    "legenda_atual": "Piscina e área gourmet da casa de temporada no Sertão de Juquehy",
    "tecnica": "Melhor foto da casa: céu azul, luz forte e a área de lazer inteira no quadro.",
    "legenda_ideal": "", "ajuste": ""},
   {"foto": 2, "farol": "amarelo",
    "legenda_atual": "Sala de estar com TV e vista para a vegetação",
    "tecnica": "Enquadramento estreito e poltrona vermelha cortada em primeiro plano.",
    "legenda_ideal": "", "ajuste": "Refazer na horizontal, com a sala inteira no quadro."},
   {"foto": 3, "farol": "verde",
    "legenda_atual": "Churrasqueira e bancada com pia na área gourmet",
    "tecnica": "Boa luz e composição limpa da bancada.",
    "legenda_ideal": "", "ajuste": ""},
   {"foto": 4, "farol": "verde",
    "legenda_atual": "Suíte com cama de casal, beliche e ar-condicionado, roupa de cama apenas demonstrativa",
    "tecnica": "Boa luz, mostra as camas, o ar e o ventilador de teto.",
    "legenda_ideal": "", "ajuste": ""},
   {"foto": 5, "farol": "amarelo",
    "legenda_atual": "Cozinha com geladeira, purificador de água e utensílios",
    "tecnica": "Área sob a pia aberta, com baldes e lixeira à mostra.",
    "legenda_ideal": "Cozinha com geladeira, purificador de água, cafeteira e airfryer",
    "ajuste": "Refazer com a área sob a pia fechada ou arrumada."},
   {"foto": 6, "farol": "verde",
    "legenda_atual": "Piscina pequena e rasa com deck, ideal para crianças",
    "tecnica": "Boa luz e vegetação ao fundo.",
    "legenda_ideal": "", "ajuste": ""},
   {"foto": 7, "farol": "verde",
    "legenda_atual": "Área gourmet coberta integrada à piscina",
    "tecnica": "Boa luz e profundidade, mostra sofás, mesa e piscina.",
    "legenda_ideal": "", "ajuste": ""},
   {"foto": 8, "farol": "amarelo",
    "legenda_atual": "Área gourmet com churrasqueira, sofás e mesa",
    "tecnica": "Repete o ângulo da foto 7.",
    "legenda_ideal": "", "ajuste": "Retirar da galeria ou mover para o fim."},
   {"foto": 9, "farol": "verde",
    "legenda_atual": "Área gourmet com mesa, churrasqueira e acesso à cozinha",
    "tecnica": "Boa luz e composição.",
    "legenda_ideal": "", "ajuste": ""},
   {"foto": 10, "farol": "verde",
    "legenda_atual": "Fachada da casa com quintal e garagem",
    "tecnica": "Luz forte e vegetação ao fundo; mostra o quintal amplo.",
    "legenda_ideal": "Quintal amplo com 2 vagas de garagem descobertas", "ajuste": ""},
   {"foto": 11, "farol": "amarelo",
    "legenda_atual": "Casa térrea cercada de natureza no Sertão de Juquehy",
    "tecnica": "Repete o quintal da foto 10 por outro lado.",
    "legenda_ideal": "", "ajuste": "Retirar da galeria ou mover para o fim."},
   {"foto": 12, "farol": "amarelo",
    "legenda_atual": "Sala integrada à sala de jantar",
    "tecnica": "Luz amarela das lâmpadas misturada com a luz natural, cores desiguais.",
    "legenda_ideal": "", "ajuste": "Refazer com as luzes internas apagadas e só luz natural."},
   {"foto": 13, "farol": "amarelo",
    "legenda_atual": "Sala com sofá-cama e poltronas",
    "tecnica": "Mesma mistura de luz da foto 12.",
    "legenda_ideal": "", "ajuste": "Refazer junto com a foto 12."},
   {"foto": 14, "farol": "vermelho",
    "legenda_atual": "Sala ampla com acesso aos quartos",
    "tecnica": "Foto praticamente igual à foto 13.",
    "legenda_ideal": "", "ajuste": "Retirar da galeria."},
  ],
 },
 "sugestoes": SUG,
 "desempenho": {
  "leitura": "Índice 75 de 100, calculado só com o que foi verificado. O anúncio em si está quase completo; o que puxa o índice para baixo são as comodidades, com os detectores de fumaça e monóxido ausentes e itens de cozinha que não aparecem no anúncio. A casa está na fase de estreia, sem avaliações, então a busca a mostra pelo que ela promete.",
  "destaques": [
   {"titulo": "Térrea para 10 é raro",
    "texto": "Grupos com avós e crianças pequenas evitam escadas. Todos os quartos no térreo, piscina rasa e capacidade para 10 colocam esta casa num nicho que poucas casas de Juquehy atendem."},
   {"titulo": "A janela está aberta agora",
    "texto": "O Réveillon e o Carnaval de 2027 (6 a 9 de fevereiro) são as datas de maior procura do ano no litoral norte. Um anúncio ajustado ainda em dezembro estreia em plena alta."},
   {"titulo": "O perfil vende enquanto não há avaliações",
    "texto": "A conta já soma 575 avaliações em outras casas, com média 4,79, e responde em até 1 hora. Para quem hesita diante de um anúncio novo, é esse histórico que passa confiança."},
  ],
 },
 "oferta": "Esta casa é operada pela 33hosts e este Raio-X é a auto-auditoria aplicada ao nosso próprio portfólio, com o mesmo padrão usado com proprietários parceiros. As correções entram na rotina da operação, com foco nas primeiras avaliações 5 estrelas.",
 "auto_auditoria": True,
}

if __name__ == "__main__":
    fotos = (BASE / "fotos").as_posix()
    html = relatorio_farol.render_html(D, "Dezembro de 2026", fotos, 14)
    pdf = relatorio_farol.gerar_pdf(html, BASE, BASE / "Raio-X Farol Casa 3 Quartos Piscina Juquehy.pdf")
    print("PDF:", pdf)
