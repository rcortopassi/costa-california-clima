"""Agenda confirmada da viagem, do app Meu Agente (agência Elabora), lida em
30/11/2026. Cada dia tem os itens com hora: voos, carros, hotéis, ingressos e
mesas. A pagina desenha um cartao por item, no estilo do app."""


# Comprovantes no Google Drive: pasta "Viagem California Hawaii - comprovantes" (raiz do Drive
# rafael@dfcarvalho), criada pelo conector e compartilhada com os Gmails do Rafael e da Ceci
# (30/11/2026). So abre para quem tem acesso: o site e publico, os vouchers nao.
def _drive(i):
    return "https://drive.google.com/file/d/" + i + "/view"


_VOOS_INT = _drive("13Zl7hgZreQbqPStjmSvl9CcJ4oakCkn_")  # bilhete "Atualizado" (06/12/2026)
# CM 204: cartao de embarque da Copa que a Dani mandou em 20/12/2026 (o bilhete segue nos outros trechos)
COMPROVANTE_VOO = {"CM 204": _drive("1AYgOaopb6S4ylzNlxwiZNj5FLrimlD6D"), "UA 1031": _VOOS_INT, "UA 1743": _VOOS_INT,
                   "UA 491": _VOOS_INT, "UA 1916": _VOOS_INT, "CM 205": _VOOS_INT,
                   "AA 143": _drive("1zPSM1t8X3XNgetGbq8dTwh0JM6F9v_aZ"),
                   "AS 1072": _drive("1GSnVMtHSW7fRcCCEzohprrr95XJgtg5E"),
                   "AA 58": _drive("1YZr0VuVOJNvCDoGVUriaPvNn4rwmIbg1")}
_LAX = _drive("1wdvZ6UMdxJwZgrp1Eu2eVAa5EuuIWe27")
_C_LAX = _drive("1s8xjGMdgUh9uXVvrKVzWfTRW7YHGAZaa")
_C_HNL = _drive("1MROvfMthJrH8NPeKDllWP7bx61Yrnc9_")
_C_BI = _drive("1O7Rk1F-Ij7aA-n6DAAS6uWKMkURcBF8S")
COMPROVANTE = {
    ("hotel", "Agra Refúgios · casa Jacarandá", ""): _drive("1x-MTpXnC3CMpLBAlPnVBLbutYnjTK0Ao"),
    ("hotel", "Royal Tulip Brasília Alvorada", ""): _drive("1tvhZz6dmus0ibgJaU6OpnNj1fFPdlqaJ"),
    ("hotel", "Saída do Royal Tulip", ""): _drive("1tvhZz6dmus0ibgJaU6OpnNj1fFPdlqaJ"),
    ("hotel", "Holiday Inn Los Angeles - LAX Airport", "2026-12-21"): _LAX,
    ("hotel", "Holiday Inn Los Angeles - LAX Airport", "2027-01-04"): _drive("1edL3lfvjD-QPdagAB8koxFQEq4jJvCxi"),
    ("carro", "Retirada do carro", "2026-12-22"): _C_LAX,
    ("carro", "Devolução do carro", "2026-12-24"): _C_LAX,
    ("hotel", "Gosby House Inn", ""): _drive("1JeRJj0wEIwJxeUla1XFfOctCariTejaM"),
    ("mesa", "La Bicyclette", ""): _drive("1-AdaZ5_NtvfK62HFqhRpdqZ5r-U-i6Ne"),
    ("hotel", "The Ambassador Hotel Waikiki", ""): _drive("1xsPzaw8NRx1rLNetMCbkOVNrgE1ggu5Y"),
    ("ingresso", "Diamond Head", ""): _drive("1Xj3B16kohwZHQ9H1ei2HJm-zTSIsXgd7"),
    ("ingresso", "USS Arizona Memorial", ""): _drive("1wvdUXPrLIz92OjyJ9SxScrAOZ99WrOvP"),
    ("carro", "Retirada do carro", "2026-12-27"): _C_HNL,
    ("carro", "Devolução do carro", "2026-12-28"): _C_HNL,
    ("carro", "Retirada do Jeep Wrangler 4x4", ""): _C_BI,
    ("carro", "Devolução do Jeep", ""): _C_BI,
    ("hotel", "Hilo Hawaiian Hotel", ""): _drive("1aqL6qZOQ-WuByD-0SrUlLaCIk-VaN2Kw"),
    ("ingresso", "Passe do Hawaiʻi Volcanoes National Park", ""): _drive("1UwcwhWeKLyj69PgwucnTsgKIm4fcPfB5"),
    ("ingresso", "Hawaii Tropical Botanical Garden", ""): _drive("1FGNwu7yYF1UrC5zlsuzDtzsSVbfdq7QH"),
    ("hotel", "Outrigger Kona Resort & Spa", ""): _drive("1sZLTJ7Bee8DBst6LQgGlq0ChpVujJcgT"),
    ("mesa", "PIKO, réveillon", ""): _drive("1llVnRDfQVVnPRJYg_n7YMVz0FlmBfqch"),
    ("mesa", "Side Street Inn on Beach Walk", ""): _drive("1IS_7pjucKIlcXM_wKk1nxywzDOoFBIrm"),
    ("mesa", "Stationæry", ""): _drive("1lv6-qZdnphbnTxIuDcF7VK8A5Hq5UtyS"),
    ("mesa", "Gjelina", ""): _drive("1QASTNJTKfLetM50xS5vbup29N9maDUWJ"),
    ("ingresso", "Getty Center", ""): _drive("1g_D-QKC_HhgQVBZWQuud2uPP3jkvNlxd"),
}


