# -*- coding: utf-8 -*-
"""
Lista-mestre de comodidades do Raio-X farol, para imóveis de praia
(revisada em dezembro de 2026).

FAZ_DIFERENCA: o que pesa na reserva e na avaliação, por categoria. Base:
  * Airbnb, comodidades mais buscadas em 2025: piscina, estacionamento
    gratuito, Wi-Fi, ar-condicionado, cozinha, hidromassagem, máquina de
    lavar, check-in autônomo, TV e churrasqueira.
  * AirDNA: ganho de diária para carregador elétrico e imóveis com pets.
  * Vacasa e Evolve: itens de casa de praia.
  * Stays, PriceLabs, Hostfully e Vacasa: checklists de cozinha de
    temporada; abridores e utensílios pequenos são os itens que mais somem.
  * Critério 33hosts para imóveis de praia: cafeteira, itens de praia,
    secador, ferro e liquidificador são essenciais, não complementos.

AGREGAR: diferenciais não essenciais, que o proprietário não precisa comprar
para vender a estadia (itens de bebê, lazer e extras de alto custo).

REGRA FIXA DE ENXOVAL: os imóveis 33hosts não fornecem enxoval (roupa de cama,
toalhas de banho e toalhas de praia). Nunca recomendar esses itens. O caminho é
a Terra Cotton, que aluga o enxoval. O texto padrão da comodidade "Itens básicos
de praia" ("toalhas, cadeiras e guarda-sol") é escrito pelo Airbnb e não é erro
do anúncio.

No relatório, cada item recebe a situação da casa:
  FAZ_DIFERENCA -> "tem" ou "recomendado"
  AGREGAR       -> "tem", "agregar" ou "opcional"
Itens que a casa tem mas não marca no anúncio aparecem como "recomendado":
a correção, nesse caso, é só marcar no painel.
Hidromassagem só entra quando faz sentido para o imóvel.
"""

FAZ_DIFERENCA = {
    "Estrutura e conforto": [
        "Piscina",
        "Estacionamento gratuito",
        "Wi-Fi",
        "Ar-condicionado",
        "Ventilador",
        "Máquina de lavar",
        "Varal ou secadora de roupas",
        "TV",
        "Churrasqueira",
        "Área externa com mesa e cadeiras",
        "Rede",
        "Carregador para carro elétrico",
        "Aceita pets",
        "Check-in autônomo (fechadura inteligente ou cofre)",
        "Espaço de trabalho dedicado",
        "Banheira de hidromassagem",
    ],
    "Segurança": [
        "Detector de fumaça",
        "Detector de monóxido de carbono",
        "Extintor de incêndio",
        "Kit de primeiros socorros",
    ],
    "Praia": [
        "Cadeiras de praia",
        "Guarda-sol",
        "Cooler ou caixa térmica",
        "Carrinho de praia",
        "Ducha externa",
    ],
    "Cozinha": [
        "Geladeira",
        "Freezer",
        "Fogão ou cooktop",
        "Forno",
        "Micro-ondas",
        "Air fryer",
        "Coifa ou depurador",
        "Cafeteira",
        "Garrafa térmica",
        "Chaleira elétrica",
        "Liquidificador",
        "Sanduicheira ou torradeira",
        "Filtro ou purificador de água",
        "Panelas e frigideiras",
        "Pratos, talheres e copos para todos os hóspedes",
        "Xícaras e canecas",
        "Taças de vinho",
        "Abridor de vinho e de garrafa",
        "Facas afiadas e tábua de corte",
        "Utensílios de preparo (concha, escumadeira, espátula)",
        "Assadeiras e travessas",
        "Potes para guardar comida",
        "Utensílios de churrasco",
        "Mesa de jantar para todos os hóspedes",
    ],
    "Quarto e banho": [
        "Água quente",
        "Secador de cabelo",
        "Ferro de passar",
        "Cabides",
        "Cortinas blackout nos quartos",
        "Repelente elétrico ou telas nos quartos",
    ],
}

AGREGAR = [
    "Xampu, condicionador e sabonete",
    "Berço",
    "Cadeirão de bebê",
    "Banheira de bebê",
    "Livros e brinquedos infantis",
    "Brinquedos de praia (baldes e pás)",
    "Boias e brinquedos de piscina",
    "Jogos de tabuleiro e cartas",
    "Caixa de som bluetooth",
    "Bicicletas",
    "Lava-louças",
]

# Itens que nunca podem ser recomendados (regra fixa de enxoval)
PROIBIDOS = ("toalha", "roupa de cama", "lençol", "lencol", "enxoval", "fronha", "edredom", "cobertor")

