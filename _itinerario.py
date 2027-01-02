"""Itinerario do dia no Google Maps: junta, em ordem de horario, o hotel de onde
se sai, os trechos com endereco, a agenda (carro, ingresso, mesa), a missa, as
refeicoes e o hotel onde se dorme. Um dia pode ser fixado a mao em FIXOS."""
import re
import unicodedata
from datetime import date, timedelta
from urllib.parse import quote

PADRAO_REF = {"Café da manhã": 7 * 60 + 30, "Almoço": 12 * 60 + 30, "Lanche": 15 * 60 + 30,
              "Jantar": 19 * 60}
MAX_PONTOS = 11          # origem + 9 paradas + destino: o maximo do link do Google Maps

_AMB = ("The Ambassador of Waikiki", "The Ambassador Hotel of Waikiki, 2040 Kuhio Ave, Honolulu, HI")
_HILO = ("Hilo Hawaiian Hotel", "Hilo Hawaiian Hotel, 71 Banyan Dr, Hilo, HI")
_KONA = ("Outrigger Kona Resort & Spa", "Outrigger Kona Resort and Spa, 78-128 Ehukai St, Kailua-Kona, HI")
_HLAX = ("Holiday Inn LAX", "Holiday Inn Los Angeles LAX Airport, 9901 S La Cienega Blvd, Los Angeles, CA")
_GOSBY = ("Gosby House Inn", "Gosby House Inn, 643 Lighthouse Ave, Pacific Grove, CA")
_CATEDRAL = ("Missa na Catedral", "Kamiano Center, 1159 Fort Street Mall, Honolulu, HI")
_STJOSEPH = ("Missa em St. Joseph", "St. Joseph Catholic Church, 43 Kapiolani St, Hilo, HI")
_STMICHAEL = ("Missa em St. Michael", "St. Michael the Archangel Church, 75-5769 Alii Dr, Kailua-Kona, HI")

