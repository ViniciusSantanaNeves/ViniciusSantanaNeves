# -*- coding: utf-8 -*-
"""
Exemplo de referência do modelo FAROL (padrão oficial, ver METODOLOGIA_FAROL.md):
caso 20, Casa 4 Quartos com Piscina Aquecida, Juquehy.

Uso: python3 exemplos/caso20_farol.py <pasta_do_caso>
A pasta do caso precisa ter fotos/foto-01.jpg ... foto-14.jpg; o PDF é gravado nela.
Para um caso novo, copie este arquivo e troque o conteúdo de D.
"""
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("CHROME_PATH", "/opt/pw-browsers/chromium")
import relatorio_farol


import comodidades

# Itens que o anúncio declara hoje (comodidades marcadas e descrição)
TEM = {
    "Piscina", "Estacionamento gratuito", "Wi-Fi", "Ar-condicionado", "Máquina de lavar", "TV",
    "Churrasqueira", "Área externa com mesa e cadeiras", "Rede", "Carregador para carro elétrico",
    "Aceita pets", "Cadeiras de praia", "Guarda-sol", "Cooler ou caixa térmica", "Freezer",
    "Fogão ou cooktop", "Forno", "Micro-ondas", "Liquidificador", "Panelas e frigideiras",
    "Pratos, talheres e copos para todos os hóspedes", "Assadeiras e travessas",
    "Utensílios de churrasco", "Mesa de jantar para todos os hóspedes", "Água quente",
}
# Não se aplica a esta casa (piscina já é aquecida)
FORA = {"Banheira de hidromassagem"}
OPCIONAL = {"Livros e brinquedos infantis", "Boias e brinquedos de piscina", "Jogos de tabuleiro e cartas",
            "Caixa de som bluetooth", "Bicicletas", "Brinquedos de praia (baldes e pás)"}


def _comodidades_caso():
    grupos = []
    for titulo, itens in comodidades.FAZ_DIFERENCA.items():
        lista = [{"item": it, "prioridade": "tem" if it in TEM else "recomendado"}
                 for it in itens if it not in FORA]
        lista.sort(key=lambda x: x["prioridade"] != "tem")
        grupos.append({"titulo": titulo, "itens": lista})
    agregar = [{"item": it, "prioridade": "tem" if it in TEM else ("opcional" if it in OPCIONAL else "agregar")}
               for it in comodidades.AGREGAR]
    return {
        "resumo": "Comodidades que pesam na reserva de um imóvel de praia, cruzadas com o que esta casa declara no anúncio. Item que a casa já tem mas não aparece no anúncio também surge como Recomendado: nesse caso, basta marcar no painel.",
        "grupos": grupos,
        "agregar": agregar,
    }