# Nome na lista-mestre -> nomes que o Airbnb usa no modal "Mostrar todas as comodidades".
# Um item da lista-mestre conta como declarado se qualquer nome equivalente estiver na lista
# completa do anúncio (comparação exata ou pelo começo do nome).
SINONIMOS = {
    "Piscina": ["Piscina"],
    "Estacionamento gratuito": ["Estacionamento gratuito"],
    "Wi-Fi": ["Wi-Fi"],
    "Ar-condicionado": ["Ar-condicionado", "Ar condicionado"],
    "Ventilador": ["Ventilador de teto", "Ventiladores portáteis", "Ventilador"],
    "Máquina de lavar": ["Máquina de lavar", "Lavadora"],
    "Varal ou secadora de roupas": ["Secadora", "Varal"],
    "TV": ["TV"],
    "Churrasqueira": ["Churrasqueira"],
    "Área externa com mesa e cadeiras": ["Móveis na área externa", "Área de jantar externa"],
    "Rede": ["Rede"],
    "Carregador para carro elétrico": ["Carregador de veículos elétricos", "Carregador para veículos elétricos"],
    "Aceita pets": ["Permitido animais"],
    "Check-in autônomo (fechadura inteligente ou cofre)": ["Self check-in", "Fechadura inteligente",
                                                            "Minicofre para chaves", "Teclado numérico"],
    "Espaço de trabalho dedicado": ["Espaço de trabalho exclusivo", "Espaço de trabalho"],
    "Banheira de hidromassagem": ["Banheira de hidromassagem", "Jacuzzi"],
    "Detector de fumaça": ["Detector de fumaça", "Alarme de fumaça"],
    "Detector de monóxido de carbono": ["Detector de monóxido de carbono", "Alarme de monóxido de carbono"],
    "Extintor de incêndio": ["Extintor de incêndio"],
    "Kit de primeiros socorros": ["Kit de primeiros socorros"],
    "Cadeiras de praia": ["Itens básicos de praia"],
    "Guarda-sol": ["Itens básicos de praia"],
    "Ducha externa": ["Chuveiro externo", "Ducha externa"],
    "Geladeira": ["Refrigerador", "Geladeira"],
    "Freezer": ["Freezer"],
    "Fogão ou cooktop": ["Fogão", "Cooktop"],
    "Forno": ["Forno"],
    "Micro-ondas": ["Micro-ondas"],
    "Cafeteira": ["Cafeteira"],
    "Chaleira elétrica": ["Chaleira de água quente", "Chaleira elétrica"],
    "Liquidificador": ["Liquidificador"],
    "Sanduicheira ou torradeira": ["Torradeira", "Sanduicheira"],
    "Panelas e frigideiras": ["Itens básicos de cozinha"],
    "Pratos, talheres e copos para todos os hóspedes": ["Pratos e talheres"],
    "Xícaras e canecas": ["Pratos e talheres"],
    "Taças de vinho": ["Taças de vinho"],
    "Assadeiras e travessas": ["Assadeira"],
    "Utensílios de churrasco": ["Utensílios para churrasco"],
    "Mesa de jantar para todos os hóspedes": ["Mesa de jantar"],
    "Água quente": ["Água quente"],
    "Secador de cabelo": ["Secador de cabelo"],
    "Ferro de passar": ["Ferro de passar"],
    "Cabides": ["Cabides"],
    "Cortinas blackout nos quartos": ["Cortinas blackout"],
    "Xampu, condicionador e sabonete": ["Xampu", "Condicionador", "Sabonete para o corpo"],
    "Berço": ["Berço"],
    "Cadeirão de bebê": ["Cadeirão", "Cadeira alta"],
    "Livros e brinquedos infantis": ["Livros e brinquedos infantis"],
    "Lava-louças": ["Lava-louças"],
    "Caixa de som bluetooth": ["Sistema de som", "Caixa de som"],
    "Bicicletas": ["Bicicletas"],
    "Jogos de tabuleiro e cartas": ["Jogos de tabuleiro"],
}


def _norm(s: str) -> str:
    return " ".join(s.lower().split())


def declarado(item: str, incluidas: list) -> bool:
    """True se o item da lista-mestre aparece na lista completa de comodidades do anúncio."""
    nomes = [_norm(n) for n in SINONIMOS.get(item, [item])]
    for c in incluidas:
        cn = _norm(c)
        if any(cn == n or cn.startswith(n) for n in nomes):
            return True
    return False


def situar(incluidas: list, tem_pela_descricao=(), decisoes=None, fora=(), opcionais=None) -> dict:
    """
    Monta as listas do relatório a partir da lista completa do anúncio.
      incluidas: comodidades incluídas (coletar_anuncio.js)
      tem_pela_descricao: itens da lista-mestre que a descrição ou as fotos confirmam
      decisoes: {item da lista-mestre: texto da decisão da operação}
      fora: itens que não se aplicam a este imóvel
    """
    decisoes = decisoes or {}
    opcionais = opcionais if opcionais is not None else {
        "Livros e brinquedos infantis", "Boias e brinquedos de piscina", "Jogos de tabuleiro e cartas",
        "Caixa de som bluetooth", "Bicicletas", "Brinquedos de praia (baldes e pás)"}

    def tem(it):
        return declarado(it, incluidas) or it in tem_pela_descricao

    grupos = []
    for titulo, itens in FAZ_DIFERENCA.items():
        lista = []
        for it in itens:
            if it in fora:
                continue
            if it in decisoes:
                lista.append({"item": it, "prioridade": "decisao"})
            else:
                lista.append({"item": it, "prioridade": "tem" if tem(it) else "recomendado"})
        ordem = {"tem": 0, "recomendado": 1, "decisao": 2}
        lista.sort(key=lambda x: ordem[x["prioridade"]])
        grupos.append({"titulo": titulo, "itens": lista})
    agregar = []
    for it in AGREGAR:
        if it in fora:
            continue
        if it in decisoes:
            agregar.append({"item": it, "prioridade": "decisao"})
        elif tem(it):
            agregar.append({"item": it, "prioridade": "tem"})
        else:
            agregar.append({"item": it, "prioridade": "opcional" if it in opcionais else "agregar"})
    return {"grupos": grupos, "agregar": agregar}