def comprovante(i, dia):
    if i["tipo"] == "voo":
        return COMPROVANTE_VOO.get(i["num"], "")
    return (COMPROVANTE.get((i["tipo"], i["titulo"], dia))
            or COMPROVANTE.get((i["tipo"], i["titulo"], "")) or "")


def voo(num, cia, de, de_iata, sai, para, para_iata, chega, dur, mais1=False):
    return {"tipo": "voo", "hora": sai, "num": num, "cia": cia, "de": de, "de_iata": de_iata,
            "sai": sai, "para": para, "para_iata": para_iata, "chega": chega, "dur": dur,
            "mais1": mais1}


def item(tipo, hora, titulo, sub="", busca=""):
    return {"tipo": tipo, "hora": hora, "titulo": titulo, "sub": sub, "busca": busca,
            "notas": NOTAS.get((tipo, titulo, hora), [])}


# Detalhes que aparecem ao tocar no item (vouchers lidos em 30/11/2026).
_CARRO = "Pré-pago na Mobility: seguros, taxas e segundo motorista incluídos."
# 19/12/2026: o Rafael tem o C6 Black fisico (credito no nome dele); troca de titular cancelada.
_DOCS = ("Motorista principal: Rafael, com a CNH física (a locadora não aceita CNH digital nem cópia), "
         "o passaporte, a habilitação internacional e o cartão de crédito físico C6 Black no nome dele, "
         "para a caução (deixar uns US$ 1.000 de limite livre). A Ana Cecília vai como segundo "
         "motorista, já incluído, com a CNH física e o passaporte.")
