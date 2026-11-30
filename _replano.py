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
        "ruim": "Ficar na península: aquário e Cannery Row à tarde, 17-Mile Drive se der uma "
                "janela seca. Bixby fica para outra viagem.",
        "atencao": "Ir a Bixby de manhã, das 8h às 10h30, e deixar o aquário para a tarde."},
    "oahu_sentido": {
        "atencao": "Inverter o laço: H-2 até o North Shore de manhã, Kualoa e Kailua à "
                   "tarde, Hanauma só se a reserva já estiver feita."},
    "northshore": {},
    "snorkel": {
        "ruim": "Remarcar o catamarã para 03/01 (praias passam para 02/01). O snorkel "
                "noturno com as mantas, na Keauhou Bay protegida, continua.",
        "atencao": "O catamarã sai, mas a água fica turva. Se der para remarcar para 03/01 "
                   "com mar melhor, remarcar."},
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
    "Hilo": "Ir hoje à noite: sair de Hilo às 17h15, 47 km e 45 minutos pela SR-11, "
            "Kīlauea Overlook ou Keanakākoʻi ao escurecer (poente perto de 17h55), volta "
            "por volta de 21h30. Agasalho e lanterna. O que estava no fim de tarde fica para "
            "amanhã.",
    "Kona": "Ir hoje: sair de Kona às 15h, 2h15 pela SR-11 por Nāʻālehu (ou pela Saddle "
            "Road), mirante ao escurecer, jantar na Volcano House ou em Volcano Village e volta "
            "às 20h30, chegando perto de 23h. Tanque cheio antes de sair. O programa da tarde "
            "de hoje passa para outro dia de Kona.",
}


def _br(dia):
    return dia[8:10] + "/" + dia[5:7]


def mudancas(decisoes, kilauea=None, hoje=""):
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
    v = vulcao(kilauea, hoje)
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
            "plano": PLANO_VULCAO[base]}
