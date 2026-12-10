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

Enxoval não entra nestas listas: foto com cama posta é ilustrativa e a
cobrança é só o aviso na descrição (ver relatorio_farol).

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
        "Toalhas de praia",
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
