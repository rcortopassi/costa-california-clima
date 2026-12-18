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
        "ruim": "Sem Two Step hoje: sair direto para o tour de café às 11h30, ou tentar a parte "
                "rasa de Kahaluʻu, ao lado do hotel, antes de sair.",
        "atencao": "Olhar o mar na chegada ao Two Step: se a entrada pelos degraus estiver "
                   "batendo, não entrar e seguir para a fazenda de café."},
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
    "snorkel_hilo": {
        "ruim": "Sem Richardson. Carlsmith só se o salva-vidas liberar; senão, Rainbow Falls, "
                "Liliʻuokalani Gardens e o centro de Hilo.",
        "atencao": "Só Carlsmith, a lagoa protegida pelo recife. Richardson só se o "
                   "salva-vidas liberar."},
    "parque_vulcao": {
        "ruim": "Encurtar o parque: Crater Rim e Nāhuku, sem a Chain of Craters, e seguir "
                "para Punaluʻu e Kona.",
        "atencao": "Ir mesmo assim, com capa: a cratera abre e fecha em minutos. Nāhuku e a "
                   "Chain of Craters funcionam na chuva."},
    "punaluu": {
        "ruim": "Punaluʻu só se estiver seco na hora; senão, almoço no carro e direto para Kona.",
        "atencao": "Parada curta em Punaluʻu."},
    "praias_kona": {
        "ruim": "Trocar com 01/01: Kaunaʻoa e Waialea no dia 1º, e Makalawena em 03/01 (de manhã, "
                "saindo até 14h para a missa das 16h) se o mar lá estiver melhor; senão, resort.",
        "atencao": "Ficar em Kaunaʻoa, a mais abrigada; em Waialea, só perto da areia."},
}

PLANO_B.update({
    "praia_mak": {
        "ruim": "Sem Makalawena hoje. Se Kohala estiver melhor, trocar com 03/01: Kaunaʻoa e "
                "Waialea hoje. Senão, piscina do resort e brunch no Island Lava Java.",
        "atencao": "Ir a Kua Bay em vez de Makalawena: asfalto até a areia, e se o mar não "
                   "deixar entrar a volta é rápida."},
    "praia_magic": {
        "ruim": "Pular Magic Sands: piscina do hotel até a missa das 16h.",
        "atencao": "Magic Sands só para olhar e molhar os pés; banho na piscina do hotel."},
    "praia_kua": {
        "ruim": "Sem Kua Bay: manhã no resort, poke no Da Poke Shack às 11h e aeroporto.",
        "atencao": "Ir, mas sem contar com banho de mar: com onda quebrando na areia, só "
                   "molhar os pés."},
})

# Sol e mar calmo: a praia do dia entra sozinha como sugestao (pedido de 15/12/2026).
DICA = {
    "praia_mak": "É o dia de Makalawena: sair às 9h30, com água e piquenique. Roteiro hora a "
                 "hora logo abaixo.",
    "praia_magic": "Tarde livre com sol: Magic Sands às 13h15, a 5 minutos do hotel, antes da "
                   "missa das 16h.",
    "praias_kona": "Dia de Kaunaʻoa e Waialea: sair às 7h45 para pegar vaga em Kaunaʻoa. Roteiro "
                   "hora a hora logo abaixo.",
    "praia_kua": "Dá praia antes do voo: Kua Bay das 11h30 às 13h, com o poke para viagem. "
                 "Jeep de volta às 14h.",
}

# Atencao que nao muda o roteiro: so informa (ex.: cratera sem erupcao).
SO_INFORMA = {"kilauea", "northshore"}