# dia -> [(nome do trecho, [(rotulo, busca)])]. Dias conferidos a mao (07/12/2026): os
# que tem voo no meio (dois mapas) e os que a montagem automatica deixava sem os
# passeios ou fora de ordem. Os demais saem da montagem automatica.
FIXOS = {
    "2026-12-21": [("", [("Aeroporto de Los Angeles", "Los Angeles International Airport"),
                         _HLAX, ("Chipotle", "Chipotle, 6719 La Tijera Blvd, Los Angeles, CA 90045"),
                         ("Missa · Our Saviour e USC Caruso", "USC Caruso Catholic Center, 844 W 32nd St, Los Angeles"),
                         _HLAX])],
    "2026-12-24": [
        ("Pacific Grove a LAX", [
            _GOSBY, ("Missa · Old Mission Santa Barbara", "Old Mission Santa Barbara, 2201 Laguna St, Santa Barbara, CA"),
            ("Taco Bell, Santa Barbara", "Taco Bell, 821 N Milpas St, Santa Barbara, CA"),
            ("Devolver o carro", "Alamo Rent A Car, 5251 W 98th St, Los Angeles, CA")]),
        ("Honolulu", [
            ("Aeroporto de Honolulu", "Daniel K. Inouye International Airport, Honolulu, HI"),
            _AMB, ("Musubi Cafe Iyasume", "Musubi Cafe Iyasume, 2427 Kuhio Ave, Honolulu, HI"),
            _CATEDRAL, _AMB])],
    "2026-12-27": [("", [
        _AMB, ("Island Vintage Coffee", "Island Vintage Coffee, Royal Hawaiian Center, Honolulu, HI"),
        ("Missa em St. Augustine", "St. Augustine by-the-Sea, 130 Ohua Ave, Honolulu, HI"),
        ("Retirar o carro", "1778 Ala Moana Blvd, Honolulu, HI"),
        ("Hanauma Bay", "Hanauma Bay Nature Preserve, Honolulu, HI"),
        ("Makapuʻu Point", "Makapuu Point Lookout, Waimanalo, HI"),
        ("Kalapawai Market", "Kalapawai Market, 306 S Kalaheo Ave, Kailua, HI"),
        ("Kailua Beach", "Kailua Beach Park, Kailua, HI"),
        ("Kualoa", "Kualoa Regional Park, Kaneohe, HI"),
        ("Giovanni's Shrimp Truck", "Giovanni's Shrimp Truck, 56-505 Kamehameha Hwy, Kahuku, HI"),
        ("Sunset Beach", "Sunset Beach Park, Haleiwa, HI"),
        ("Waimea Bay", "Waimea Bay Beach Park, Haleiwa, HI"),
        ("Food trucks de Haleʻiwa", "Haleiwa food trucks, Kamehameha Hwy, Haleiwa, HI"),
        _AMB])],
    "2026-12-28": [
        ("Honolulu", [_AMB, _CATEDRAL,
                      ("Nico's Pier 38", "Nico's Pier 38, 1129 N Nimitz Hwy, Honolulu, HI"),
                      ("Devolver o carro", "Daniel K. Inouye International Airport, Honolulu, HI")]),
        ("Hilo", [("Retirar o Jeep", "Hilo International Airport, Hilo, HI"), _HILO,
                  ("Kuhio Grille", "Kuhio Grille, 80 Pauahi St, Hilo, HI"), _HILO])],
    "2026-12-30": [("", [
        _HILO, _STJOSEPH, ("Hawaiian Style Cafe", "Hawaiian Style Cafe, 681 Manono St, Hilo, HI"),
        ("Akaka Falls", "Akaka Falls State Park, Honomu, HI"),
        ("Jardim tropical", "Hawaii Tropical Botanical Garden, 27-717 Old Mamalahoa Hwy, Papaikou, HI"),
        ("Waipiʻo Valley Lookout", "Waipio Valley Lookout, Honokaa, HI"),
        ("Big Island Brewhaus", "Big Island Brewhaus, 64-1066 Mamalahoa Hwy, Waimea, HI"),
        ("Foodland de Waimea", "Foodland Waimea, 67-1185 Mamalahoa Hwy, Waimea, HI"),
        ("Mauna Kea VIS", "Mauna Kea Visitor Information Station, HI"),
        ("Cume do Mauna Kea", "Mauna Kea Summit, HI"), _HILO])],
    "2026-12-29": [("", [
        _HILO, _STJOSEPH, ("Ken's House of Pancakes", "Ken's House of Pancakes, 1730 Kamehameha Ave, Hilo, HI"),
        ("Rainbow Falls", "Rainbow Falls, Hilo, HI"),
        ("Carlsmith Beach Park", "Carlsmith Beach Park, Hilo, HI"),
        ("Suisan Fish Market", "Suisan Fish Market, 93 Lihiwai St, Hilo, HI"),
        ("Richardson Ocean Park", "Richardson Ocean Park, Hilo, HI"), _HILO])],
    "2026-12-31": [("", [
        _HILO, _STJOSEPH, ("Ken's House of Pancakes", "Ken's House of Pancakes, 1730 Kamehameha Ave, Hilo, HI"),
        ("Kilauea General Store", "Kilauea General Store, Volcano, HI"),
        ("Kīlauea Overlook", "Kilauea Overlook, Hawaii Volcanoes National Park, HI"),
        ("Nāhuku", "Nahuku Thurston Lava Tube, Hawaii Volcanoes National Park, HI"),
        ("Hōlei Sea Arch", "Holei Sea Arch, Hawaii Volcanoes National Park, HI"),
        ("Punaluʻu", "Punaluu Black Sand Beach, Pahala, HI"), _KONA])],
    "2027-01-02": [("", [
        _KONA, ("Immaculate Conception", "Immaculate Conception Church, 76-5960 Mamalahoa Hwy, Holualoa, HI"),
        _KONA, ("Kahaluʻu Bay", "Kahaluu Beach Park, 78-6710 Alii Dr, Kailua-Kona, HI"),
        ("KTA Keauhou", "KTA Super Stores Keauhou, 78-6831 Alii Dr, Kailua-Kona, HI"),
        ("Los Habaneros", "Los Habaneros, 78-6831 Alii Dr, Kailua-Kona, HI"),
        _KONA, ("Broke Da Mouth Grindz", "Broke Da Mouth Grindz, 74-5565 Luhia St, Kailua-Kona, HI"), _KONA])],
    "2027-01-03": [("", [
        _KONA, ("Painted Church", "St. Benedict's Painted Church, 84-5140 Painted Church Rd, Captain Cook, HI"),
        ("Two Step", "Two Step, Honaunau Bay, Captain Cook, HI"),
        ("Pine Tree Cafe", "Pine Tree Cafe, 73-4040 Hulikoa Dr, Kailua-Kona, HI"),
        ("Puʻukoholā Heiau", "Puukohola Heiau National Historic Site, Kawaihae, HI"),
        ("Waialea Bay", "Waialea Beach, Puako, HI"), _KONA])],
    "2027-01-04": [("Kona", [
        _KONA, _STMICHAEL, ("Da Poke Shack", "Da Poke Shack, 76-6246 Alii Dr, Kailua-Kona, HI"),
        ("Devolver o Jeep", "Ellison Onizuka Kona International Airport, Kailua-Kona, HI")])],
    "2027-01-05": [("", [
        _HLAX, ("Gjusta", "Gjusta, 320 Sunset Ave, Venice, CA"),
        ("Calçadão de Venice", "Venice Beach Boardwalk, Venice, CA"),
        ("Canais de Venice", "Venice Canals, Venice, CA"),
        ("Missa em St. Monica", "St. Monica Catholic Community, 725 California Ave, Santa Monica, CA"),
        ("Gjelina", "Gjelina, 1429 Abbot Kinney Blvd, Venice, CA"),
        ("Salt & Straw", "Salt & Straw, 1357 Abbot Kinney Blvd, Venice, CA"),
        ("Píer de Santa Monica", "Santa Monica Pier, Santa Monica, CA"),
        ("Versailles", "Versailles, 10319 Venice Blvd, Los Angeles, CA"), _HLAX])],
}


