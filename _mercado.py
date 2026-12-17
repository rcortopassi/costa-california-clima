"""Refeicoes sem reserva: alternativa de supermercado (pedido de 17/12/2026).

Almoco ou jantar sem reserva ganha a etiqueta "Pode trocar". Onde ha um bom
mercado no caminho do dia, a ficha traz onde comprar, o que pegar e o que
evitar. Lojas e horarios conferidos no Google Maps em 17/12/2026.
"""

EVITAR = ("Evitar: sushi e poke em bandeja com data do dia anterior ou etiqueta de desconto, "
          "qualquer coisa fora da geladeira e o balcão quente no fim da noite, quando a comida "
          "já ficou horas exposta. Comer em até 2 horas ou guardar no frigobar.")
POKE = ("No poke, pedir por peso no balcão, não a bandeja pronta. A etiqueta diz fresh ou "
        "previously frozen: o congelado é seguro, mas o fresco é melhor. Comprar até o meio da "
        "tarde, quando o balcão ainda gira.")

_WF_SB = ("Whole Foods", "3761 State St, Santa Barbara", "todo dia das 7h às 22h",
          "A 10 min do porto. Balcão quente por peso, pizza em fatia, burrito e sushi feito na loja.",
          "Whole Foods Market, 3761 State St, Santa Barbara, CA", "")
_TJ_PG = ("Trader Joe's", "1170 Forest Ave, Pacific Grove", "todo dia das 9h às 21h",
          "A 5 min de carro da pousada. Saladas prontas, wraps, queijos, pão e frutas: tudo frio, "
          "porque o quarto não tem micro-ondas.",
          "Trader Joe's, 1170 Forest Ave, Pacific Grove, CA",
          "O sushi do Trader Joe's vem embalado de fábrica, não é feito na loja: pular.")
_WM = ("Waikiki Market", "2380 Kūhiō Ave, 2º andar", "todo dia das 6h às 22h",
       "A 10 min a pé do hotel. Poke por peso, bentô, pizza e balcão quente.",
       "Waikiki Market, 2380 Kuhio Ave, Honolulu, HI", POKE)
_FL_PUP = ("Foodland Pupukea", "59-720 Kamehameha Hwy, em frente a Shark's Cove",
           "todo dia das 6h às 22h",
           "O balcão de poke mais falado da North Shore. Poke bowl com arroz, para comer no poente.",
           "Foodland Pupukea, 59-720 Kamehameha Hwy, Haleiwa, HI", POKE)
_KTA_HILO = ("KTA Super Stores Puainako", "50 E Puainako St, Hilo", "fecha às 22h",
             "A 10 min do hotel. Poke do balcão, bentôs e sushi feitos na loja.",
             "KTA Super Stores Puainako, 50 E Puainako St, Hilo, HI", POKE)
_KTA_WAI = ("KTA Super Stores Waimea", "65-1158 Mamalahoa Hwy, Waimea", "fecha às 20h",
            "Bentô e poke do balcão, para comer no caminho.",
            "KTA Super Stores Waimea, 65-1158 Mamalahoa Hwy, Waimea, HI", POKE)
_KTA_KEA = ("KTA Super Stores Keauhou", "78-6831 Aliʻi Dr, no Keauhou Shopping Center",
            "fecha às 20h", "A 5 min do Outrigger. Poke do balcão, bentô e sushi feitos na loja.",
            "KTA Super Stores Keauhou, 78-6831 Alii Dr, Kailua-Kona, HI", POKE)
_WF_VEN = ("Whole Foods", "225 Lincoln Blvd, Venice", "todo dia das 7h às 22h",
           "De aplicativo, a caminho do hotel. Balcão quente por peso, pizza e sushi feito na loja.",
           "Whole Foods Market, 225 Lincoln Blvd, Venice, CA", "")