NOTAS = {
    ("hotel", "Agra Refúgios · casa Jacarandá", "15:00"): [
        "Reserva pelo Airbnb; informações do Paulo, pai do Tomás, em 11/12/2026. Casa Jacarandá "
        "(cama de casal e 2 de solteiro), piscina aquecida no deck, ar-condicionado, Wi-Fi.",
        "Check-in das 15h às 19h. Depois das 19h, taxa de R$ 50 até 22h e de R$ 100 até meia-noite; "
        "depois da meia-noite não entra. Avisar ao Paulo o horário aproximado de chegada.",
        "Ao passar por São Jorge, telefonar para o Caio (o número está na mensagem do Paulo; não tem "
        "WhatsApp): ele desce para abrir o portão. A senha da porta também está na mensagem.",
        "Como chegar: na vila, seguir até a bifurcação do Parque Nacional (depois da Chapadaria e da "
        "Pousada Baguá) e pegar à esquerda, sentido Mirante; 1,3 km depois, à direita. No lote, "
        "seguir em frente na 1ª bifurcação, subir à direita na área de serviços e, no fim da "
        "subida, esquerda e logo direita. Sinal de celular fraco.",
        "Piscina a uns 30 °C: aquecimento solar ligado às 9h e o outro às 16h, até 21h. Manter a "
        "capa fechada fora do uso. Sem copo de vidro na piscina.",
        "Regras: não jogar papel no vaso (ecofossa), silêncio das 22h às 7h, sem caixa de som, "
        "sem velas, sem eletrodomésticos de fora (energia solar). Sem limpeza diária.",
        "Na casa: Nespresso, fogão com forno, frigobar, louça para 4, secador, lanterna, repelente "
        "elétrico e toalhas de cachoeira (as de banho não saem da casa).",
        "Dicas do anfitrião em São Jorge: Moringa (perto da Cachoeira do Segredo), Rústico "
        "(parrilla, Rua 1), Na Mata (Rio da Lua, 6 km), Pizzaria Lua Nova (entrega), Risoteria "
        "Santo Cerrado, Café das Delícias, Chapadaria e a Sorveteria Orangotango. Em época de "
        "chuva, contratar guia antes das trilhas."],
    ("hotel", "Saída da Agra Refúgios", "13:00"): [
        "Check-out até 13h; deixar o controle do portão sobre a mesa da sala. Check-out tardio só "
        "combinado antes."],
    ("hotel", "Royal Tulip Brasília Alvorada", "21:00"): [
        "Reserva pelo Booking no nome da Ana Cecília. Quarto Duplo Deluxe, cama king, varanda com "
        "vista do lago. Café da manhã incluído.",
        "Check-in a partir das 15h; o hotel foi avisado da chegada entre 21h e 22h e do pedido de "
        "preparar o quarto para a noite de núpcias.",
        "Pagamento no hotel, R$ 1.688,17 com taxas. Sem pré-pagamento.",
        "Cancelamento grátis até 10/12 às 23h59; depois, multa de R$ 1.534,70. Não dá para mudar a data.",
        "Levar documento com foto e cartão de crédito. Estacionamento R$ 30 por dia, sem reserva.",
        "Telefone do hotel: (61) 3424-7018."],
    ("hotel", "Saída do Royal Tulip", "12:00"): [
        "Check-out até o meio-dia. Café da manhã incluído."],
    ("hotel", "Holiday Inn Los Angeles - LAX Airport", ""): [
        "Check-in às 15h, checkout ao meio-dia.",
        "Café da manhã incluído para os dois, na ida e na volta.",
        "Transfer gratuito do aeroporto: ônibus azul do Holiday Inn, na faixa de shuttles de hotel.",
        "O hotel pede um depósito no cartão na chegada, devolvido na saída: usar o C6 Black físico do Rafael."],
    ("carro", "Retirada do carro", "09:00"): [
        _CARRO, _DOCS, "Nissan Rogue ou similar. Gasolina por conta de vocês: devolver cheio.",
        "A loja fica fora do terminal: shuttle da Alamo na faixa roxa de Rental Cars."],
    ("hotel", "Gosby House Inn", ""): [
        "Recepção das 9h às 18h, mas a pousada avisou à agência que espera para o check-in "
        "presencial até as 21h. A chegada é por volta de 18h25. Sem pré-registro.",
        "Café da manhã incluído. Quarto The Elmarie.",
        "Casa vitoriana de 1887, a duas quadras do mar de Pacific Grove."],
    ("mesa", "La Bicyclette", "20:15"): [
        "Bistrô francês com forno a lenha no centro de Carmel.",
        "Tolerância de 15 minutos; faltar ou cancelar com menos de 24h custa US$ 30 por pessoa.",
        "Estacionamento na rua, grátis à noite."],
    ("carro", "Devolução do carro", "13:00"): [
        "Abastecer no posto perto do aeroporto (parada das 12h10).",
        "Do balcão, shuttle da Alamo até o terminal da American.",
        "O voucher impresso ainda diz devolução às 15h; o horário atualizado no app é 13h. "
        "Devolver antes não gera cobrança."],
    ("hotel", "The Ambassador Hotel Waikiki", ""): [
        "Check-in a partir de 12h de 24/12, checkout às 11h de 28/12.",
        "Só quarto, sem café da manhã.",
        "Resort fee de US$ 180 pela estadia, cobrado no hotel; dá 15% de desconto na comida e "
        "bebida do hotel.", "Valet de US$ 51 por noite (só na noite de 27/12, com carro)."],
    ("mesa", "Stationæry", "12:45"): [
        "Reserva confirmada pela agência no Tock (08/12/2026): brunch para 2.",
        "Cancelamento sem custo, mas pedem aviso com 24 horas. Tel. +1 831-250-7183."],
    ("mesa", "Side Street Inn on Beach Walk", "19:30"): [
        "Reserva confirmada pela agência (09/12/2026): mesa para 2 no sábado, 26/12, às 19h30.",
        "Unidade de Waikiki, 280 Beach Walk Ave, Ste 107. Limite de 2 horas na mesa.",
        "Tel. (808) 739-3939."],
    ("mesa", "Gjelina", "13:15"): [
        "Reserva confirmada pela agência no SevenRooms (08/12/2026): mesa para 2.",
        "Se os planos mudarem, avisar com 24 horas. Tel. +1 310-450-1429."],
    ("mesa", "Duke's Waikiki", "21:15"): [
        "Reserva feita pela agência, sem cartão de garantia: era o único horário livre.",
        "Para o poente, o Barefoot Bar do próprio Duke's não reserva: chegar por volta de 17h30."],
    ("ingresso", "Diamond Head", "08:00"): [
        "Janela de entrada das 8h às 9h; o QR code está no Meu Agente.",
        "Sem carro: aplicativo (cerca de US$ 15) ou ônibus (US$ 3) até a entrada; depois uma "
        "caminhada até o início da trilha.",
        "Trilha de 1,3 km, só subida, cerca de 1h30 ida e volta. Levar água e tênis."],
    ("ingresso", "USS Arizona Memorial", "15:15"): [
        "Chegar ao Visitor Center às 14h15 e validar no balcão do teatro 10 minutos antes.",
        "Sem bolsas: só carteira e celular. Há guarda-volumes pago na entrada.",
        "Programa de 45 minutos, com o barco da Marinha até o memorial."],
    ("carro", "Retirada do carro", "10:00"): [
        _CARRO, _DOCS, "Nissan Versa ou similar. A loja do centro abre só das 8h às 12h no domingo.",
        "Devolução às 10h de 28/12 no aeroporto, não no centro."],
    ("carro", "Devolução do carro", "10:00"): [
        "Loja do terminal do HNL, 300 Rodgers Blvd. Devolver com tanque cheio."],
    ("carro", "Retirada do Jeep Wrangler 4x4", "16:00"): [
        _CARRO, _DOCS, "7 diárias; devolução em Kona, não em Hilo.",
        "O voucher garante \"Jeep Wrangler 2 portas ou similar\" e não escreve 4x4: no balcão, "
        "confirmar que o carro entregue tem tração 4x4 (4WD). Sem ela não se sobe ao cume do Mauna Kea.",
        "A Saddle Road não tem posto: sair de Waimea com tanque cheio no dia do Mauna Kea."],
    ("hotel", "Hilo Hawaiian Hotel", ""): [
        "Só quarto, sem café da manhã. Quarto Banyan King com vista para a baía.",
        "Estacionamento: o voucher não traz o valor; conferir no check-in."],
    ("ingresso", "Passe do Hawaiʻi Volcanoes National Park", ""): [
        "Passe de carro, US$ 30, já pago. Vale de 28/12 a 03/01: serve também para a passagem "
        "em 31/12 e para uma ida de Kona se o vulcão acordar.",
        "Titular: Ana Cecília. O passe vale para o carro em que ela estiver (até 15 pessoas), "
        "não importa em nome de quem o Jeep esteja alugado. Ela precisa estar no carro, "
        "com documento com foto; o Rafael sozinho não entra com ele.",
        "Mostrar na entrada pelo celular: baixar o PDF antes, porque o sinal no parque é fraco."],
    ("ingresso", "Hawaii Tropical Botanical Garden", "10:00"): [
        "Entrada geral, 2 ingressos já pagos (US$ 35 cada), sem hora marcada.",
        "O jardim abre às 10h e a última entrada é às 17h. Por isso Akaka Falls vem antes, às 8h30.",
        "Trilha íngreme e molhada até a baía de Onomea: tênis com sola boa.",
        "Cerca de 1h30 dentro do jardim."],
    ("hotel", "Outrigger Kona Resort & Spa", "16:00"): [
        "Café da manhã incluído para os dois.",
        "Resort fee de US$ 166,20 e estacionamento de US$ 30 por noite, pagos no hotel.",
        "As mantas aparecem à noite na frente do resort, iluminadas do restaurante."],
    ("mesa", "PIKO, réveillon", "20:30"): [
        "Jantar de réveillon Aha ʻAina, US$ 149 por pessoa com vinhos.",
        "O menu tem chowder: pedir troca."],
    ("carro", "Devolução do Jeep", "14:00"): [
        "Abastecer antes de entrar no aeroporto de Kona. Pine Tree Cafe fica no caminho."],
}