def _min(h):
    m = re.match(r"(\d{1,2})[:h](\d{2})?", h or "")
    return int(m.group(1)) * 60 + int(m.group(2) or 0) if m else None


def _chave(q):
    t = unicodedata.normalize("NFD", q.split(",")[0].lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in t if unicodedata.category(c) != "Mn"))


def paradas(dia, perna, agenda, missa, refeicoes, hoteis):
    """[(nome do trecho, [(rotulo, busca)])]. missa = (hora, nome, busca) ou None."""
    if dia in FIXOS and not (perna or {}).get("troca"):
        return FIXOS[dia]
    ontem = (date.fromisoformat(dia) - timedelta(days=1)).isoformat()
    L = []                                   # (minuto, ordem, rotulo, busca)
    if hoteis.get(ontem):
        L.append((0, 0, hoteis[ontem][0], hoteis[ontem][1]))
    if perna:
        dest = perna.get("destinos", {})
        for hora, oque, _, _ in perna["trechos"]:
            if dest.get(hora):
                L.append((_min(hora), 1, oque, dest[hora]))
    for i in agenda:
        if i["tipo"] in ("carro", "ingresso", "mesa") and i.get("busca") and _min(i["hora"]) is not None:
            L.append((_min(i["hora"]), 2, i["titulo"], i["busca"]))
    if missa and _min(missa[0]) is not None:
        t = _min(missa[0])
        L.append((t + 24 * 60 if t < 4 * 60 else t, 2, "Missa · " + missa[1], missa[2]))
    for r in refeicoes:
        if r.get("busca"):
            t = _min(r.get("hora") or "")
            L.append((PADRAO_REF.get(r["ref"], 720) if t is None else t, 3, r["nome"], r["busca"]))
    if hoteis.get(dia) and dia != "2027-01-04":     # 04/01 termina no aeroporto de Kona
        L.append((23 * 60 + 30, 4, hoteis[dia][0], hoteis[dia][1]))
    L.sort(key=lambda x: (x[0], x[1]))
    hotel = {_chave(h[1]) for h in (hoteis.get(ontem), hoteis.get(dia)) if h}
    out, vistos = [], set()
    for _, _, rot, q in L:
        k = _chave(q)
        if out and _chave(out[-1][1]) == k:
            continue                          # mesmo lugar em seguida
        if k in vistos and k not in hotel:
            continue                          # lugar ja visitado no dia
        vistos.add(k)
        out.append((rot if rot.startswith("Missa") else q.split(",")[0], q))
    return [("", out)]


def links(trechos):
    """[(rotulo do botao, url, [rotulos das paradas])]. Trecho longo vira duas partes."""
    partes = []
    for nome, ps in trechos:
        if len(ps) < 2:
            continue
        if len(ps) <= MAX_PONTOS:
            partes.append((nome, ps))
        else:
            m = len(ps) // 2
            partes += [((nome + ", " if nome else "") + "1ª parte", ps[:m + 1]),
                       ((nome + ", " if nome else "") + "2ª parte", ps[m:])]
    out = []
    for nome, p in partes:
        u = ("https://www.google.com/maps/dir/?api=1&origin=" + quote(p[0][1])
             + "&destination=" + quote(p[-1][1]))
        if len(p) > 2:
            u += "&waypoints=" + quote("|".join(q for _, q in p[1:-1]))
        rot = "Itinerário no mapa" if len(partes) == 1 else "Mapa: " + nome
        out.append((rot, u + "&travelmode=driving", [r for r, _ in p]))
    return out


# 15/12/2026: os dias de Kona passaram a ter roteiro hora a hora (praias); a rota sai dele.
for _d in ("2027-01-02", "2027-01-03", "2027-01-04"):
    FIXOS.pop(_d, None)