# Dias na Big Island e onde voces dormem: decide de onde sai a ida ao vulcao.
BASE_BI = {"2026-12-28": "Hilo", "2026-12-29": "Hilo", "2026-12-30": "Hilo",
           "2026-12-31": "Kona", "2027-01-01": "Kona", "2027-01-02": "Kona",
           "2027-01-03": "Kona", "2027-01-04": "Kona"}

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
# Regra do Rafael (07/12/2026): erupcao em qualquer dia da Big Island faz daquele dia o
# dia do parque, com o programa antigo; o programa perdido vai para o dia que estava
# reservado ao parque (31/12) ou, nos dias de Kona, para 01/01, o dia livre.
PARQUE_COMPLETO = ("Crater Rim e os mirantes (Uēkahuna, Kīlauea Overlook, Steam Vents), Nāhuku, a "
                   "Chain of Craters até o mar e o mirante de Uēkahuna até o escuro, com jantar no "
                   "The Rim, na Volcano House (reserva pelo (808) 930-6910)")
PLANO_VULCAO_DIA = {
    "2026-12-28": "Ir agora: assim que pegar o Jeep em Hilo, direto para o mirante de Uēkahuna "
                  "(45 min pela SR-11). Ficar enquanto a fonte durar e voltar a Hilo para o "
                  "check-in e o jantar; o hotel recebe a qualquer hora. O resto da Big Island "
                  "segue como está.",
    "2026-12-29": "Hoje vira o dia do parque: " + PARQUE_COMPLETO + ". De Hilo são 45 min. O "
                  "snorkel de hoje (Carlsmith e Richardson) passa para 31/12, no lugar do parque: "
                  "das 8h às 10h30, e depois Kona por Punaluʻu, só com uma parada no Kīlauea "
                  "Overlook.",
    "2026-12-30": "Hoje vira o dia do parque: " + PARQUE_COMPLETO + ". De Hilo são 45 min. O "
                  "programa de hoje passa para 31/12, no lugar do parque: jardim botânico, Akaka "
                  "Falls e Waipiʻo, almoço em Waimea e descida para Kona, que já é o caminho, com "
                  "check-in no fim da tarde. O ingresso do jardim é para 30/12: ligar para trocar "
                  "a data, (808) 964-5233. O Mauna Kea à noite não cabe em 31/12 (PIKO às 20h30): "
                  "vai para a noite de 01/01, a 1h30 de Kona pela Saddle Road.",
    "2026-12-31": "Hoje já é o dia do parque, a caminho de Kona: ficar no mirante de Uēkahuna "
                  "enquanto a fonte durar. Para o PIKO às 20h30, sair do parque até 17h45 (2h15 "
                  "até Kona); se a fonte estiver forte, pular a Chain of Craters e Punaluʻu.",
    "2027-01-01": "Hoje vira o dia do parque, saindo de Kona: " + PARQUE_COMPLETO + ". São 2h15 "
                  "pela SR-11, tanque cheio antes. Missa das 7h na Painted Church, que fica no "
                  "caminho. Nada se perde: hoje era o dia livre.",
    "2027-01-02": "Hoje vira o dia do parque, saindo de Kona (2h15 pela SR-11, tanque cheio): "
                  "Crater Rim, Nāhuku e o mirante enquanto a fonte durar. Missa: a das 18h em "
                  "St. John the Baptist, em Kealakekua, que fica no caminho da volta (sair do "
                  "parque até 15h45). O Two Step e o tour de "
                  "café ficam para trás.",
    "2027-01-03": "Hoje vira o dia do parque, saindo de Kona (2h15 pela SR-11, tanque cheio): "
                  "Crater Rim, Nāhuku e o mirante enquanto a fonte durar. Missa de preceito antes "
                  "de sair: a das 7h na St. Michael, com saída às 8h. Kaunaʻoa e "
                  "Waialea passam para 01/01, se ainda não passou; senão, ficam para trás.",
    "2027-01-04": "Hoje não dá para ir: o carro volta às 14h no aeroporto de Kona e o parque fica "
                  "a 2h15. Ver pela câmera ao vivo.",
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


# Base desde 07/12/2026 (pedido do Rafael): 29/12 e dia de snorkel em Hilo (Carlsmith e
# Richardson) e o parque fica para 31/12, no caminho para Kona. Com erupcao, o parque vem antes.
PLANO_PARQUE_29 = (
    "Trocar 29/12: parque hoje. Crater Rim, Nāhuku e Chain of Craters de dia, e o mirante de "
    "Uēkahuna até o escuro; jantar no The Rim, na Volcano House (reserva pelo (808) 930-6910). "
    "O snorkel em Carlsmith e Richardson passa para a manhã de 31/12 (8h às 10h30), e a ida a "
    "Kona segue direto por Punaluʻu, com só uma parada no Kīlauea Overlook.")


def parque_sem_erupcao(k, hoje):
    """Sem percentual: so traz o parque para 29/12 se o HVO previr episodio nestes dias."""
    if not k or not k.get("fase") or hoje > PARQUE[0] or hoje < "2026-12-27":
        return None
    if k["fase"] in ("fonte", "precursor"):
        return None                        # vulcao() cuida: e para ir
    jan = janela_prevista(k.get("previsao") or k.get("sinopse"))
    if jan and jan[0] <= "2026-12-30" and jan[1] >= PARQUE[0]:
        return {"id": "parque_previsto", "dia": PARQUE[0], "gravidade": "troca",
                "titulo": "Parque dos vulcões: erupção prevista para estes dias",
                "motivo": "O HVO prevê o próximo episódio " + _janela_txt(jan) + ".",
                "plano": PLANO_PARQUE_29}
    return None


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
        if dec.get("veredito") == "bom" and dec.get("id") in DICA:
            out.append({"id": dec["id"] + "_sol", "dia": dec["dia"], "gravidade": "dica",
                        "titulo": "Dia de sol: " + dec["titulo"],
                        "motivo": dec.get("motivo", "") + " " + dec.get("numeros", "").capitalize() + ".",
                        "plano": DICA[dec["id"]]})
    for dec in decisoes or []:
        cid = dec.get("id")
        orig = NOITE_ORIGINAL.get(cid)
        if orig and dec.get("veredito") != "espera" and dec["dia"] != orig:
            if cid == "kilauea":
                # ida noturna depois do jantar: nao desloca o programa de dia nenhum
                if dec.get("veredito") == "bom":
                    out.append({"id": "kilauea_noite", "dia": dec["dia"], "gravidade": "ajuste",
                                "titulo": "Kīlauea Caldera: a melhor noite é " + _br(dec["dia"]),
                                "motivo": "Em erupção e com céu mais aberto nesta noite.",
                                "plano": "Ir ao mirante de Uēkahuna depois do jantar: 45 min de "
                                         "Hilo pela SR-11. O resto do dia não muda."})
                continue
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
                     + ("" if hoje == "2027-01-04" else
                        " A fonte dura poucas horas: largar o que estiver fazendo." if fonte else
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


def _proximo(rnd, base, agora, m, sd):
    """Inicio do proximo episodio, dado que ele ainda NAO aconteceu ate agora. Atraso nao
    apaga o episodio: sorteia de novo ate cair depois de agora (antes, o modelo pulava o
    episodio atrasado e empurrava a chance para o ciclo seguinte)."""
    from datetime import timedelta
    for _ in range(300):
        t = base + timedelta(days=max(3.0, rnd.gauss(m, sd)))
        if t >= agora:
            return t
    return agora + timedelta(days=rnd.expovariate(1 / 2.0))   # muito atrasado: iminente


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
    jan = janela_prevista(k.get("previsao") or k.get("sinopse")) if k.get("fase") != "fonte" else None
    rnd = random.Random(42)
    ok, N = 0, 20000
    for _ in range(N):
        if jan and jan[1] >= hoje and rnd.random() < 0.85:   # a janela do HVO as vezes erra
            a, b = datetime.fromisoformat(jan[0]), datetime.fromisoformat(jan[1] + "T23:59")
            a = max(a, agora)
            t = a + (b - a) * rnd.random()
        else:
            t = _proximo(rnd, base, agora, m, sd)
        while t <= fim:
            if t >= ini:
                ok += 1
                break
            t += timedelta(days=max(3.0, rnd.gauss(m, sd)))
    return int(round(100 * ok / N / 5) * 5)


# Janela em que uma fonte que COMECA nesse intervalo ainda esta ativa no momento
# de ver (episodios duram de horas a um dia). 31/12 e de dia, a caminho de Kona.
VER_NOITE = {"2026-12-28": ("2026-12-27T20:00", "2026-12-28T20:00"),
             "2026-12-29": ("2026-12-28T20:00", "2026-12-29T20:00"),
             "2026-12-30": ("2026-12-29T20:00", "2026-12-30T20:00"),
             "2026-12-31": ("2026-12-30T20:00", "2026-12-31T20:00"),
             # Regra do Rafael (17/12/2026): havendo erupcao, vao ao parque a qualquer hora e
             # largando o que for. Por isso as janelas cobrem a estadia inteira, sem buracos.
             "2027-01-01": ("2026-12-31T20:00", "2027-01-01T20:00"),
             "2027-01-02": ("2027-01-01T20:00", "2027-01-02T20:00"),
             "2027-01-03": ("2027-01-02T20:00", "2027-01-03T22:00")}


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
    jan = janela_prevista(k.get("previsao") or k.get("sinopse"))
    jw = {d: tuple(datetime.fromisoformat(x) for x in v) for d, v in VER_NOITE.items()}
    fim = max(v[1] for v in jw.values())
    rnd = random.Random(7)
    cont = {d: 0 for d in jw}
    N = 20000
    for _ in range(N):
        if jan and jan[1] >= hoje and rnd.random() < 0.85:
            a, b = datetime.fromisoformat(jan[0]), datetime.fromisoformat(jan[1] + "T23:59")
            a = max(a, agora)
            t = a + (b - a) * rnd.random()
        else:
            t = _proximo(rnd, base, agora, m, sd)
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
    jan = janela_prevista(k.get("previsao") or k.get("sinopse"))
    prev = (" O HVO prevê o próximo episódio " + _janela_txt(jan) + ".") if jan else ""
    num = f"Chance de fonte de lava: {p29}% em 29/12, {p30}% em 30/12 e {p31}% em 31/12, a caminho de Kona."
    if p29 >= 40:
        return {"id": "parque_antes", "dia": PARQUE[0], "gravidade": "troca",
                "titulo": f"Parque dos vulcões em 29/12: {p29}% de chance de erupção no dia",
                "motivo": num + prev, "plano": PLANO_PARQUE_29}
    if max(p29, p30) >= 20:
        return {"id": "parque_meio", "dia": PARQUE[0], "gravidade": "ajuste",
                "titulo": f"Kīlauea: chance média de erupção ({max(p29, p30)}%)",
                "motivo": num + prev,
                "plano": "Manter o snorkel em 29/12. Se a fonte começar, largar tudo e ir: de Hilo "
                         "ao mirante são 45 min. Sem erupção, o parque fica para 31/12."}
    return None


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
    jan = janela_prevista(k.get("previsao") or k.get("sinopse"))
    limite = datetime.combine(d1, datetime.min.time()) + timedelta(hours=21)
    rnd = random.Random(11)
    cont = {d: 0 for d in dias}
    N = 20000
    for _ in range(N):
        if k.get("fase") == "fonte":
            t = agora
        elif jan and jan[1] >= hoje and rnd.random() < 0.85:
            a, b = datetime.fromisoformat(jan[0]), datetime.fromisoformat(jan[1] + "T23:59")
            a = max(a, agora)
            t = a + (b - a) * rnd.random()
        else:
            t = _proximo(rnd, base, agora, m, sd)
        vis = set()
        while t <= limite:
            d = (t + timedelta(hours=4)).date()     # comeca depois das 20h: conta na noite seguinte
            if d in cont:
                vis.add(d)
            t += timedelta(days=max(3.0, rnd.gauss(m, sd)))
        for d in vis:
            cont[d] += 1
    return [[d.isoformat(), round(100 * c / N, 1)] for d, c in sorted(cont.items())]