SUG = {
    ("2026-12-22", "Almoço"): _WF_SB, ("2026-12-22", "Jantar"): _TJ_PG,
    ("2026-12-25", "Almoço"): _WM,
    ("2026-12-28", "Jantar"): _KTA_HILO, ("2026-12-29", "Jantar"): _KTA_HILO,
    ("2026-12-30", "Almoço"): _KTA_WAI,
    ("2027-01-01", "Jantar"): _KTA_KEA, ("2027-01-02", "Almoço"): _KTA_KEA,
    ("2027-01-02", "Jantar"): _KTA_KEA, ("2027-01-03", "Jantar"): _KTA_KEA,
    ("2027-01-05", "Jantar"): _WF_VEN,
}
# In-N-Out: o Rafael disse em 17/12/2026 que confiam nele (excecao a regra de nao sugerir
# hamburgueria). Lojas vistas no Google Maps em 17/12/2026; so existe na California.
INN = {
    ("2026-12-21", "Jantar"): ("9149 S Sepulveda Blvd, ao lado do LAX", "de aplicativo, a 3 km do hotel; economia pequena, uns US$ 13",
                               "In-N-Out Burger, 9149 S Sepulveda Blvd, Los Angeles, CA"),
    ("2026-12-22", "Almoço"): ("4865 Calle Real, na saída norte de Santa Barbara", "à beira da 101, no caminho",
                               "In-N-Out Burger, 4865 Calle Real, Santa Barbara, CA"),
    ("2026-12-22", "Jantar"): ("1350 Del Monte Blvd, Seaside", "a 15 min de carro da pousada, aberto até 1h",
                               "In-N-Out Burger, 1350 Del Monte Blvd, Seaside, CA"),
    ("2027-01-05", "Jantar"): ("13425 Washington Blvd, Marina del Rey", "de aplicativo, a caminho do hotel",
                               "In-N-Out Burger, 13425 Washington Blvd, Marina del Rey, CA"),
}
# Outras opcoes rapidas e baratas (pedido de 17/12/2026: pizza em fatia, mexicano etc.).
# Vistas no Google Maps em 17/12/2026. {(dia, ref): [(nome, texto, busca)]}
RAPIDO = {
    ("2026-12-22", "Almoço"): [("Lilly's Taqueria", "310 Chapala St, Santa Barbara: tacos de balcão, "
                                "a 5 min do porto. Conferir o horário no dia",
                                "Lilly's Taqueria, 310 Chapala St, Santa Barbara, CA")],
    ("2026-12-22", "Jantar"): [("Pizza My Way", "1157 Forest Ave, Pacific Grove: pizza para viagem, "
                                "terça das 16h às 21h, a 5 min de carro da pousada",
                                "Pizza My Way, 1157 Forest Ave, Pacific Grove, CA")],
    ("2027-01-02", "Almoço"): [("KillerTacos", "74-5483 Kaiwi St, Kailua-Kona: tacos e burritos, "
                                "de segunda a sábado das 10h às 18h",
                                "KillerTacos, 74-5483 Kaiwi St, Kailua-Kona, HI")],
}
# Custo estimado da compra no mercado, para os dois (estimativa, 17/12/2026). Regra do
# Rafael: se nao ficar mais barato que o plano, nao sugerir; se a economia for pequena
# (ate US$ 20), avisar. Por isso 24/12 jantar e 27/12 jantar sairam.
CUSTO_LOJA = {id(_WF_SB): 35, id(_TJ_PG): 25, id(_WM): 35, id(_FL_PUP): 30, id(_KTA_HILO): 30,
              id(_KTA_WAI): 25, id(_KTA_KEA): 30, id(_WF_VEN): 30}
PEQUENA = 20
FERIADO = {"2026-12-25": "No Natal o horário pode ser reduzido: conferir no dia.",
           "2027-01-01": "No dia 1º o horário pode ser reduzido: conferir no dia."}


def troca(r):
    """(pode_trocar, notas, ficha_do_mercado, links) de uma refeicao.

    A ficha do mercado abre pelo quarto botao da ficha da refeicao."""
    if r["ref"] not in ("Almoço", "Jantar") or r.get("reserva"):
        return False, [], None, []
    s = SUG.get((r["dia"], r["ref"]))
    i = INN.get((r["dia"], r["ref"]))
    inn = ["In-N-Out: " + i[0] + " (" + i[1] + ")."] if i else []
    links = [("In-N-Out", i[2])] if i else []
    for nome, texto, busca_r in RAPIDO.get((r["dia"], r["ref"]), []):
        inn.append("Rápido e barato: " + nome + ", " + texto + ".")
        links.append((nome, busca_r))
    if not s:
        return True, ["Sem reserva: dá para trocar por outro lugar."] + inn, None, links
    eco = (r.get("preco") or 0) - CUSTO_LOJA[id(s)]
    if eco <= 0:
        return True, ["Sem reserva: dá para trocar por outro lugar."] + inn, None, links
    loja, end, hor, pegar, busca, extra = s
    custo = "Cerca de US$ " + str(CUSTO_LOJA[id(s)]) + " para os dois, sem gorjeta. "
    aviso = ("Economia pequena: uns US$ " + str(eco) + " a menos que o plano." if eco <= PEQUENA
             else "Economia de uns US$ " + str(eco) + " em relação ao plano.")
    n = [custo + aviso, pegar] + ([extra] if extra else []) + [EVITAR]
    if r["dia"] in FERIADO:
        n.append(FERIADO[r["dia"]])
    ficha = {"p": eco <= PEQUENA, "t": loja, "k": "Mercado · no lugar de " + r["nome"], "c": "#1E6B3A",
             "s": end + " · " + hor, "n": n, "q": busca}
    return (True, ["Sem reserva: dá para trocar. A opção de mercado está no botão abaixo"
                   + (", mas a economia é pequena (uns US$ " + str(eco) + ")." if eco <= PEQUENA else
                      ", com economia de uns US$ " + str(eco) + ".")] + inn,
            ficha, links)
