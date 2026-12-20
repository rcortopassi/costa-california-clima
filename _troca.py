"""Troca de verdade da noite do Mauna Kea (pedido de 15/12/2026).

Quando a regra do cume escolhe outra noite que nao 30/12, a pagina nao so avisa:
a linha do tempo dos dias afetados e reescrita, hora a hora, com refeicoes e
plano de vida. Noites possiveis: 29/12 e 30/12 (de Hilo) e 01/01 (de Kona).
28/12 nao serve (Jeep as 16h, poente 17h53), 31/12 tem o PIKO as 20h30, 02/01 as
missa as 16h e 03/01 missa as 16h com jantar as 17h30.
"""
import copy

ORIGINAL = "2026-12-30"
_VIS = "Mauna Kea Visitor Information Station, HI"
_CUME = "Mauna Kea Summit, HI"
_HILO = "Hilo Hawaiian Hotel, 71 Banyan Dr, Hilo, HI"
_KONA = "Outrigger Kona Resort and Spa, 78-128 Ehukai St, Kailua-Kona, HI"

_OF = "Oferecimento de obras"
_LE = "Novo Testamento e leitura espiritual"
_OM = "Oração da manhã"
_OT = "Oração da tarde"
_VI = "Visita ao Santíssimo"
_EX = "Exame de consciência e três ave-marias"
_LER = "Quem não está ao volante lê em voz alta."

_SUBIDA = [
    ("16:00", "Aclimatação na VIS, a 2.804 m", "Meia hora parado é o mínimo e é regra. Beber "
     "água e vestir o agasalho", "50 min"),
    ("16:50", "Mauna Kea VIS até o Mauna Kea Summit", "13 km, os primeiros 7 sem asfalto e em "
     "rampa de 15%. Tração nas quatro rodas exigida, e o Wrangler da reserva atende", "30 min"),
    ("17:53", "Poente no cume", "Acima das nuvens, com a sombra da montanha se projetando no "
     "mar de nuvens a leste", "30 min"),
    ("18:20", "Descer para a VIS, jantar e olhar estrelas", "O cume tem de ser desocupado até "
     "meia hora depois do poente. A observação de estrelas é na VIS (aberta até 21h); o jantar "
     "é o que veio na sacola. Descer em marcha baixa, com freio de motor", "1h10"),
]
_NOTAS_CUME = [
    "Dia trocado pela previsão: o cume veio para hoje porque a noite de hoje é melhor que a de "
    "30/12. Se a previsão mudar, o painel desfaz a troca e avisa no Telegram.",
    "Não há posto de gasolina na Saddle Road nem sinal de celular acima da VIS. Tanque cheio "
    "antes de sair, agasalho de verdade e água.",
    "Antes de subir, conferir na VIS se a estrada do cume está aberta: gelo e vento fecham a "
    "estrada sem aviso prévio.",
]

