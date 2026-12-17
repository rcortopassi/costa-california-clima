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
    ("2026-12-24", "Jantar"): _WM, ("2026-12-25", "Almoço"): _WM,
    ("2026-12-27", "Jantar"): _FL_PUP,
    ("2026-12-28", "Jantar"): _KTA_HILO, ("2026-12-29", "Jantar"): _KTA_HILO,
    ("2026-12-30", "Almoço"): _KTA_WAI,
    ("2027-01-01", "Jantar"): _KTA_KEA, ("2027-01-02", "Almoço"): _KTA_KEA,
    ("2027-01-02", "Jantar"): _KTA_KEA, ("2027-01-03", "Jantar"): _KTA_KEA,
    ("2027-01-05", "Jantar"): _WF_VEN,
}
# In-N-Out: o Rafael disse em 17/12/2026 que confiam nele (excecao a regra de nao sugerir
# hamburgueria). Lojas vistas no Google Maps em 17/12/2026; so existe na California.
INN = {
    ("2026-12-21", "Jantar"): ("9149 S Sepulveda Blvd, ao lado do LAX", "de aplicativo, a 3 km do hotel",
                               "In-N-Out Burger, 9149 S Sepulveda Blvd, Los Angeles, CA"),
    ("2026-12-22", "Almoço"): ("4865 Calle Real, na saída norte de Santa Barbara", "à beira da 101, no caminho",
                               "In-N-Out Burger, 4865 Calle Real, Santa Barbara, CA"),
    ("2026-12-22", "Jantar"): ("1350 Del Monte Blvd, Seaside", "a 15 min de carro da pousada, aberto até 1h",
                               "In-N-Out Burger, 1350 Del Monte Blvd, Seaside, CA"),
    ("2026-12-24", "Almoço"): ("9149 S Sepulveda Blvd, ao lado do LAX",
                               "abre às 10h30; só se chegarem com folga antes de devolver o carro às 11h40",
                               "In-N-Out Burger, 9149 S Sepulveda Blvd, Los Angeles, CA"),
    ("2027-01-05", "Jantar"): ("13425 Washington Blvd, Marina del Rey", "de aplicativo, a caminho do hotel",
                               "In-N-Out Burger, 13425 Washington Blvd, Marina del Rey, CA"),
}
FERIADO = {"2026-12-25": "No Natal o horário pode ser reduzido: conferir no dia.",
           "2027-01-01": "No dia 1º o horário pode ser reduzido: conferir no dia."}


def troca(r):
    """(pode_trocar, notas, mercado, links) de uma refeicao."""
    if r["ref"] not in ("Almoço", "Jantar") or r.get("reserva"):
        return False, [], None, []
    notas = ["Sem reserva: dá para trocar por outro lugar ou por comida de mercado."]
    s = SUG.get((r["dia"], r["ref"]))
    i = INN.get((r["dia"], r["ref"]))
    inn = ["In-N-Out: " + i[0] + " (" + i[1] + ")."] if i else []
    links = [("In-N-Out", i[2])] if i else []
    if not s:
        return True, notas + inn, None, links
    loja, end, hor, pegar, busca, extra = s
    notas = ["Sem reserva: dá para trocar. Do mercado: " + loja + ", " + end + " (" + hor + "). " + pegar]
    if extra:
        notas.append(extra)
    notas.append(EVITAR)
    if r["dia"] in FERIADO:
        notas.append(FERIADO[r["dia"]])
    return True, notas + inn, (loja, busca), [(loja, busca)] + links
