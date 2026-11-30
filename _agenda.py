"""Agenda confirmada da viagem, do app Meu Agente (agência Elabora), lida em
30/11/2026. Cada dia tem os itens com hora: voos, carros, hotéis, ingressos e
mesas. A pagina desenha um cartao por item, no estilo do app."""


def voo(num, cia, de, de_iata, sai, para, para_iata, chega, dur, mais1=False):
    return {"tipo": "voo", "hora": sai, "num": num, "cia": cia, "de": de, "de_iata": de_iata,
            "sai": sai, "para": para, "para_iata": para_iata, "chega": chega, "dur": dur,
            "mais1": mais1}


def item(tipo, hora, titulo, sub="", busca=""):
    return {"tipo": tipo, "hora": hora, "titulo": titulo, "sub": sub, "busca": busca}


AGENDA = {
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
        item("hotel", "", "Gosby House Inn", "2 noites · recepção das 9h às 18h · Pacific Grove",
             "Gosby House Inn, 643 Lighthouse Ave, Pacific Grove, CA"),
    ],
    "2026-12-23": [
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
        item("ingresso", "08:30", "Hawaii Tropical Botanical Garden", "Entrada geral, 2 ingressos",
             "Hawaii Tropical Botanical Garden, 27-717 Old Mamalahoa Hwy, Papaikou, HI"),
    ],
    "2026-12-31": [
        item("hotel", "16:00", "Outrigger Kona Resort & Spa", "4 noites · Keauhou",
             "Outrigger Kona Resort and Spa, 78-128 Ehukai St, Kailua-Kona, HI"),
        item("mesa", "20:30", "PIKO, réveillon", "No resort · mesa para 2 · confirmação 214390",
             "Outrigger Kona Resort and Spa, 78-128 Ehukai St, Kailua-Kona, HI"),
    ],
    "2027-01-01": [
        item("mesa", "20:00", "Big Kahuna Beach Grill", "Kailua-Kona · mesa para 2 · reservada pela agência",
             "Big Kahuna Beach Grill, 75-5663 Palani Rd, Kailua-Kona, HI"),
    ],
    "2027-01-04": [
        item("carro", "14:00", "Devolução do Jeep", "Aeroporto de Kona",
             "Ellison Onizuka Kona International Airport, Kailua-Kona, HI"),
        voo("AA 58", "American", "Kona", "KOA", "16:30", "Los Angeles", "LAX", "23:59", "5h29"),
        item("hotel", "", "Holiday Inn Los Angeles - LAX Airport", "2 noites · transfer do aeroporto",
             "Holiday Inn Los Angeles LAX Airport, 9901 S La Cienega Blvd, Los Angeles, CA"),
    ],
    "2027-01-06": [
        voo("UA 491", "United", "Los Angeles", "LAX", "00:59", "Houston", "IAH", "06:16", "3h17"),
        voo("UA 1916", "United", "Houston", "IAH", "09:34", "Panamá", "PTY", "14:45", "4h11"),
        voo("CM 205", "Copa", "Panamá", "PTY", "16:27", "Brasília", "BSB", "00:50", "6h23", mais1=True),
    ],
}
