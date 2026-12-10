# -*- coding: utf-8 -*-
"""
Lista-mestre de comodidades do Raio-X farol (pesquisa de dezembro de 2026).

FAZ_DIFERENCA: o que pesa na decisão de reserva. Base:
  * Airbnb, comodidades mais buscadas em 2025: piscina, estacionamento
    gratuito, Wi-Fi, ar-condicionado, cozinha, hidromassagem, máquina de
    lavar, check-in autônomo, TV e churrasqueira.
  * AirDNA: ganho de diária medido para carregador de carro elétrico e
    imóveis que aceitam pets.
  * Airbnb Brasil: buscas por espaço de trabalho ligadas a trabalho remoto.
  * Vacasa e Evolve: itens de casa de praia (ducha externa, itens de praia,
    área externa equipada).
  * Detectores: o Airbnb exibe na página o aviso de ausência.
  * Cafeteira: critério da 33hosts.

AGREGAR: itens pessoais e complementos que somam, mas não decidem a reserva
sozinhos. Base: Stays (presença em anúncios no Brasil e América Latina,
outubro de 2026), Vacasa, Hostfully.

No relatório, cada item recebe a situação da casa:
  FAZ_DIFERENCA -> "tem" ou "recomendado"
  AGREGAR       -> "tem", "agregar" ou "opcional"
Hidromassagem só entra quando faz sentido para o imóvel (por exemplo, casa
sem piscina aquecida).
"""

FAZ_DIFERENCA = [
    "Piscina",
    "Estacionamento gratuito",
    "Wi-Fi",
    "Ar-condicionado",
    "Cozinha completa",
    "Banheira de hidromassagem",
    "Máquina de lavar",
    "Check-in autônomo (fechadura inteligente ou cofre)",
    "TV",
    "Churrasqueira",
    "Carregador para carro elétrico",
    "Aceita pets",
    "Espaço de trabalho dedicado",
    "Cafeteira",
    "Detector de fumaça",
    "Detector de monóxido de carbono",
    "Itens de praia (cadeiras, guarda-sol, cooler)",
    "Ducha externa",
    "Área externa com mesa e cadeiras",
]

AGREGAR = [
    "Secador de cabelo",
    "Ferro de passar",
    "Xampu, condicionador e sabonete",
    "Toalhas de praia",
    "Liquidificador",
    "Berço",
    "Cadeirão de bebê",
    "Telas ou repelente elétrico nos quartos",
    "Carrinho de praia",
    "Livros e brinquedos infantis",
    "Jogos de tabuleiro e cartas",
]