# 30/12 sem o cume: Hamakua de dia e volta a Hilo
_P30_SEM_CUME = {
    "dia": "2026-12-30", "regiao": "bi", "titulo": "Hamakua Coast e volta a Hilo",
    "cabecalho": "cachoeira, jardim e Waipiʻo de dia, com a tarde e o jantar em Hilo",
    "trechos": [
        ("08:05", "Hilo até Akaka Falls", "SR-19 norte até Honomū e subir", "25 min"),
        ("08:30", "Akaka Falls", "Abre às 8h30. US$ 5 por pessoa mais US$ 10 de estacionamento, "
         "só no cartão. Trilha de 600 m em laço", "40 min"),
        ("09:10", "Akaka Falls até o jardim", "Descer a Honomū e pegar a Scenic Route de Onomea",
         "25 min, com folga"),
        ("10:00", "Hawaii Tropical Bioreserve Garden", "Abre às 10h. Ingressos comprados, "
         "entrada geral, sem hora marcada, no Meu Agente", "1h30"),
        ("11:30", "Jardim até Waipiʻo Valley Lookout", "SR-19 até Honokaʻa e SR-240", "75 km, 1h10"),
        ("12:40", "Waipiʻo Valley Lookout", "Mirante sobre o vale e o mar", "25 min"),
        ("13:05", "Waipiʻo até Waimea", "SR-240 e SR-19 oeste", "36 km, 40 min"),
        ("13:45", "Almoço em Waimea", "Big Island Brewhaus. Sem pressa: hoje não há subida", "1h15"),
        ("15:00", "Waimea até Hilo", "SR-19 de volta pela Hamakua Coast, com o mar à esquerda",
         "90 km, 1h20"),
        ("16:20", "Descanso no hotel e Liliʻuokalani Gardens", "Banho e o jardim japonês ao lado "
         "do hotel, de frente para a baía", "1h25"),
        ("17:45", "Jantar em Hilo", "Ver a refeição do dia, logo abaixo", "1h30"),
        ("19:30", "Se houver episódio ativo: ir ao parque", "SR-11, 45 min até o mirante de "
         "Uēkahuna. O brilho da cratera só existe em erupção", "1h30 ida e volta"),
    ],
    "notas": ["Dia trocado pela previsão: o Mauna Kea saiu de hoje para a noite indicada pelo "
              "painel. O jardim continua hoje, porque os ingressos são para 30/12."],
    "destinos": {"08:30": "Akaka Falls State Park, Honomu, HI",
                 "10:00": "Hawaii Tropical Botanical Garden, 27-717 Old Mamalahoa Hwy, Papaikou, HI",
                 "12:40": "Waipio Valley Lookout, Honokaa, HI",
                 "13:45": "Big Island Brewhaus, 64-1066 Mamalahoa Hwy, Waimea, HI",
                 "16:20": _HILO},
    "troca": True,
}
_N30_SEM_CUME = [
    ("05:30", _OF, ""),
    ("05:45", _VI, "Antes da missa das 6h."),
    ("06:35", _OM, "Na igreja, logo depois da missa. A saída é só às 8h05."),
    ("11:30", "Terço", "No carro, do jardim ao Waipiʻo Valley (1h10)."),
    ("12:00", "Angelus", "Na estrada, ao acabar o terço."),
    ("15:00", _LE, "No carro, de Waimea a Hilo. " + _LER),
    ("16:45", _OT, "Nos Liliʻuokalani Gardens, de frente para a baía, antes do jantar."),
    ("21:30", _EX, ""),
]

