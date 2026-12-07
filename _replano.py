"""Replanejamento ao vivo (pedido de 30/11/2026).

A cada rodada o monitor cruza a previsao, os avisos e o vulcao com o roteiro
e devolve uma lista de MUDANCAS: o que trocar em cada dia, e por que. A pagina
mostra cada uma no topo do dia afetado e o Telegram recebe as novas (por delta,
como todo aviso do painel).

Tres fontes:
  1. as regras de ir ou nao ir (decisoes do monitor), com o plano B escrito;
  2. as noites flexiveis (Mauna Kea e cratera), quando a melhor noite sai da
     data do roteiro;
  3. o Kilauea: fonte de lava ativa enquanto voces estiverem na Big Island
     vira "ir ver hoje", com horario de saida de Hilo ou de Kona.
"""

# Data do roteiro original de cada noite flexivel. Se a regra escolher outra,
# isso e uma mudanca de roteiro.
NOITE_ORIGINAL = {"mk_cume": "2026-12-30", "kilauea": "2026-12-29"}

# Plano B de cada regra, por veredito. Texto curto, no imperativo.
PLANO_B = {
    "ca_ida": {
        "ruim": "Cortar Malibu e a orla: 101 direto até Pacific Grove, chegada antes do "
                "escuro. Almoço rápido em Santa Barbara, sem o porto.",
        "atencao": "Manter a rota e encurtar as paradas. El Matador só se não estiver chovendo "
                   "na hora."},
    "ca_volta": {
        "ruim": "Sair às 4h30 e ir devagar no Salinas Valley. A devolução do carro às 13h "
                "não espera.",
        "atencao": "Farol baixo e sem pressa nos primeiros 80 km. Horário de saída mantido."},
    "bixby": {
        "ruim": "Pular Bixby: depois da 17-Mile Drive, ir direto a Point Lobos e a Carmel, com "
                "mais tempo na Ocean Avenue. Bixby fica para outra viagem.",
        "atencao": "Encoberto de manhã: a ponte aparece, o horizonte não. Vale ir mesmo assim; "
                   "à tarde não dá para voltar, porque o poente é no Mission Ranch."},
    "oahu_sentido": {
        "atencao": "Inverter o laço: H-2 até o North Shore de manhã, Kualoa e Kailua à "
                   "tarde, Hanauma só se a reserva já estiver feita."},
    "northshore": {},
    "snorkel": {
        "ruim": "Trocar o snorkel de Kahaluʻu para 03/01 e fazer as praias de Kohala hoje. O "
                "snorkel noturno com as mantas, na Keauhou Bay protegida, continua.",
        "atencao": "Snorkel só na parte rasa de Kahaluʻu, longe da saída da baía. Se 03/01 "
                   "estiver mais calmo, trocar os dias."},
    "mk_cume": {
        "ruim": "Não subir ao cume nesta semana pela estrada fechada: ficar na VIS, a "
                "2.804 m, para as estrelas, ou trocar pela noite que o painel indicar.",
        "atencao": "Subir, mas sem contar com estrelas: poente na VIS se o cume estiver "
                   "dentro da nuvem."},
    "kilauea": {},
    "praia_waikiki": {
        "ruim": "Natal com chuva: missa, almoço longo e o Royal Hawaiian Center e o "
                "International Market Place, cobertos (confirmar horário de Natal). Praia só "
                "nas janelas secas: em Waikiki a chuva vem em pancadas curtas.",
        "atencao": "Pancadas previstas: praia de manhã cedo, programa coberto no meio do dia."},
    "diamond": {
        "ruim": "Trilha encharcada escorrega e o mirante fica na nuvem: pular o Diamond Head "
                "(o ingresso é de US$ 5) e ir cedo a Pearl Harbor, que abre às 7h; o horário "
                "do memorial continua 15h15.",
        "atencao": "Tênis com sola boa e capa leve. O ingresso não troca de horário: 8h às 9h."},
    "parque_vulcao": {
        "ruim": "Trocar com 30/12: Hamakua e Mauna Kea em 29/12, parque em 30/12. O ingresso "
                "do parque vale 7 dias.",
        "atencao": "Ir mesmo assim, com capa: a cratera abre e fecha em minutos. Nāhuku e a "
                   "Chain of Craters funcionam na chuva."},
    "punaluu": {
        "ruim": "Travessia sem paradas longas: Punaluʻu só se estiver seco na hora, almoço na "
                "Punaluʻu Bake Shop e direto para Kona.",
        "atencao": "Parada curta em Punaluʻu; South Point só com tempo firme."},
    "praias_kona": {
        "ruim": "Trocar com 01/01: praias de Kona e Kohala no dia 1º, dia de resort em 03/01.",
        "atencao": "Preferir Hāpuna, mais protegida, e evitar Magic Sands com mar grande."},
}