AGENDA = {
    "2026-12-12": [
        item("hotel", "21:00", "Royal Tulip Brasília Alvorada",
             "1 noite · check-in a partir das 15h · café da manhã incluído",
             "Royal Tulip Brasilia Alvorada, SHTN Trecho 1 Conjunto 1B Bloco C, Brasilia, DF"),
    ],
    "2026-12-13": [
        item("hotel", "12:00", "Saída do Royal Tulip", "check-out até 12h",
             "Royal Tulip Brasilia Alvorada, SHTN Trecho 1 Conjunto 1B Bloco C, Brasilia, DF"),
    ],
    "2026-12-14": [
        item("hotel", "15:00", "Agra Refúgios · casa Jacarandá",
             "3 noites · check-in das 15h às 19h · Vila de São Jorge",
             "Agra Refúgios, São Jorge, Alto Paraíso de Goiás, GO"),
    ],
    "2026-12-17": [
        item("hotel", "13:00", "Saída da Agra Refúgios", "check-out até 13h",
             "Agra Refúgios, São Jorge, Alto Paraíso de Goiás, GO"),
    ],
    "2026-12-21": [
        voo("CM 204", "Copa", "Brasília", "BSB", "02:00", "Panamá", "PTY", "06:01", "6h01"),
        voo("UA 1031", "United", "Panamá", "PTY", "11:35", "Houston", "IAH", "14:55", "4h20"),
        voo("UA 1743", "United", "Houston", "IAH", "16:20", "Los Angeles", "LAX", "18:10", "3h50"),
        item("hotel", "", "Holiday Inn Los Angeles - LAX Airport", "1 noite · transfer do aeroporto",
             "Holiday Inn Los Angeles LAX Airport, 9901 S La Cienega Blvd, Los Angeles, CA"),
    ],
    "2026-12-22": [
        item("carro", "09:00", "Retirada do carro", "Alamo · Nissan Rogue ou similar · 5251 W 98th St",
             "Alamo Rent A Car, 5251 W 98th St, Los Angeles, CA"),
        item("hotel", "", "Gosby House Inn", "2 noites · check-in presencial até 21h · Pacific Grove",
             "Gosby House Inn, 643 Lighthouse Ave, Pacific Grove, CA"),
    ],
    "2026-12-23": [
        item("mesa", "12:45", "Stationæry", "Carmel · brunch para 2 · reservado pela agência",
             "Stationaery, 3 NE 6th Ave, Carmel-by-the-Sea, CA"),
        item("mesa", "20:15", "La Bicyclette", "Carmel · mesa para 2 · confirmação 43012 · faltar custa US$ 30 por pessoa",
             "La Bicyclette, Dolores St and 7th Ave, Carmel-by-the-Sea, CA"),
    ],
    "2026-12-24": [
        item("carro", "13:00", "Devolução do carro", "Alamo · 5251 W 98th St",
             "Alamo Rent A Car, 5251 W 98th St, Los Angeles, CA"),
        voo("AA 143", "American", "Los Angeles", "LAX", "15:18", "Honolulu", "HNL", "19:22", "6h04"),
        item("hotel", "", "The Ambassador Hotel Waikiki", "4 noites · 2040 Kūhiō Ave",
             "The Ambassador Hotel Waikiki, 2040 Kuhio Ave, Honolulu, HI"),
    ],
    "2026-12-25": [
        item("mesa", "21:15", "Duke's Waikiki", "Mesa para 2 · reservada pela agência",
             "Duke's Waikiki, 2335 Kalakaua Ave, Honolulu, HI"),
    ],
    "2026-12-26": [
        item("ingresso", "08:00", "Diamond Head", "Entrada das 8h às 9h · ingresso no Meu Agente",
             "Diamond Head State Monument, Honolulu, HI"),
        item("ingresso", "15:15", "USS Arizona Memorial", "Chegar às 14h15 · sem bolsas · 2 ingressos",
             "Pearl Harbor Visitor Center, 1 Arizona Memorial Pl, Honolulu, HI"),
        item("mesa", "19:30", "Side Street Inn on Beach Walk", "Waikiki · mesa para 2 · reservado pela agência",
             "Side Street Inn, 280 Beach Walk Ave, Honolulu, HI"),
    ],
    "2026-12-27": [
        item("carro", "10:00", "Retirada do carro", "1778 Ala Moana Blvd · devolução no aeroporto",
             "1778 Ala Moana Blvd, Honolulu, HI"),
    ],
    "2026-12-28": [
        item("carro", "10:00", "Devolução do carro", "Aeroporto HNL",
             "Daniel K. Inouye International Airport, Honolulu, HI"),
        voo("AS 1072", "Alaska", "Honolulu", "HNL", "14:25", "Hilo", "ITO", "15:21", "56min"),
        item("carro", "16:00", "Retirada do Jeep Wrangler 4x4", "Aeroporto de Hilo · devolução em Kona",
             "Hilo International Airport, Hilo, HI"),
        item("hotel", "", "Hilo Hawaiian Hotel", "3 noites · 71 Banyan Dr",
             "Hilo Hawaiian Hotel, 71 Banyan Dr, Hilo, HI"),
    ],
    "2026-12-30": [
        item("ingresso", "10:00", "Hawaii Tropical Botanical Garden", "Entrada geral, 2 ingressos",
             "Hawaii Tropical Botanical Garden, 27-717 Old Mamalahoa Hwy, Papaikou, HI"),
    ],
    "2026-12-31": [
        item("ingresso", "", "Passe do Hawaiʻi Volcanoes National Park",
             "Vale de 28/12 a 03/01 · titular Ana Cecília",
             "Kilauea Visitor Center, Hawaii Volcanoes National Park, HI"),
        item("hotel", "16:00", "Outrigger Kona Resort & Spa", "4 noites · Keauhou",
             "Outrigger Kona Resort and Spa, 78-128 Ehukai St, Kailua-Kona, HI"),
        item("mesa", "20:30", "PIKO, réveillon", "No resort · mesa para 2 · confirmação 214390",
             "Outrigger Kona Resort and Spa, 78-128 Ehukai St, Kailua-Kona, HI"),
    ],
    "2027-01-04": [
        item("carro", "14:00", "Devolução do Jeep", "Aeroporto de Kona",
             "Ellison Onizuka Kona International Airport, Kailua-Kona, HI"),
        voo("AA 58", "American", "Kona", "KOA", "16:30", "Los Angeles", "LAX", "23:59", "5h29"),
        item("hotel", "", "Holiday Inn Los Angeles - LAX Airport", "2 noites · transfer do aeroporto",
             "Holiday Inn Los Angeles LAX Airport, 9901 S La Cienega Blvd, Los Angeles, CA"),
    ],
    "2027-01-05": [
        item("ingresso", "10:30", "Getty Center", "Entrada das 10h30 · 2 ingressos grátis",
             "Getty Center, 1200 Getty Center Dr, Los Angeles, CA"),
        item("mesa", "13:15", "Gjelina", "Venice · mesa para 2 · reservada pela agência",
             "Gjelina, 1429 Abbot Kinney Blvd, Venice, CA"),
    ],
    "2027-01-06": [
        voo("UA 491", "United", "Los Angeles", "LAX", "00:59", "Houston", "IAH", "06:16", "3h17"),
        voo("UA 1916", "United", "Houston", "IAH", "09:34", "Panamá", "PTY", "14:45", "4h11"),
        voo("CM 205", "Copa", "Panamá", "PTY", "16:27", "Brasília", "BSB", "00:50", "6h23", mais1=True),
    ],
}