D = {
 "imovel": "Casa 4 Quartos com Piscina Aquecida · Juquehy · São Sebastião/SP",
 "tese": "O anúncio tem o melhor texto e as regras mais maduras do portfólio, mas estreia escondendo seus dois diferenciais mais raros (piscina aquecida e carregador para carro elétrico) e com detectores de segurança marcados como ausentes. Corrigir vitrine e segurança destrava o resto.",
 "contexto": [
  {"campo": "Imóvel", "valor": "Casa de dois pisos · Juquehy · São Sebastião/SP · 1,3 km da praia (16 minutos a pé)"},
  {"campo": "Anúncio", "valor": "airbnb.com.br/rooms/1835595122792365563 · marcado como Novidade, sem avaliações públicas"},
  {"campo": "Capacidade", "valor": "7 hóspedes · 4 quartos com ar-condicionado · 4 camas · 3 banheiros e meio"},
  {"campo": "Diferenciais", "valor": "Piscina privativa aquecida · garagem com carregador para carro elétrico · área gourmet coberta"},
  {"campo": "Anfitrião", "valor": "Conta 33 Hosts · selo Superhost · 6 anos hospedando"},
  {"campo": "Gestão", "valor": "Operação própria 33hosts: este relatório é uma auto-auditoria"},
 ],
 "tabela": [
  {"item": "Título", "farol": "amarelo",
   "como_esta": "\"Juquehy · Piscina aquecida e carregador veicular\"",
   "ideal": "\"Piscina Aquecida e Área Gourmet em Juquehy\""},
  {"item": "Descrição: resumo", "farol": "verde",
   "como_esta": "\"Casa com piscina privativa aquecida e área gourmet com churrasqueira em Juquehy, a 1,3 km da praia (16 minutos a pé).\nSão 4 quartos com ar-condicionado para até 7 hóspedes, 1 suíte com varanda, 3 banheiros e 1 lavabo, sala e cozinha integrada. (...)\nEnxoval não incluso, com aluguel pela Terra Cotton.\"",
   "ideal": "Manter exatamente como está."},
  {"item": "Descrição: o espaço", "farol": "verde",
   "como_esta": "\"Área gourmet\nCoberta e integrada à piscina, com churrasqueira, pia e bancada, mesa de madeira com cadeiras, rede, geladeira de bebidas e lavabo. (...)\" Segue cômodo a cômodo: piscina, sala, cozinha, quartos, banheiros, praia e estrutura.",
   "ideal": "Manter exatamente como está."},
  {"item": "Descrição: acesso do hóspede", "farol": "verde",
   "como_esta": "\"A casa inteira é só do seu grupo, incluindo a piscina e a área gourmet. O check-in é a partir das 16h e o check-out até as 10h. (...) A garagem coberta comporta 1 carro e tem carregador para carro elétrico.\"",
   "ideal": "Manter exatamente como está."},
  {"item": "Descrição: interação com o hóspede", "farol": "vermelho",
   "como_esta": "Seção em branco.",
   "ideal": "\"A casa é administrada pela 33hosts. Nosso atendimento é pelo chat da plataforma da sua reserva, todos os dias. Enviamos as orientações de chegada antes da data e seguimos à disposição durante toda a estadia.\""},
  {"item": "Descrição: outras observações", "farol": "amarelo",
   "como_esta": "\"(...) Faxina extra durante a estadia pode ser pedida pelo chat da plataforma da sua reserva, com taxa sob consulta.\"",
   "ideal": "Trocar a última frase por: \"Faxina extra durante a estadia pode ser pedida pelo chat da plataforma da sua reserva, por R$ [valor].\" Restante: manter."},
  {"item": "Descrição: vizinhança", "farol": "vermelho",
   "como_esta": "Seção em branco.",
   "ideal": "\"A casa fica em rua residencial de Juquehy, a 1,3 km da praia. Juquehy tem uma das faixas de areia mais extensas do litoral norte, com quiosques e restaurantes na orla, além de padaria, mercado e farmácia a poucos minutos de carro.\""},
  {"item": "Descrição: como se locomover", "farol": "vermelho",
   "como_esta": "Seção em branco.",
   "ideal": "\"O carro é o jeito mais prático de aproveitar Juquehy e as praias vizinhas, como Barra do Una, Barra do Sahy e Boiçucanga. A garagem comporta 1 carro e tem carregador para carro elétrico. Até a praia são cerca de 16 minutos a pé.\""},
  {"item": "Comodidades declaradas", "farol": "amarelo",
   "como_esta": "Piscina · Churrasqueira · Carregador de veículos elétricos · Ar-condicionado · Wi-Fi · Máquina de lavar · Água quente · Itens básicos de praia, e mais 22 itens marcados.",
   "ideal": "Acrescentar à lista: Coifa · Geladeira de bebidas."},
  {"item": "Regras da casa", "farol": "verde",
   "como_esta": "Proibido fumar · Até 2 pets, com taxa · Enxoval não incluso, com aluguel pela Terra Cotton · Acesso restrito a quem reservou.",
   "ideal": "Manter exatamente como está."},
  {"item": "Horários e chegada", "farol": "verde",
   "como_esta": "Check-in: a partir das 16h. Check-out: até as 10h.",
   "ideal": "Manter exatamente como está."},
  {"item": "Capacidade e camas", "farol": "verde",
   "como_esta": "7 hóspedes · 4 quartos · 4 camas · 3 banheiros e meio, iguais no painel, no texto e nas fotos.",
   "ideal": "Manter exatamente como está."},
  {"item": "Perfil do anfitrião", "farol": "verde",
   "como_esta": "Conta 33 Hosts · Superhost · 6 anos hospedando.",
   "ideal": "Manter exatamente como está."},
  {"item": "Avaliações", "farol": "amarelo",
   "como_esta": "Novidade · ainda sem avaliações públicas.",
   "ideal": "Cinco primeiras estadias com nota máxima e selo Guest Favorites ativo."},
  {"item": "Reserva Imediata", "farol": "amarelo",
   "como_esta": "Não confirmada na coleta externa. Conferir no painel.",
   "ideal": "Reserva Imediata ativa."},
  {"item": "Política de cancelamento", "farol": "amarelo",
   "como_esta": "Não visível na coleta externa. Conferir no painel.",
   "ideal": "Política flexível publicada no anúncio."},
 ],
 "fotos": {
  "resumo": "44 fotos publicadas, todas com legenda e boa luz. O que pede ajuste: a capa não mostra o principal ativo da casa, o quarto 2 precisa ser refeito e algumas legendas deixam de citar os diferenciais.",
  "capa": {"farol": "vermelho",
   "como_esta": "A capa mostra a sala de estar: foto boa, mas não a mais impressionante da casa.",
   "ideal": "A foto da piscina aquecida com rede e área gourmet ao fundo, que já existe na galeria (ao lado).",
   "foto_atual": 1, "foto_ideal": 3},
  "pontos": [
   {"item": "Volume da galeria", "farol": "verde",
    "como_esta": "44 fotos publicadas, todas com legenda.",
    "ideal": "Manter o volume atual."},
   {"item": "Luz das fotos", "farol": "verde",
    "como_esta": "Fotos claras, com luz natural e ambientes bem iluminados.",
    "ideal": "Manter o padrão de luz."},
  ],
  "analise": [
   {"foto": 1, "farol": "amarelo",
    "legenda_atual": "Sala de estar com TV e escada para o piso superior",
    "tecnica": "Boa luz. Sofás cobertos com mantas e grande-angular que distorce as bordas.",
    "legenda_ideal": "Sala integrada à sala de jantar, com TV e ventilador de teto",
    "ajuste": "Refazer com os sofás sem mantas."},
   {"foto": 2, "farol": "verde",
    "legenda_atual": "Área gourmet coberta com churrasqueira, pia e mesa",
    "tecnica": "Boa luz e composição. Mostra pergolado, coifa e adega.",
    "legenda_ideal": "Área gourmet coberta com churrasqueira, coifa, geladeira de bebidas e mesa",
    "ajuste": ""},
   {"foto": 3, "farol": "amarelo",
    "legenda_atual": "Piscina privativa com a área gourmet ao fundo",
    "tecnica": "Melhor foto da casa: luz, céu e montanha ao fundo. A legenda não cita o aquecimento nem a rede.",
    "legenda_ideal": "Piscina privativa aquecida, com rede e área gourmet ao fundo",
    "ajuste": "Usar como capa."},
   {"foto": 4, "farol": "verde",
    "legenda_atual": "Suíte com cama de casal, ar-condicionado e porta para a varanda",
    "tecnica": "Boa luz, ângulo de canto que mostra o quarto inteiro.",
    "legenda_ideal": "", "ajuste": ""},
   {"foto": 5, "farol": "verde",
    "legenda_atual": "Banheiro da suíte com box de vidro",
    "tecnica": "Boa luz e enquadramento da bancada e do box.",
    "legenda_ideal": "Banheiro da suíte com bancada de mármore e box de vidro",
    "ajuste": ""},
   {"foto": 6, "farol": "amarelo",
    "legenda_atual": "Fachada da casa com portão da garagem",
    "tecnica": "Céu nublado e fiação no topo do quadro; a casa fica pequena na foto.",
    "legenda_ideal": "Fachada da casa com garagem coberta e carregador para carro elétrico",
    "ajuste": "Refazer em dia de sol, com a casa ocupando o quadro."},
   {"foto": 7, "farol": "verde",
    "legenda_atual": "Suíte com cama de casal e banheiro privativo",
    "tecnica": "Boa luz e profundidade, mostra quarto e banheiro juntos.",
    "legenda_ideal": "", "ajuste": ""},
   {"foto": 8, "farol": "amarelo",
    "legenda_atual": "Suíte com acesso ao banheiro privativo",
    "tecnica": "Câmera baixa e cama cortada no quadro; repete o ambiente da foto anterior.",
    "legenda_ideal": "",
    "ajuste": "Refazer com a cama inteira no quadro ou retirar da galeria."},
   {"foto": 9, "farol": "amarelo",
    "legenda_atual": "Varanda da suíte com vista para a montanha",
    "tecnica": "Fiação e telhados vizinhos dominam o quadro; a montanha fica no fundo.",
    "legenda_ideal": "Varanda da suíte com vista para a Serra do Mar",
    "ajuste": "Reenquadrar para a montanha e mover para o fim da galeria."},
   {"foto": 10, "farol": "verde",
    "legenda_atual": "Suíte com cama de casal e porta para a varanda",
    "tecnica": "Boa luz e vista verde pela porta da varanda.",
    "legenda_ideal": "", "ajuste": ""},
   {"foto": 11, "farol": "amarelo",
    "legenda_atual": "Corredor do piso superior",
    "tecnica": "Foto de passagem, sem valor de venda no início da galeria.",
    "legenda_ideal": "Corredor do piso superior com acesso aos quartos",
    "ajuste": "Mover para o fim da galeria."},
   {"foto": 12, "farol": "verde",
    "legenda_atual": "Banheiro social com box de vidro",
    "tecnica": "Boa luz e enquadramento.",
    "legenda_ideal": "", "ajuste": ""},
   {"foto": 13, "farol": "vermelho",
    "legenda_atual": "Quarto 2 com cama de casal e ar-condicionado",
    "tecnica": "Câmera alta e torta, quarto vazio, sem cabeceira e com cama sem arrumação.",
    "legenda_ideal": "",
    "ajuste": "Refazer depois de instalar cabeceira e arrumar a cama."},
   {"foto": 14, "farol": "amarelo",
    "legenda_atual": "Quarto 2 com armário embutido",
    "tecnica": "Cama cortada no quadro e ambiente sem decoração.",
    "legenda_ideal": "",
    "ajuste": "Refazer junto com a foto anterior."},
  ],
 },
 "sugestoes": _comodidades_caso(),
 "desempenho": {
  "leitura": "Índice 58 de 100. A casa está na fase de estreia, sem avaliações, e por isso a busca hoje a mostra pelo que ela promete, não pelo que já entregou. A base é boa; o índice baixo vem de itens de correção rápida, e a área que mais pesa é Comodidades, onde boa parte do que falta é só marcar no anúncio o que a casa já tem.",
  "destaques": [
   {"titulo": "A baixa temporada é a sua alta",
    "texto": "De abril a novembro a água das piscinas sem aquecimento esfria e elas perdem uso. Com piscina aquecida, esta casa continua competitiva justamente nos meses em que o litoral norte mais disputa hóspedes."},
   {"titulo": "A janela está aberta agora",
    "texto": "O Réveillon e o Carnaval de 2027 (6 a 9 de fevereiro) são as datas de maior procura do ano no litoral norte. Um anúncio ajustado ainda em dezembro estreia em plena alta, com o maior volume de buscas."},
   {"titulo": "O carregador resolve a volta",
    "texto": "Juquehy fica a cerca de 170 km de São Paulo, o principal mercado emissor. Para quem viaja de carro elétrico, sair com a bateria cheia é o que viabiliza o fim de semana, e poucas casas na região oferecem isso."},
  ],
 },
 "oferta": "O Raio-X do Anúncio é uma metodologia própria da 33hosts, aplicada imóvel a imóvel com o mesmo rigor que usamos na operação que mantemos no litoral norte. Cada linha deste relatório já está pronta para ser aplicada. O que transforma isso em reservas e avaliações é a execução e o acompanhamento das primeiras estadias, e é aí que a 33hosts entra.",
}

if __name__ == "__main__":
    base = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
    fotos = (base / "fotos").as_posix()
    html = relatorio_farol.render_html(D, "Dezembro de 2026", fotos, 14)
    pdf = relatorio_farol.gerar_pdf(html, base, base / "Raio-X Farol Casa 4 Quartos Juquehy.pdf")
    print("PDF:", pdf)