# Atencao que nao muda o roteiro: so informa (ex.: cratera sem erupcao).
SO_INFORMA = {"kilauea", "northshore"}

# Dias na Big Island e onde voces dormem: decide de onde sai a ida ao vulcao.
BASE_BI = {"2026-12-28": "Hilo", "2026-12-29": "Hilo", "2026-12-30": "Hilo",
           "2026-12-31": "Kona", "2027-01-01": "Kona", "2027-01-02": "Kona",
           "2027-01-03": "Kona"}

PLANO_VULCAO = {
    "Hilo": "Ir agora: 47 km e 45 minutos pela SR-11 até o mirante de Uēkahuna. Ficar enquanto "
            "a fonte durar e depois retomar o roteiro de onde parou. Agasalho e lanterna.",
    "Kona": "Ir agora: 2h15 de Kona até o mirante de Uēkahuna, pela SR-11 por Nāʻālehu ou pela "
            "Saddle Road. Tanque cheio antes de sair. A fonte pode acabar antes de vocês "
            "chegarem: conferir a câmera ao vivo no caminho. Depois, de volta ao roteiro.",
}


# Plano por dia quando o Kilauea entra em erupcao (simulacao de 30/11/2026 mostrou
# que um plano unico por base batia com o Mauna Kea de 30/12 e com a mudanca
# para Kona em 31/12). Episodios de fonte costumam durar de horas a um dia.
PLANO_VULCAO_DIA = {
    "2026-12-28": "Ir agora: assim que pegar o Jeep em Hilo, direto para o mirante de Uēkahuna "
                  "(45 min pela SR-11). Ficar enquanto a fonte durar e voltar a Hilo para o "
                  "check-in e o jantar; o hotel recebe a qualquer hora.",
    "2026-12-29": "Ir agora para o mirante de Uēkahuna (ou o Kīlauea Overlook, ao lado): o dia já é no parque, é só "
                  "largar o que estiver fazendo. Ficar enquanto a fonte durar e depois retomar o "
                  "roteiro de onde parou (Nāhuku e Chain of Craters).",
    "2026-12-30": "Ir agora: de Hilo ao mirante de Uēkahuna são 45 min pela SR-11. Ficar enquanto a "
                  "fonte durar e depois retomar o roteiro de onde parou: jardim botânico (abre "
                  "das 10h às 18h, última entrada às 17h, ingresso do dia), Akaka Falls (até 17h), "
                  "e Waipiʻo e Waimea só se couber. O Mauna Kea à noite continua de pé: da cratera "
                  "à VIS são cerca de 1h45, por Hilo e pela Saddle Road.",
    "2026-12-31": "Ir agora: de Hilo ao mirante de Uēkahuna são 45 min, e é o caminho para Kona. "
                  "Ficar enquanto a fonte durar e seguir para Kona por Punaluʻu; check-in às 16h "
                  "e PIKO às 20h30 mantidos (do parque a Kona são 2h15).",
}