TROCAS = {
    # ------------------------------------------------------------ cume em 29/12
    "2026-12-29": {
        "outro": "2026-12-30",
        "etapas": {
            "2026-12-29": ("Snorkel em Hilo e Mauna Kea",
                           "Rainbow Falls cedo, snorkel em Carlsmith e em Richardson, poke no "
                           "Suisan. À tarde, Saddle Road até o Mauna Kea Summit para o poente e "
                           "as estrelas."),
            "2026-12-30": ("Hamakua Coast",
                           "Akaka Falls, jardim tropical (ingressos comprados) e Waipiʻo Valley "
                           "Lookout, almoço em Waimea e volta a Hilo para o jantar no Hilo Bay Cafe."),
        },
        "pernas": {
            "2026-12-29": {
                "dia": "2026-12-29", "regiao": "bi", "titulo": "Snorkel de manhã, Mauna Kea de noite",
                "cabecalho": "dois snorkels curtos em Hilo e o cume a 4.207 m, com poente às 17:53",
                "trechos": [
                    ("07:45", "Rainbow Falls e Boiling Pots", "Depois da missa das 6h e do café no "
                     "Ken's. O arco-íris aparece com o sol da manhã", "45 min"),
                    ("09:30", "Snorkel 1: Carlsmith Beach Park (Four Mile)", "Lagoa protegida pelo "
                     "recife, entrada por escada e tartarugas. Salva-vidas a partir das 9h30; "
                     "estacionar no James Kealoha", "1h30"),
                    ("11:10", "Almoço: poke no Suisan Fish Market", "Lihiwai St, na beira da baía. "
                     "Comer bem e beber água: subir ao cume de estômago vazio é como a altitude "
                     "derruba as pessoas", "45 min"),
                    ("12:00", "Snorkel 2: Richardson Ocean Park", "10 min do Suisan. Versão curta: "
                     "ficar na parte protegida pelas pedras e perguntar ao salva-vidas antes de "
                     "entrar", "1h15"),
                    ("13:25", "Hotel: banho e roupa de frio", "Calça, casaco, gorro e luvas na "
                     "mochila; no cume faz de −2 a 3 °C com vento", "50 min"),
                    ("14:15", "Jantar para viagem e tanque cheio", "KTA Super Stores da Puainako "
                     "St (poke, bentô, sanduíches, água) e posto ao lado. Não há posto na Saddle "
                     "Road", "25 min"),
                    ("14:40", "Hilo até a Mauna Kea VIS", "HI 200 (Daniel K. Inouye Highway, a "
                     "Saddle Road) e Mauna Kea Access Road", "70 km, 1h15"),
                ] + _SUBIDA + [
                    ("19:30", "Volta a Hilo", "HI 200 (Saddle Road) leste, no escuro e sem "
                     "iluminação", "70 km, 1h30"),
                ],
                "notas": _NOTAS_CUME + [
                    "Snorkel antes de subir não é problema: a restrição de altitude vale para "
                    "mergulho com cilindro, não para snorkel.",
                    "O Hilo Bay Cafe, que era o jantar de hoje, passa para amanhã, 30/12."],
                "destinos": {"07:45": "Rainbow Falls, Hilo, HI",
                             "09:30": "Carlsmith Beach Park, Hilo, HI",
                             "11:10": "Suisan Fish Market, 93 Lihiwai St, Hilo, HI",
                             "12:00": "Richardson Ocean Park, Hilo, HI",
                             "14:15": "KTA Super Stores, 50 E Puainako St, Hilo, HI",
                             "16:00": _VIS, "17:53": _CUME},
                "troca": True,
            },
            "2026-12-30": _P30_SEM_CUME,
        },
        "refeicoes": {
            ("2026-12-29", "Jantar"): ("Para viagem, do KTA de Hilo", "Para comer na VIS, vendo as estrelas",
                                       "KTA Super Stores, 50 E Puainako St, Hilo, HI", 35,
                                       "Comprar às 14h15, antes de pegar a Saddle Road: poke, bentô, "
                                       "sanduíches e água. A volta a Hilo é perto das 21h."),
            ("2026-12-30", "Almoço"): ("Big Island Brewhaus", "Waimea",
                                       "Big Island Brewhaus, 64-1066 Mamalahoa Hwy, Waimea, HI", 50,
                                       "Sem pressa: de Waimea volta-se a Hilo pela Hamakua Coast."),
            ("2026-12-30", "Jantar"): ("Hilo Bay Cafe", "Hilo Bay, 5 min de carro do hotel",
                                       "Hilo Bay Cafe, 123 Lihiwai St, Hilo, HI", 80,
                                       "Peixe local e sushi, de frente para a baía. Abre de terça a "
                                       "sábado; jantar das 17h às 20h30, reserva recomendada. Veio de "
                                       "29/12 com a troca do Mauna Kea."),
        },
        "normas": {
            "2026-12-29": [
                ("05:30", _OF, ""),
                ("05:45", _VI, "Antes da missa das 6h."),
                ("06:35", _OM, "Na igreja, logo depois da missa. Café em seguida e Rainbow Falls às 7h45."),
                ("12:00", "Angelus", "Na chegada a Richardson, antes de entrar na água."),
                ("14:40", "Terço", "No carro, na subida pela Saddle Road."),
                ("15:10", _LE, "No carro, até a VIS. " + _LER),
                ("16:05", _OT, "Na VIS, durante a aclimatação de 50 minutos, parados e com vista."),
                ("21:30", _EX, "Ao chegar a Hilo."),
            ],
            "2026-12-30": _N30_SEM_CUME,
        },
    },
    # ------------------------------------------------------------ cume em 01/01, de Kona
    "2027-01-01": {
        "outro": "2026-12-30",
        "etapas": {
            "2026-12-30": ("Hamakua Coast",
                           "Akaka Falls, jardim tropical (ingressos comprados) e Waipiʻo Valley "
                           "Lookout, almoço em Waimea e volta a Hilo."),
            "2027-01-01": ("Primeiro dia do ano: resort e Mauna Kea",
                           "Kua Bay de manhã, depois da missa. À tarde, Saddle Road até o Mauna Kea "
                           "Summit para o poente e as estrelas."),
        },
        "pernas": {
            "2026-12-30": _P30_SEM_CUME,
            "2027-01-01": {
                "dia": "2027-01-01", "regiao": "bi", "titulo": "Kua Bay de manhã, Mauna Kea de noite",
                "cabecalho": "praia de areia branca de manhã e o cume a 4.207 m no poente",
                "trechos": [
                    ("08:30", "Café da manhã no Outrigger", "Depois da missa das 7h na Painted "
                     "Church, a 14 km. Incluído na diária", "1h"),
                    ("09:20", "Hotel até Kua Bay", "Hwy 19 norte, 4 km depois do aeroporto. Já "
                     "levar no carro casaco, gorro e luvas para a noite", "40 min"),
                    ("10:00", "Kua Bay (Maniniʻōwali)", "Areia branca e água turquesa, no lugar de "
                     "Makalawena, que não cabe com a subida. Chuveiro na saída", "1h45"),
                    ("11:50", "Kua Bay até Kailua-Kona", "Hwy 19 sul", "35 min"),
                    ("12:30", "Almoço no Island Lava Java", "Aliʻi Drive. Comer bem e beber água "
                     "antes da altitude", "1h15"),
                    ("13:45", "Jantar para viagem e tanque cheio", "Safeway da Henry St, em "
                     "Kailua-Kona, e posto. Conferir o horário de feriado", "40 min"),
                    ("14:25", "Kona até a Mauna Kea VIS", "HI 190 (Mamalahoa Highway), HI 200 "
                     "(Saddle Road) e Mauna Kea Access Road", "105 km, 1h35"),
                ] + _SUBIDA + [
                    ("19:30", "Volta a Kona", "HI 200 oeste e HI 190, no escuro e sem iluminação",
                     "105 km, 1h45"),
                ],
                "notas": [n.replace("30/12", "30/12, a do roteiro") for n in _NOTAS_CUME] + [
                    "Feriado de 1º de janeiro: conferir de manhã, no site do Maunakea, se a VIS e "
                    "a estrada do cume estão abertas.",
                    "O Umekes, que era o jantar de hoje, fica de fora: o jantar é na VIS."],
                "destinos": {"10:00": "Maniniowali Beach (Kua Bay), Kailua-Kona, HI",
                             "12:30": "Island Lava Java, 75-5799 Alii Dr, Kailua-Kona, HI",
                             "13:45": "Safeway, 75-1027 Henry St, Kailua-Kona, HI",
                             "16:00": _VIS, "17:53": _CUME},
                "troca": True,
            },
        },
        "refeicoes": {
            ("2026-12-30", "Almoço"): ("Big Island Brewhaus", "Waimea",
                                       "Big Island Brewhaus, 64-1066 Mamalahoa Hwy, Waimea, HI", 50,
                                       "Sem pressa: de Waimea volta-se a Hilo pela Hamakua Coast."),
            ("2026-12-30", "Jantar"): ("Ken's House of Pancakes", "Hilo, 5 min de carro",
                                       "Ken's House of Pancakes, 1730 Kamehameha Ave, Hilo, HI", 45,
                                       "Aberto das 6h às 21h. O Hilo Bay Cafe já foi o jantar de 29/12."),
            ("2027-01-01", "Almoço"): ("Island Lava Java", "Aliʻi Drive, na volta de Kua Bay",
                                       "Island Lava Java, 75-5799 Alii Dr, Kailua-Kona, HI", 60,
                                       "Brunch de frente para o mar. Comer bem antes da altitude."),
            ("2027-01-01", "Jantar"): ("Para viagem, do Safeway de Kailua-Kona", "Para comer na VIS, vendo as estrelas",
                                       "Safeway, 75-1027 Henry St, Kailua-Kona, HI", 35,
                                       "Comprar às 13h45, antes de pegar a estrada: poke, sanduíches "
                                       "e água. A volta a Kona é perto das 21h15."),
        },
        "normas": {
            "2026-12-30": _N30_SEM_CUME,
            "2027-01-01": [
                ("06:15", _OF, ""),
                ("06:45", _VI, "Chegando à Painted Church antes da missa das 7h."),
                ("07:50", _OM, "Na igreja, logo depois da missa, com a vista da Kealakekua Bay."),
                ("09:25", _LE, "No carro, a caminho de Kua Bay. " + _LER),
                ("12:00", "Angelus", "No carro, voltando de Kua Bay."),
                ("14:25", "Terço", "No carro, saindo de Kona."),
                ("16:05", _OT, "Na VIS, durante a aclimatação de 50 minutos."),
                ("21:30", _EX, "Ao chegar ao hotel."),
            ],
        },
    },
}