MESES_PT = {"janeiro": 1, "fevereiro": 2, "março": 3, "abril": 4, "maio": 5, "junho": 6,
            "julho": 7, "agosto": 8, "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12}
PARQUE = ("2026-12-29", "2026-12-31")   # dia do parque e a ultima passagem (ida a Kona)


def janela_prevista(texto):
    """'entre 4 e 10 de dezembro' / 'entre 30 de dezembro e 2 de janeiro' -> (ini, fim)."""
    import re
    t = (texto or "").lower()
    # aceita "entre 4 e 10 de dezembro" e "de 8 a 13 de dezembro" (o HVO varia a frase)
    MES = "janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro"
    m = re.search(r"(?:entre|de) (\d{1,2})(?: de (" + MES + r"))? (?:e|a|até) (\d{1,2}) de (" + MES + ")", t)
    if not m:
        return None
    d1, m1, d2, m2 = m.group(1), m.group(2) or m.group(4), m.group(3), m.group(4)
    if m1 not in MESES_PT or m2 not in MESES_PT:
        return None
    ano = lambda mes: 2027 if MESES_PT[mes] <= 6 else 2026
    return (f"{ano(m1)}-{MESES_PT[m1]:02d}-{int(d1):02d}", f"{ano(m2)}-{MESES_PT[m2]:02d}-{int(d2):02d}")


# Plano B de Hilo (pedido do Rafael em 06/12/2026): sem erupcao, o dia do parque vira dia
# de mar em Carlsmith Beach Park. Fontes: Love Big Island (salva-vidas, estrutura) e
# Hilo Ocean Adventures (aluguel). Coconut Island esta fechada desde nov/2025 (ponte).
PLANO_B_HILO = (
    "Plano B de Hilo, sem erupção: trocar o parque por um dia de mar e de cidade. Às 8h, "
    "Rainbow Falls (o arco-íris aparece com o sol da manhã) e Boiling Pots. Das 9h30 às 11h, "
    "mar em Carlsmith Beach Park (Four Mile), a 10 min do hotel: lagoa protegida pelo recife, "
    "de fundo de areia, com entrada por escada, tartarugas e água calma mesmo com mar grosso "
    "lá fora. Tem salva-vidas das 9h30 às 16h45, banheiro e chuveiro; estacionar ao lado, no "
    "James Kealoha. Só vale sem chuva forte, que turva a água; os bolsões de água fria de "
    "nascente são normais. Máscara e snorkel: Hilo Ocean Adventures, na esquina da Banyan "
    "Drive com a Kamehameha Ave, cerca de US$ 15 por 24 horas (alugar em 28/12 até 17h). "
    "Das 11h10 às 11h55, segunda parada de mar em Richardson Ocean Park, 5 min adiante, no "
    "fim da Kalanianaʻole Ave: o melhor snorkel de Hilo, com mais peixe e coral, areia preta, "
    "salva-vidas e chuveiro. Só com mar calmo: é mais aberto que Carlsmith, então ficar na "
    "parte protegida pelas pedras, perguntar ao salva-vidas antes de entrar e pular a parada "
    "se houver onda ou aviso de mar alto. Almoço às 12h30 no Cafe Pesto, Liliʻuokalani "
    "Gardens à tarde e jantar no Hilo Bay Cafe. Coconut Island está fechada. O parque "
    "continua possível em 31/12: a estrada para Kona passa na porta (Crater Rim e Nāhuku em "
    "2h). Se o vulcão acordar, o painel muda o roteiro do dia e avisa no Telegram.")


def parque_sem_erupcao(k, hoje):
    """Regra do Rafael (30/11/2026): sem erupcao proxima, nao ir ao parque em 29/12.
    Vale de 27/12 ate o proprio dia 29; depois disso o dia ja passou."""
    if not k or not k.get("fase") or hoje > PARQUE[0] or hoje < "2026-12-27":
        return None
    if k["fase"] in ("fonte", "precursor"):
        return None                        # vulcao() cuida: e para ir
    jan = janela_prevista(k.get("previsao"))
    if jan and jan[0] <= PARQUE[1] and jan[1] >= PARQUE[0]:
        return {"id": "parque_previsto", "dia": PARQUE[0], "gravidade": "ajuste",
                "titulo": "Parque dos vulcões: erupção prevista para estes dias",
                "motivo": "O HVO prevê o próximo episódio " + _janela_txt(jan) + ".",
                "plano": "Manter o parque em 29/12 e ficar até o escuro. Se a fonte não vier, "
                         "há nova chance em 31/12, no caminho para Kona, e o painel avisa na hora."}
    return {"id": "parque_sem_erupcao", "dia": PARQUE[0], "gravidade": "troca",
            "titulo": "Parque dos vulcões sem erupção à vista",
            "motivo": ("O HVO prevê o próximo episódio " + _janela_txt(jan) + ", fora dos dias de "
                       "vocês." if jan else "O Kīlauea está em pausa e o HVO não prevê episódio "
                       "para estes dias."),
            "plano": PLANO_B_HILO}


def _janela_txt(jan):
    return "entre " + _br(jan[0]) + " e " + _br(jan[1])


def _br(dia):
    return dia[8:10] + "/" + dia[5:7]


def mudancas(decisoes, kilauea=None, hoje="", noites=None):
    """Lista de mudancas, cada uma {id, dia, gravidade, titulo, motivo, plano}.
    gravidade: 'troca' (mudar o roteiro) ou 'ajuste' (fazer, com cuidado)."""
    out = []
    for dec in decisoes or []:
        ver, cid = dec.get("veredito"), dec.get("id")
        if ver not in ("ruim", "atencao") or cid in SO_INFORMA:
            continue
        plano = PLANO_B.get(cid, {}).get(ver, "")
        out.append({"id": cid, "dia": dec["dia"],
                    "gravidade": "troca" if ver == "ruim" else "ajuste",
                    "titulo": dec["titulo"], "motivo": dec.get("motivo", ""),
                    "plano": plano})
    for dec in decisoes or []:
        cid = dec.get("id")
        orig = NOITE_ORIGINAL.get(cid)
        if orig and dec.get("veredito") != "espera" and dec["dia"] != orig:
            out.append({"id": cid + "_noite", "dia": dec["dia"], "gravidade": "troca",
                        "titulo": dec["titulo"] + ": noite trocada",
                        "motivo": f"A melhor noite agora é {_br(dec['dia'])}, não "
                                  f"{_br(orig)} como no roteiro.",
                        "plano": f"Fazer em {_br(dec['dia'])} e pôr o programa daquele dia "
                                 f"em {_br(orig)}."})
    v = vulcao(kilauea, hoje) or (parque_por_chance(kilauea, hoje, noites) if noites
                                  else parque_sem_erupcao(kilauea, hoje))
    if v:
        out.append(v)
    ordem = {"troca": 0, "ajuste": 1}
    out.sort(key=lambda m: (m["dia"], ordem.get(m["gravidade"], 2)))
    return out


def vulcao(k, hoje):
    """Fonte de lava (ou transbordamento precursor) num dia de Big Island vira
    mudanca de roteiro para hoje."""
    if not k or k.get("fase") not in ("fonte", "precursor") or hoje not in BASE_BI:
        return None
    base = BASE_BI[hoje]
    fonte = k.get("fase") == "fonte"
    ep = (k.get("episodio") or {}).get("n")
    return {"id": "vulcao" + (f"_{ep}" if ep else ""), "dia": hoje, "gravidade": "troca",
            "titulo": "Kilauea em erupção" if fonte else "Kilauea: lava transbordando",
            "motivo": ("Fonte de lava ativa agora" if fonte else
                       "Atividade precursora: a fonte costuma vir em horas")
                      + (f", episódio {ep}." if ep else "."),
            "plano": PLANO_VULCAO_DIA.get(hoje, PLANO_VULCAO[base])
                     + (" A fonte dura poucas horas: largar o que estiver fazendo." if fonte else
                        " Ainda não é a fonte: ficar perto do carro com a câmera ao vivo aberta e "
                        "sair quando ela começar.")}


# ---------------------------------------------------------------- chance de erupcao
# Episodios conhecidos (galeria do monitor do Kilauea e quedas do inclinometro UWD, 30/11/2026;
# o 55 em 17/10 saiu do grafico de 3 meses); o ultimo vem
# vivo do kilauea.json. O ritmo (dias por episodio) sai dos 12 mais recentes.
EPISODIOS = {44: "2026-04-09", 45: "2026-04-23", 46: "2026-05-05", 47: "2026-05-14",
             48: "2026-06-01", 49: "2026-06-15", 50: "2026-06-27", 51: "2026-07-15",
             52: "2026-07-28", 53: "2026-08-12", 54: "2026-08-25", 55: "2026-10-17", 56: "2026-11-05",
             57: "2026-11-23"}
ESTADIA_BI = ("2026-12-27T18:00", "2027-01-03T22:00")   # fonte que comeca ate meio dia antes ainda dura


def ritmo(eps):
    from datetime import date
    ks = sorted(eps)[-13:]
    iv = []
    for a, b in zip(ks, ks[1:]):
        dias = (date.fromisoformat(eps[b]) - date.fromisoformat(eps[a])).days
        # pausa longa (ago-out/2026: 53 dias) nao e o ritmo de agora: fica de fora
        if b - a <= 2 and 0 < dias / (b - a) <= 30:
            iv.append(dias / (b - a))
    m = sum(iv) / len(iv)
    sd = (sum((x - m) ** 2 for x in iv) / max(1, len(iv) - 1)) ** 0.5
    return m, max(sd, 2.0)


def chance_bi(k, hoje):
    """Probabilidade (0-100) de haver fonte de lava enquanto estiverem na Big Island."""
    import random
    from datetime import datetime, timedelta
    k = k or {}
    if k.get("fase") == "fonte" and ESTADIA_BI[0][:10] <= hoje <= ESTADIA_BI[1][:10]:
        return 100
    eps = dict(EPISODIOS)
    ep = k.get("episodio") or {}
    if ep.get("n") and ep.get("inicio"):
        eps[int(ep["n"])] = ep["inicio"]
    m, sd = ritmo(eps)
    ult = max(eps)
    base = datetime.fromisoformat(eps[ult])
    ini, fim = (datetime.fromisoformat(x) for x in ESTADIA_BI)
    agora = datetime.fromisoformat(hoje + "T12:00")
    jan = janela_prevista(k.get("previsao")) if k.get("fase") != "fonte" else None
    rnd = random.Random(42)
    ok, N = 0, 20000
    for _ in range(N):
        if jan and jan[1] >= hoje and rnd.random() < 0.85:   # a janela do HVO as vezes erra
            a, b = datetime.fromisoformat(jan[0]), datetime.fromisoformat(jan[1] + "T23:59")
            t = a + (b - a) * rnd.random()
        else:
            t = base + timedelta(days=max(3.0, rnd.gauss(m, sd)))
            while t < agora:
                t += timedelta(days=max(3.0, rnd.gauss(m, sd)))
        while t <= fim:
            if t >= ini:
                ok += 1
                break
            t += timedelta(days=max(3.0, rnd.gauss(m, sd)))
    return int(round(100 * ok / N / 5) * 5)


# Janela em que uma fonte que COMECA nesse intervalo ainda esta ativa no momento
# de ver (episodios duram de horas a um dia). 31/12 e de dia, a caminho de Kona.
VER_NOITE = {"2026-12-28": ("2026-12-27T20:00", "2026-12-28T21:00"),
             "2026-12-29": ("2026-12-28T20:00", "2026-12-29T21:00"),
             "2026-12-30": ("2026-12-29T20:00", "2026-12-30T21:00"),
             "2026-12-31": ("2026-12-30T13:00", "2026-12-31T12:00"),
             # Kona: 2h15 ate a cratera; vale a fonte que comeca ate o meio da tarde
             "2027-01-01": ("2026-12-31T20:00", "2027-01-01T18:00"),
             "2027-01-02": ("2027-01-01T20:00", "2027-01-02T18:00"),
             "2027-01-03": ("2027-01-02T20:00", "2027-01-03T18:00")}


def chance_noites(k, hoje):
    """Chance (0-100) de fonte ativa em cada noite de Hilo (e de dia em 31/12)."""
    import random
    from datetime import datetime, timedelta
    k = k or {}
    if k.get("fase") == "fonte":
        return {d: (100 if d == hoje else 0) for d in VER_NOITE} if hoje in VER_NOITE else \
               {d: 0 for d in VER_NOITE}
    eps = dict(EPISODIOS)
    ep = k.get("episodio") or {}
    if ep.get("n") and ep.get("inicio"):
        eps[int(ep["n"])] = ep["inicio"]
    m, sd = ritmo(eps)
    base = datetime.fromisoformat(eps[max(eps)])
    agora = datetime.fromisoformat(hoje + "T12:00")
    jan = janela_prevista(k.get("previsao"))
    jw = {d: tuple(datetime.fromisoformat(x) for x in v) for d, v in VER_NOITE.items()}
    fim = max(v[1] for v in jw.values())
    rnd = random.Random(7)
    cont = {d: 0 for d in jw}
    N = 20000
    for _ in range(N):
        if jan and jan[1] >= hoje and rnd.random() < 0.85:
            a, b = datetime.fromisoformat(jan[0]), datetime.fromisoformat(jan[1] + "T23:59")
            t = a + (b - a) * rnd.random()
        else:
            t = base + timedelta(days=max(3.0, rnd.gauss(m, sd)))
            while t < agora:
                t += timedelta(days=max(3.0, rnd.gauss(m, sd)))
        if k.get("fase") == "precursor":
            t = min(t, agora + timedelta(hours=rnd.uniform(2, 48)))
        while t <= fim:
            for d, (a, b) in jw.items():
                if a <= t <= b:
                    cont[d] += 1
            t += timedelta(days=max(3.0, rnd.gauss(m, sd)))
    return {d: int(round(100 * c / N)) for d, c in cont.items()}


def parque_por_chance(k, hoje, pn):
    """Regra do parque pelo percentual (pedido de 30/11/2026). Vale de 27/12 a 29/12."""
    if not k or not pn or hoje > PARQUE[0] or hoje < "2026-12-27":
        return None
    if k.get("fase") in ("fonte", "precursor") and hoje in VER_NOITE:
        return None                                    # vulcao() manda ir hoje
    p29, p30, p31 = pn["2026-12-29"], pn["2026-12-30"], pn["2026-12-31"]
    jan = janela_prevista(k.get("previsao"))
    prev = (" O HVO prevê o próximo episódio " + _janela_txt(jan) + ".") if jan else ""
    num = f"Chance de fonte de lava: {p29}% em 29/12, {p30}% em 30/12 e {p31}% em 31/12, a caminho de Kona."
    if p29 >= 40:
        return {"id": "parque_manter", "dia": PARQUE[0], "gravidade": "ajuste",
                "titulo": f"Parque dos vulcões: {p29}% de chance de erupção no dia",
                "motivo": num + prev,
                "plano": "Manter o parque em 29/12 e ficar até o escuro no mirante de Uēkahuna; "
                         "jantar no The Rim. Se a fonte começar antes, o painel avisa na hora."}
    if p30 >= 40 and p30 >= p29 + 15:
        return {"id": "parque_inverter", "dia": PARQUE[0], "gravidade": "troca",
                "titulo": f"Inverter 29 e 30/12: erupção mais provável no dia 30 ({p30}%)",
                "motivo": num + prev,
                "plano": "Fazer em 29/12 o dia de Hamakua (jardim botânico, Akaka, Waipiʻo e o "
                         "Mauna Kea) e o parque em 30/12. O ingresso do jardim é para 30/12: "
                         "ligar para trocar a data, (808) 964-5233; se não der, manter o jardim "
                         "em 30/12 de manhã e ir ao parque à tarde."}
    if max(p29, p30, p31) < 20:
        return {"id": "parque_sem_erupcao", "dia": PARQUE[0], "gravidade": "troca",
                "titulo": f"Parque dos vulcões: só {max(p29, p30, p31)}% de chance de erupção",
                "motivo": num + prev,
                "plano": PLANO_B_HILO}
    return {"id": "parque_meio", "dia": PARQUE[0], "gravidade": "ajuste",
            "titulo": f"Parque dos vulcões: chance média de erupção ({max(p29, p30)}%)",
            "motivo": num + prev,
            "plano": "Manter o parque de dia (Crater Rim, Nāhuku, Chain of Craters). Ficar até o "
                     "escuro só se o painel mostrar a fonte começando; senão, jantar e voltar "
                     "cedo a Hilo para o dia longo de 30/12."}


# ---------------------------------------------------------------- onde ver a erupcao
# NPS (eruption-viewing, 08/09/2026; nota de 07/10/2026): areas de observacao em
# Uekahuna, Kilauea Overlook, Kupina'i Pali e Keanakako'i; o lado de Keanakako'i
# fechou em out/2026. Uekahuna e o mirante aberto mais perto das bocas ativas.
def _rota(lat, lon):
    return f"https://www.google.com/maps/dir/?api=1&destination={lat},{lon}"


MIRANTE = {
    "t": "Uēkahuna: onde ver a erupção", "k": "Kīlauea · mirante", "c": "#B42318",
    "s": "Borda oeste da caldeira, pela Crater Rim Drive West · 45 min de Hilo, 2h15 de Kona",
    "q": "19.4205,-155.2876",
    "n": ["O melhor ponto aberto ao público para ver a fonte de lava: o penhasco de Uēkahuna, "
          "onde ficava o antigo museu Jaggar, de frente para Halemaʻumaʻu. Estacionamento "
          "próprio; à noite o brilho e a fonte aparecem inteiros.",
          "Se o estacionamento lotar: Kīlauea Overlook, 600 m antes na mesma estrada, ou "
          "Kūpinaʻi Pali, do outro lado da caldeira: 20 min a pé (800 m) a partir do "
          "estacionamento do Kīlauea Visitor Center, sem estacionamento próprio.",
          "O lado de Keanakākoʻi está fechado pelo parque desde outubro de 2026: não ir por lá.",
          "Em erupção o parque lota e o estacionamento enche cedo. Lanterna, agasalho, capa e "
          "o passe do carro (titular: Ana Cecília).",
          "Antes de sair, conferir no site do parque se Uēkahuna está aberto e abrir a câmera "
          "ao vivo: a fonte pode durar só algumas horas."],
    "l": [["Rota até o Kīlauea Overlook (alternativa)",
           "https://www.google.com/maps/dir/?api=1&destination=Kilauea+Overlook%2C+Hawaii+Volcanoes+National+Park"],
          ["Rota até o Kīlauea Visitor Center (para o Kūpinaʻi Pali, a pé)",
           "https://www.google.com/maps/dir/?api=1&destination=Kilauea+Visitor+Center%2C+Hawaii+Volcanoes+National+Park"],
          ["Mirantes abertos hoje (site do parque)", "https://www.nps.gov/havo/planyourvisit/eruption-viewing.htm"],
          ["Câmera ao vivo da cratera", "https://www.youtube.com/watch?v=HggWKlZv9yk"]],
}


def chance_curva(k, hoje, fim="2027-01-12"):
    """Curva dia a dia (hoje+1 ate fim): chance (0-100) de haver fonte de lava na noite
    do dia (episodio que comeca entre 20h da vespera e 21h do dia). Mesmo modelo de
    chance_noites. Lista de [dia, pct]."""
    import random
    from datetime import datetime, timedelta, date
    k = k or {}
    d0 = date.fromisoformat(hoje) + timedelta(days=1)
    d1 = date.fromisoformat(fim)
    if d0 > d1:
        return []
    dias = [d0 + timedelta(days=i) for i in range((d1 - d0).days + 1)]
    eps = dict(EPISODIOS)
    ep = k.get("episodio") or {}
    if ep.get("n") and ep.get("inicio"):
        eps[int(ep["n"])] = ep["inicio"]
    m, sd = ritmo(eps)
    base = datetime.fromisoformat(eps[max(eps)])
    agora = datetime.fromisoformat(hoje + "T12:00")
    jan = janela_prevista(k.get("previsao"))
    limite = datetime.combine(d1, datetime.min.time()) + timedelta(hours=21)
    rnd = random.Random(11)
    cont = {d: 0 for d in dias}
    N = 20000
    for _ in range(N):
        if k.get("fase") == "fonte":
            t = agora
        elif jan and jan[1] >= hoje and rnd.random() < 0.85:
            a, b = datetime.fromisoformat(jan[0]), datetime.fromisoformat(jan[1] + "T23:59")
            t = a + (b - a) * rnd.random()
        else:
            t = base + timedelta(days=max(3.0, rnd.gauss(m, sd)))
            while t < agora:
                t += timedelta(days=max(3.0, rnd.gauss(m, sd)))
        vis = set()
        while t <= limite:
            d = (t + timedelta(hours=4)).date()     # comeca depois das 20h: conta na noite seguinte
            if d in cont:
                vis.add(d)
            t += timedelta(days=max(3.0, rnd.gauss(m, sd)))
        for d in vis:
            cont[d] += 1
    return [[d.isoformat(), round(100 * c / N, 1)] for d, c in sorted(cont.items())]