def _br(dia):
    return dia[8:10] + "/" + dia[5:7]


def aplica(d, forcar=""):
    """Reescreve em d o roteiro, as etapas, as refeicoes e as normas dos dias trocados.
    Devolve a noite escolhida, ou '' se o roteiro ficou como estava."""
    dec = next((x for x in d.get("decisoes", []) if x.get("id") == "mk_cume"), None)
    noite = forcar or (dec["dia"] if dec and dec.get("veredito") in ("bom", "atencao") else "")
    t = TROCAS.get(noite)
    if not t:
        return ""
    antes = {p["dia"]: p["titulo"] for p in d["roteiro"] if p["dia"] in t["pernas"]}
    d["roteiro"] = [p for p in d["roteiro"] if p["dia"] not in t["pernas"]] \
        + [copy.deepcopy(p) for p in t["pernas"].values()]
    d["roteiro"].sort(key=lambda p: p["dia"])
    d["etapas"] = [dict(e, titulo=t["etapas"][e["dia"]][0], resumo=t["etapas"][e["dia"]][1])
                   if e["dia"] in t["etapas"] else e for e in d["etapas"]]
    novas = []
    for r in d["refeicoes"]:
        n = t["refeicoes"].get((r["dia"], r["ref"]))
        if n:
            r = {"dia": r["dia"], "ref": r["ref"], "nome": n[0], "onde": n[1], "busca": n[2],
                 "preco": n[3], "nota": n[4], "plano": False, "hora": "", "bom": n[0] == "Hilo Bay Cafe",
                 "reserva": "", "menu": "", "menu_preco": False, "preco_nota": ""}
        novas.append(r)
    d["refeicoes"] = novas
    d["normas_troca"] = t["normas"]
    if noite == "2027-01-01":
        # o cume ocupa a tarde: a missa volta para as 7h
        d["missas"] = [dict(x, rec={"hora": "7h", "igreja": "benedict", "dist": "14 km ao sul do Outrigger",
                                    "porque": "Com o Mauna Kea à tarde, a missa das 17h não cabe: "
                                              "vale a das 7h na Painted Church."},
                            alts=[{"hora": "7h", "igreja": "michael", "nota": "Horário regular de segunda a sábado."}])
                       if x["dia"] == "2027-01-01" and x.get("rec") else x for x in d["missas"]]
    d["troca_mk"] = noite
    dias = sorted(t["pernas"])
    fora = {"mk_cume_noite"} | ({"praia_mak_sol", "praia_mak"} if noite == "2027-01-01" else set())
    ms = [m for m in d.get("mudancas", []) if m["id"] not in fora]
    outro = next(x for x in dias if x != noite)
    for x in dias:
        novo = t["pernas"][x]["titulo"]
        if x == noite:
            tit = f"Mauna Kea muda de {_br(outro)} para {_br(x)}: neste dia entra o cume"
            mot = (f"A previsão para o cume está melhor na noite de {_br(x)} do que na de "
                   f"{_br(outro)}. Antes, {_br(x)} era: {antes.get(x, '')}. Agora: {novo}.")
        else:
            tit = f"Mauna Kea muda de {_br(x)} para {_br(noite)}: neste dia sai o cume"
            mot = (f"Como o cume passou para {_br(noite)}, este dia fica sem a subida. Antes, "
                   f"{_br(x)} era: {antes.get(x, '')}. Agora: {novo}.")
        ms.append({"id": "mk_cume_noite" if x == noite else "mk_cume_noite_" + x, "dia": x,
                   "gravidade": "troca", "titulo": tit, "motivo": mot,
                   "plano": "O hora a hora abaixo já é o novo, completo, com refeições e plano de "
                            "vida. Se a previsão mudar, o roteiro volta ao original."})
    ordem = {"troca": 0, "ajuste": 1}
    ms.sort(key=lambda m: (m["dia"], ordem.get(m["gravidade"], 2)))
    d["mudancas"] = ms
    return noite
