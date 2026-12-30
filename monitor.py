#!/usr/bin/env python3
"""Honeymoon - clima, estrada, mar e missa de cada dia da viagem de dezembro de 2026.

Roda no GitHub Actions de 6 em 6 horas, publica a pagina no PythonAnywhere e
manda o resumo por Telegram/ntfy. So stdlib.

Variaveis de ambiente:
  PA_TOKEN        - token da API do PythonAnywhere (o mesmo de painel/.env)
  PA_USER         - usuario do PythonAnywhere (default: rafaelcortopassi)
  NTFY_TOPIC      - topico secreto do ntfy.sh
  TELEGRAM_TOKEN  - bot do Telegram (@dfcarvalho_bot)
  TELEGRAM_CHAT   - chat de destino

Fontes (todas sem chave de API):
  Open-Meteo          previsao horaria e diaria
  api.weather.gov     avisos oficiais do NWS (exige User-Agent)
  roads.dot.ca.gov    condicao das rodovias, Caltrans
  cpc.ncep.noaa.gov   boletim ENSO (El Nino)
"""

import hashlib
import html as html_mod
import json
import os
import re
import sys
import time
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import _replano  # regras do parque dos vulcoes e planos B
from urllib.parse import quote
from urllib.request import Request, urlopen

AQUI = Path(__file__).resolve().parent
STATE = AQUI / "state" / "state.json"
HIST = AQUI / "state" / "history.json"
GEO = AQUI / "state" / "geo.json"
MAPAS_LOCAL = AQUI / "mapas"

def _carrega_env_local():
    """Le .env.local quando existir, sem sobrepor variavel ja definida. No
    Actions os valores vem dos secrets e o arquivo nem existe."""
    f = AQUI / ".env.local"
    if not f.exists():
        return
    for linha in f.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        k, v = linha.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())


_carrega_env_local()

PA_TOKEN = os.environ.get("PA_TOKEN", "")
PA_USER = os.environ.get("PA_USER", "rafaelcortopassi")
PA_API = "https://www.pythonanywhere.com"
PA_DIR = "honeymoon"
NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "")
TG_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
TG_CHAT = os.environ.get("TELEGRAM_CHAT", "")

LINK_SITE = f"https://{PA_USER}.pythonanywhere.com/{PA_DIR}/"
UA = f"costa-california-clima/1.0 ({os.environ.get('UA_CONTATO') or LINK_SITE})"

PACIFICO = timezone(timedelta(hours=-8))   # PST, sem horario de verao em dezembro
BRT = timezone(timedelta(hours=-3))

# ---------------------------------------------------------------- a viagem
# Datas reais da confirmacao de reserva (lua de mel, 20/12/2026 a 06/01/2027).
VIAGEM = {
    "carro_lax": "2026-12-22T09:00",       # Alamo, 5251 W 98th St (lado leste do LAX)
    "devolve_lax": "2026-12-24T13:00",     # Meu Agente, 30/11/2026
    "voo_honolulu": "2026-12-24T15:18",    # AA 143, trocado por falta de voo
    "carro_oahu": "2026-12-27T10:00",      # 1778 Ala Moana Blvd, Honolulu
    "devolve_oahu": "2026-12-28T10:00",    # aeroporto HNL
    "carro_bi": "2026-12-28T16:00",        # Jeep Wrangler 4x4, aeroporto de Hilo
    "devolve_bi": "2027-01-04T14:00",      # aeroporto de Kona
}

REGIOES = [
    ("go", "Brasil", "America/Sao_Paulo", -3),
    ("ca", "Golden Coast", "America/Los_Angeles", -8),
    ("oahu", "Oʻahu", "Pacific/Honolulu", -10),
    ("bi", "Hawaiʻi", "Pacific/Honolulu", -10),
]

# id, nome, lat, lon, elevacao forcada (None = modelo decide), regiao, papel,
# normal climatologica da janela daquela regiao, mar (pede dado de onda)
PONTOS = [
    # ---- Brasilia e Chapada dos Veadeiros: 12 a 17 de dezembro, normais 2000-2025 (Open-Meteo,
    # janela 12 a 18/12), calculadas em 07/12/2026
    ("bsb", "Brasília (Royal Tulip)", -15.7877, -47.8292, None, "go", "Noite de núpcias",
     {"tmax": 26.9, "tmin": 18.9, "mm": 7.8, "pct": 71, "forte": 53}, False),
    ("altop", "Alto Paraíso de Goiás", -14.1306, -47.5103, None, "go", "Missas de 15 e 16/12",
     {"tmax": 25.3, "tmin": 18.6, "mm": 11.5, "pct": 76, "forte": 60}, False),
    ("saojorge", "São Jorge", -14.1747, -47.8167, None, "go", "Chapada, 14 a 17/12 (Agra Refúgios)",
     {"tmax": 26.1, "tmin": 19.1, "mm": 10.1, "pct": 80, "forte": 62}, False),

    # ---- California: 21 a 24 de dezembro, normais 1995-2025
    ("lax", "Los Angeles", 33.9425, -118.4081, 40, "ca", "Hotel e aeroporto",
     {"tmax": 17.3, "tmin": 7.3, "mm": 3.5, "pct": 24, "forte": 15}, False),
    ("venice", "Venice Beach e Santa Monica", 33.9850, -118.4695, 5, "ca", "Último dia da viagem",
     {"tmax": 17.3, "tmin": 7.3, "mm": 3.5, "pct": 24, "forte": 15}, True),
    ("malibu", "Malibu / El Matador", 34.0387, -118.8747, 10, "ca", "Primeira parada da PCH",
     {"tmax": 17.3, "tmin": 7.3, "mm": 3.5, "pct": 24, "forte": 15}, False),
    ("sb", "Santa Barbara", 34.4208, -119.6982, 15, "ca", "Almoço do dia 22",
     {"tmax": 17.6, "tmin": 8.3, "mm": 4.0, "pct": 27, "forte": 15}, False),
    ("pismo", "Pismo Beach", 35.1428, -120.6413, 15, "ca", "Bosque das monarcas",
     {"tmax": 15.7, "tmin": 8.1, "mm": 3.6, "pct": 31, "forte": 19}, False),
    ("paso", "Paso Robles", 35.6266, -120.6910, None, "ca", "US-101 pelo interior",
     {"tmax": 15.7, "tmin": 8.1, "mm": 3.6, "pct": 31, "forte": 19}, False),
    ("salinas", "Salinas", 36.6777, -121.6555, None, "ca", "US-101, vale da neblina",
     {"tmax": 13.9, "tmin": 8.8, "mm": 2.8, "pct": 35, "forte": 18}, False),
    ("pg", "Pacific Grove", 36.6177, -121.9166, 15, "ca", "Pousada, 2 noites",
     {"tmax": 13.9, "tmin": 8.8, "mm": 2.8, "pct": 35, "forte": 18}, False),
    ("carmel", "Carmel-by-the-Sea", 36.5552, -121.9233, 20, "ca", "Vilarejo e Point Lobos",
     {"tmax": 13.9, "tmin": 8.8, "mm": 2.8, "pct": 35, "forte": 18}, False),
    ("bixby", "Bixby Bridge", 36.3719, -121.9024, 80, "ca", "Big Sur, ida e volta de Carmel",
     {"tmax": 13.9, "tmin": 8.8, "mm": 2.8, "pct": 35, "forte": 18}, False),

    # ---- Oahu: janela 26/12 a 05/01, normais 2000-2025
    ("waikiki", "Waikiki", 21.2760, -157.8270, 3, "oahu", "Hotel, 4 noites",
     {"tmax": 24.3, "tmin": 21.6, "mm": 2.1, "pct": 28, "forte": 8}, True),
    ("diamond", "Diamond Head", 21.2620, -157.8060, 150, "oahu", "Trilha do dia 26, abre 6h",
     {"tmax": 24.3, "tmin": 21.6, "mm": 2.1, "pct": 28, "forte": 8}, False),
    ("hanauma", "Hanauma Bay", 21.2690, -157.6940, 5, "oahu", "Só domingo 27, reserva 2 dias antes",
     {"tmax": 24.3, "tmin": 21.6, "mm": 2.1, "pct": 28, "forte": 8}, True),
    ("makapuu", "Makapuʻu", 21.3100, -157.6500, 60, "oahu", "Mirante do lado leste",
     {"tmax": 24.0, "tmin": 20.8, "mm": 2.5, "pct": 40, "forte": 10}, False),
    ("lanikai", "Kailua e Lanikai", 21.3930, -157.7350, 5, "oahu", "Água clara da Windward Coast",
     {"tmax": 24.0, "tmin": 20.8, "mm": 2.5, "pct": 40, "forte": 10}, True),
    ("kualoa", "Kualoa", 21.5200, -157.8380, 10, "oahu", "Windward Coast",
     {"tmax": 24.0, "tmin": 20.8, "mm": 2.5, "pct": 40, "forte": 10}, False),
    ("northshore", "North Shore", 21.6400, -158.0650, 10, "oahu", "Ondas gigantes do inverno",
     {"tmax": 24.0, "tmin": 20.2, "mm": 1.9, "pct": 45, "forte": 11}, True),
    ("haleiwa", "Haleʻiwa", 21.5930, -158.1030, 10, "oahu", "Food trucks do almoço",
     {"tmax": 24.0, "tmin": 20.2, "mm": 1.9, "pct": 45, "forte": 11}, False),

    # ---- Big Island
    ("hilo", "Hilo", 19.7070, -155.0850, 12, "bi", "Hotel, 3 noites",
     {"tmax": 23.1, "tmin": 17.7, "mm": 5.0, "pct": 72, "forte": 29}, False),
    ("carlsmith", "Carlsmith Beach Park", 19.7335, -155.0277, 3, "bi",
     "Snorkel 1 de 29/12: lagoa calma, com tartarugas",
     {"tmax": 23.1, "tmin": 17.7, "mm": 5.0, "pct": 72, "forte": 29}, True),
    ("richardson", "Richardson Ocean Park", 19.7356, -155.0134, 3, "bi",
     "Snorkel 2 de 29/12: o melhor de Hilo, só com mar calmo",
     {"tmax": 23.1, "tmin": 17.7, "mm": 5.0, "pct": 72, "forte": 29}, True),
    ("kilauea", "Kilauea / HVNP", 19.4200, -155.2870, 1150, "bi", "Cratera e Chain of Craters",
     {"tmax": 19.4, "tmin": 13.7, "mm": 4.4, "pct": 59, "forte": 21}, False),
    ("mk_vis", "Mauna Kea VIS", 19.7600, -155.4560, 2804, "bi",
     "Aclimatação obrigatória, 9.200 pés",
     {"tmax": 12.0, "tmin": 3.0, "mm": 2.6, "pct": 35, "forte": 10}, False),
    ("mk_cume", "Mauna Kea Summit", 19.8207, -155.4681, 4207, "bi",
     "13.796 pés. Só com 4x4 e luz do dia na subida",
     {"tmax": 5.0, "tmin": -3.8, "mm": 2.3, "pct": 33, "forte": 9}, False),
    ("akaka", "Akaka Falls", 19.8550, -155.1520, 400, "bi", "Cachoeira, trilha curta",
     {"tmax": 23.1, "tmin": 17.7, "mm": 5.0, "pct": 72, "forte": 29}, False),
    ("waipio", "Waipiʻo", 20.1170, -155.5880, 300, "bi", "Mirante do vale",
     {"tmax": 23.1, "tmin": 17.7, "mm": 5.0, "pct": 72, "forte": 29}, False),
    ("punaluu", "Punaluʻu", 19.1360, -155.5050, 5, "bi", "Areia preta, travessia do dia 31",
     {"tmax": 22.5, "tmin": 18.0, "mm": 3.2, "pct": 55, "forte": 18}, False),
    ("kona", "Kailua-Kona / Keauhou", 19.5650, -155.9650, 10, "bi", "Resort, 4 noites",
     {"tmax": 27.0, "tmin": 20.0, "mm": 1.8, "pct": 40, "forte": 14}, True),
    ("kahaluu", "Kahaluʻu Bay", 19.5797, -155.9670, 5, "bi", "Snorkel da areia, com tartarugas",
     {"tmax": 27.0, "tmin": 20.0, "mm": 1.8, "pct": 40, "forte": 14}, True),
    ("hapuna", "Hāpuna Beach", 19.9930, -155.8250, 5, "bi", "Praia do dia livre",
     {"tmax": 27.0, "tmin": 20.0, "mm": 1.8, "pct": 40, "forte": 14}, True),
    ("kuabay", "Kua Bay e Makalawena", 19.8103, -156.0060, 5, "bi", "Areia branca, ao norte do aeroporto",
     {"tmax": 27.0, "tmin": 20.0, "mm": 1.8, "pct": 40, "forte": 14}, True),
]

# dia, regiao, titulo, resumo, pontos (o ultimo e o destino), dirige
ETAPAS = [
    ("2026-12-12", "go", "Casamento e noite de núpcias",
     "Depois da festa, Royal Tulip Brasília Alvorada, à beira do lago. Chegada avisada ao hotel "
     "entre 21h e 22h.", ["bsb"], False),
    ("2026-12-13", "go", "Domingo em Brasília",
     "Café da manhã no hotel, saída até o meio-dia e a missa do 3º Domingo do Advento.",
     ["bsb"], False),
    ("2026-12-14", "go", "Brasília à Chapada dos Veadeiros",
     "Cerca de 270 km e 3h40 de carro: BR-020 e GO-118 até Alto Paraíso e mais 37 km pela "
     "GO-239 até a Vila de São Jorge. Hospedagem na Agra Refúgios, casa Jacarandá, ao lado do "
     "parque nacional, até quinta. Check-in das 15h às 19h.", ["bsb", "saojorge"], True),
    ("2026-12-15", "go", "Chapada dos Veadeiros",
     "Dia livre na Chapada. Missa às 19h em Alto Paraíso, a 37 km (40 min) da casa.",
     ["saojorge", "altop"], False),
    ("2026-12-16", "go", "Chapada dos Veadeiros",
     "Dia livre na Chapada. Missa às 19h em Alto Paraíso, a 37 km (40 min) da casa.",
     ["saojorge", "altop"], False),
    ("2026-12-17", "go", "Chapada a Brasília",
     "Check-out até 13h na Agra Refúgios (controle do portão sobre a mesa da sala) e volta a "
     "Brasília, cerca de 3h40 de carro.", ["saojorge", "bsb"], True),
    ("2026-12-21", "ca", "Chegada a Los Angeles",
     "Três voos, pelo Panamá e por Houston, até Los Angeles às 18h10. Transfer do "
     "Holiday Inn. Sem carro: missa das 21h na USC de Uber.", ["lax"], False),
    ("2026-12-22", "ca", "Los Angeles a Pacific Grove",
     "Carro às 9h no LAX. PCH até Malibu, 101 pela orla até Santa Barbara, "
     "101 pelo interior até Pacific Grove. Recepção fecha às 18h.",
     ["lax", "malibu", "sb", "pismo", "paso", "salinas", "pg"], True),
    ("2026-12-23", "ca", "Carmel-by-the-Sea e Big Sur",
     "17-Mile Drive, Bixby Bridge de manhã, Point Lobos, brunch no Stationæry, doces da "
     "Ocean Avenue e o poente no Mission Ranch. Jantar no La Bicyclette às 20h15.",
     ["pg", "carmel", "bixby"], True),
    ("2026-12-24", "ca", "Pacific Grove a Los Angeles",
     "Saída às 3h15, missa às 8h na Old Mission de Santa Barbara. Carro de volta na Alamo até 13h, voo AA 143 "
     "para Honolulu às 15h18, pouso às 19h22. Missa do Galo em Honolulu.",
     ["pg", "salinas", "paso", "pismo", "sb", "lax"], True),
    ("2026-12-25", "oahu", "Natal em Waikiki",
     "Dia todo a pé pela orla. Quase tudo fechado na ilha.", ["waikiki"], False),
    ("2026-12-26", "oahu", "Diamond Head e Pearl Harbor",
     "Diamond Head com entrada das 8h às 9h e USS Arizona Memorial às 15h15 (chegar às "
     "14h15). Ingressos comprados, estão no Meu Agente. Sem carro: o iPhone fica para "
     "o dia 27, com o carro.",
     ["diamond", "waikiki"], False),
    ("2026-12-27", "oahu", "Volta a Oʻahu de carro",
     "Carro às 10h no centro. Único dia com carro na ilha: mirantes da costa leste, "
     "Lanikai, Kualoa, Turtle Bay pela areia e North Shore. Hanauma esgotou.",
     ["makapuu", "lanikai", "kualoa", "northshore", "haleiwa"], True),
    ("2026-12-28", "bi", "Oʻahu a Hilo",
     "Missa às 7h e café perto do hotel. Carro devolvido antes das 10h no HNL, voo AS 1072 para Hilo às 14h25, pouso às 15h21. Jeep 4x4 "
     "às 16h no aeroporto de Hilo.",
     ["hilo"], True),
    ("2026-12-29", "bi", "Snorkel em Hilo",
     "Rainbow Falls cedo, poke no Suisan e snorkel na lagoa de Carlsmith Beach Park (Richardson "
     "saiu por causa do mar alto). Com erupção, o parque dos vulcões vem para hoje e o snorkel vai para 31/12.",
     ["carlsmith", "richardson"], True),
    ("2026-12-30", "bi", "Hamakua Coast e Mauna Kea",
     "Jardim tropical (ingressos comprados), Akaka Falls, Waipiʻo Valley Lookout. À noite, o "
     "Mauna Kea Summit para o poente e as estrelas.",
     ["akaka", "waipio", "mk_vis", "mk_cume"], True),
    ("2026-12-31", "bi", "Hilo a Kona pelo parque dos vulcões",
     "Hawaii Volcanoes National Park no caminho: Crater Rim, Nāhuku e Chain of Craters. "
     "Punaluʻu, check-in em Kona por volta das 17h e réveillon no PIKO às 20h30.",
     ["kilauea", "punaluu", "kona"], True),
    ("2027-01-01", "bi", "Primeiro dia do ano: Makalawena",
     "Missa às 7h, café no resort e a praia mais bonita da ilha, Makalawena, por trilha de 25 "
     "minutos. Com mar grande, Kua Bay ou o resort.", ["kona"], True),
    ("2027-01-02", "bi", "Mar e vida marinha em Kona",
     "Snorkel no Two Step, em Hōnaunau, 40 min ao sul; tour na fazenda de café Greenwell "
     "na volta, almoço, missa às 16h e jantar cedo, com a noite livre no resort.",
     ["kahaluu", "kona"], False),
    ("2027-01-03", "bi", "Praias de Kona e Kohala",
     "Kaunaʻoa (Mauna Kea Beach) cedo e Waialea (Beach 69) em seguida, duas baías abrigadas "
     "de areia branca em Kohala, com snorkel. Volta para a missa das 16h.", ["hapuna", "kona"], True),
    ("2027-01-04", "ca", "Kona a Los Angeles",
     "Kua Bay de manhã, a 10 minutos do aeroporto, com poke para viagem. "
     "Carro de volta às 14h em Kona, voo AA 58 às 16h30, pouso em Los Angeles às 23h59. "
     "Transfer do Holiday Inn.", ["kona", "lax"], True),
    ("2027-01-05", "ca", "Último dia: Venice, Getty Center e Santa Monica",
     "De aplicativo, sem carro. Café no Gjusta às 8h15, calçadão de Venice, Getty Center, missa das "
     "12h10 em St. Monica, almoço no Gjelina às 13h15, Abbot Kinney, píer de Santa Monica no "
     "poente (16h58) e jantar no Versailles às 18h. Saída para o aeroporto às 22h: voo UA 491 "
     "para Houston à 0h59 de 06/01, Panamá e Brasília (pouso à 0h50 de 07/01).",
     ["venice", "lax"], False),
]

# ---------------------------------------------------------------- roteiro
# Trechos com hora, distancia e a estrada exata. Poentes calculados para as
# datas e coordenadas reais, nao copiados de lugar nenhum.
# (hora, o que, como, duracao)
ROTEIRO = [
 {"dia": "2026-12-16", "regiao": "go", "titulo": "Dia livre na Chapada",
  "cabecalho": "Manhã de trilha ou cachoeira perto de São Jorge e missa às 19h em Alto Paraíso",
  "trechos": [
    ("08:00", "Café da manhã na casa", "Sem pressa", "45 min"),
    ("09:00", "Trilha ou cachoeira perto de São Jorge", "Parque nacional (portaria a 1 km da vila) ou "
     "Vale da Lua (5 km). Voltar antes da chuva da tarde, comum em dezembro", "3h30"),
    ("13:00", "Almoço em São Jorge", "Na vila, a poucos minutos da casa", "1h15"),
    ("14:30", "Descanso na casa", "Chuva da tarde", "3h"),
    ("17:30", "Banho e roupa de missa", "", "30 min"),
    ("18:15", "Estrada até Alto Paraíso", "37 km pela GO-239, 40 min. De noite, devagar: animais na pista", "40 min"),
    ("19:00", "Missa no Centro Catequético São José Operário", "Cidade Alta, Alto Paraíso", "1h"),
    ("20:10", "Jantar em Alto Paraíso", "Na rua principal, perto da igreja", "1h15"),
    ("21:30", "Volta à casa", "40 min", "40 min"),
  ],
  "notas": ["Com chuva forte, trocar a trilha por cachoeira de acesso curto e não entrar em rio cheio."]},

 {"dia": "2026-12-17", "regiao": "go", "titulo": "Volta da Chapada a Brasília",
  "cabecalho": "Check-out até 13h, 3h40 de estrada e missa às 18h30 na 914 Sul",
  "trechos": [
    ("08:00", "Café da manhã na casa", "", "45 min"),
    ("09:00", "Última manhã em São Jorge", "Cachoeira curta perto da vila ou descanso", "2h"),
    ("11:00", "Malas e arrumação", "Conferir carregadores e geladeira", "1h"),
    ("12:00", "Check-out na Agra Refúgios", "Deixar o controle do portão sobre a mesa da sala", "15 min"),
    ("12:15", "Almoço em São Jorge", "Antes da estrada", "1h"),
    ("13:15", "Estrada até Brasília", "GO-239, GO-118 e BR-020, cerca de 270 km. Abastecer em Alto Paraíso", "3h40"),
    ("17:00", "Chegada em Brasília", "Banho e roupa de missa", "1h"),
    ("18:10", "Até a 914 Sul", "", "20 min"),
    ("18:30", "Missa na Paróquia Santo Cura d'Ars", "914 Sul", "1h"),
    ("19:40", "Jantar e descanso", "", "livre"),
  ],
  "notas": ["Almoço até 17h30 no máximo por causa do jejum: com almoço às 12h15 não há aperto."]},

 {"dia": "2026-12-20", "regiao": "go", "titulo": "Malas e embarque em Brasília",
  "cabecalho": "Domingo de malas, missa às 12h15 na São Judas Tadeu e aeroporto às 22h para o voo das 2h",
  "trechos": [
    ("09:00", "Café da manhã em casa", "Terminar até 11h30, uma hora antes da comunhão", "45 min"),
    ("09:45", "Malas", "Passaportes, ESTA, cartões, carregadores, adaptador americano, máscara e "
     "snorkel, roupa de missa e casaco para a Califórnia", "1h50"),
    ("11:45", "Saída para a São Judas Tadeu", "908 Sul", "20 min"),
    ("12:15", "Missa do 4º Domingo do Advento", "Paróquia São Judas Tadeu, 908 Sul", "1h"),
    ("13:30", "Almoço", "", "1h15"),
    ("15:00", "Descanso", "A noite será no avião", "3h"),
    ("18:15", "Fechar as malas e conferir documentos", "", "1h15"),
    ("19:45", "Jantar leve em casa", "", "1h"),
    ("21:40", "Até o aeroporto", "", "20 min"),
    ("22:00", "Chegada ao aeroporto e check-in internacional", "4 horas antes do voo, como a agência recomenda", "4h"),
  ],
  "notas": ["Voo para o Panamá às 2h de 21/12, cerca de 6h de viagem."]},

 {"dia": "2026-12-21", "regiao": "ca", "titulo": "Panamá, Houston e Los Angeles",
  "cabecalho": "Três voos até o pouso no LAX às 18h10, Chipotle e missa às 21h na USC (horários locais)",
  "trechos": [
    ("06:01", "Pouso no Panamá", "Horário do Panamá, 2 horas a menos que Brasília. Trânsito sem imigração", "5h30"),
    ("10:30", "Almoço no aeroporto do Panamá", "Na conexão em Houston não haverá tempo de comer. Levar um lanche", "45 min"),
    ("11:35", "Voo UA 1031 para Houston", "4h20 de voo", "4h20"),
    ("14:55", "Pouso em Houston", "Imigração americana, retirar e redespachar as malas, nova inspeção. Conexão de 1h25", "1h25"),
    ("16:20", "Voo UA 1743 para Los Angeles", "3h50 de voo", "3h50"),
    ("18:10", "Pouso no LAX", "Horário de Los Angeles", "30 min"),
    ("18:40", "Transfer do Holiday Inn", "Ponto do shuttle do hotel no LAX", "30 min"),
    ("19:15", "Check-in e banho", "", "20 min"),
    ("19:35", "Jantar no Chipotle", "La Tijera Blvd, 3 km. Terminar até 20h15 (jejum)", "40 min"),
    ("20:25", "Uber até a USC", "20 km", "35 min"),
    ("21:00", "Missa na USC", "Confirmar o horário nas férias", "1h"),
    ("22:05", "Uber de volta ao hotel", "", "35 min"),
  ],
  "notas": ["Com atraso no voo, jantar depois da missa ou pedir o Chipotle no hotel."]},

 {"dia": "2026-12-22", "regiao": "ca", "titulo": "Ida: Los Angeles a Pacific Grove",
  "cabecalho": "Santa Barbara e a Missão, Solvang, missa às 17h30 em Arroyo Grande e jantar no quarto",
  "trechos": [
    ("08:00", "Café da manhã no Holiday Inn", "Incluído para os dois", "45 min"),
    ("09:00", "Retirar o carro na Alamo", "5251 W 98th St, de shuttle. Conferir o tanque e a "
     "franquia antes de sair", "20 min"),
    ("09:20", "LAX até Santa Barbara", "I-405 norte e US-101 pelo San Fernando Valley; de "
     "Ventura em diante a 101 corre na praia", "160 km, 1h50"),
    ("11:10", "Old Mission Santa Barbara", "2201 Laguna St. A rainha das missões, fundada pelos "
     "franciscanos em 1786: igreja, jardim e cemitério. Entrada paga na loja", "45 min"),
    ("11:55", "Até o Courthouse", "1100 Anacapa St, 5 min de carro. Estacionamento municipal: "
     "primeiros 75 minutos de graça", "10 min"),
    ("12:05", "Courthouse, State Street e Stearns Wharf", "Subir a torre do relógio do "
     "Courthouse (grátis, vista de 360 graus), descer a State Street a pé até o cais. Sem "
     "almoço aqui", "1h"),
    ("13:05", "Santa Barbara até Solvang", "US-101 pela orla até Gaviota, passando por El "
     "Capitán e Refugio; em Buellton, SR-246 até Solvang. Recusar a CA 154 que o GPS sugerir", "55 km, 45 min"),
    ("13:50", "Almoço em Solvang", "O vilarejo dinamarquês, na Copenhagen Drive. Terminar até "
     "16h50, uma hora antes da comunhão", "1h15"),
    ("15:05", "Solvang até Pismo Beach", "SR-246 de volta à 101 em Buellton, 101 norte", "75 km, 55 min"),
    ("16:00", "Píer de Pismo Beach e poente", "Pôr do sol às 16h49. Sem a parada das borboletas. "
     "Antes de ir para a igreja, encher o tanque em Pismo: depois da missa não se para", "1h15"),
    ("17:15", "Pismo até a St. Patrick", "Arroyo Grande, 5 min", "10 min"),
    ("17:30", "Missa na St. Patrick", "St. Patrick Catholic Church, 501 Fair Oaks Ave, Arroyo "
     "Grande. Horário de terça só em diretório: ligar antes, (805) 489-2680", "45 min"),
    ("18:10", "Arroyo Grande até Pacific Grove, sem paradas", "Sair logo depois da missa, "
     "com banheiro na igreja e tanque já cheio. US-101 por San Luis Obispo, Paso Robles e Salinas, "
     "no escuro, quatro pistas e reta. Check-in até 21h", "265 km, 2h40"),
    ("20:50", "Gosby House Inn", "643 Lighthouse Ave. Check-in presencial até as 21h. Se a "
     "estrada atrasar, ligar da 101: +1 (831) 375-1287", "15 min"),
    ("21:15", "Buscar o jantar", "Taco Bell, 1830 Fremont Blvd, Seaside, 10 min da pousada. Aberto até 2h "
     "(Google Maps, 22/12). O drive-thru costuma ter fila longa: pedir no app ou no balcão. Comer no quarto", "30 min"),
  ],
  "notas": [
    "Escolha do Rafael (22/12/2026): não sair de Los Angeles depois do meio-dia, sem almoço em "
    "Santa Barbara, sem El Matador (trocado por mais tempo em Santa Barbara), sem as borboletas de Pismo, missa às 17h30 e jantar para viagem no quarto.",
    "Se a St. Patrick não tiver missa, a mais próxima no caminho é a St. Rose of Lima, em Paso "
    "Robles, às 19h em espanhol (confirmada no site oficial), mas a chegada passaria das 21h.",
    "Big Sur não entra na ida. Fica para 23/12, de dia.",
  ]},

 {"dia": "2026-12-23", "regiao": "ca", "titulo": "Carmel, o pedaço de Big Sur e o Mission Ranch",
  "cabecalho": "cerca de 110 km no dia inteiro, poente às 16:58 em Carmel",
  "trechos": [
    ("08:40", "Monarch Grove Sanctuary", "Depois da missa das 7h30 em Monterey e do café na "
     "pousada. Borboletas-monarca no pico em dezembro, grátis, a 1,5 km. Passada rápida: de "
     "manhã cedo elas ficam agrupadas nos galhos", "15 min"),
    ("09:00", "17-Mile Drive", "Entrar pelo Pacific Grove Gate e sair pelo Carmel "
     "Gate, no sentido do relógio. USD 12,25 por veículo", "1h15"),
    ("10:15", "Carmel até Bixby Bridge", "SR-1 sul. Passa por Rocky Creek antes da ponte",
     "24 km, 35 min"),
    ("10:50", "Bixby Bridge", "O mirante do lado norte olha para a ponte e para o sul, "
     "com o sol da manhã iluminando o arco", "30 min"),
    ("11:20", "Bixby até Point Lobos", "SR-1 norte", "20 km, 30 min"),
    ("11:50", "Point Lobos", "USD 10 por veículo. Trilha curta da Cypress Grove", "40 min"),
    ("12:45", "Brunch no Stationæry", "San Carlos Square, Carmel. Estacionar uma vez e "
     "fazer o resto a pé. Brunch servido até 15h", "1h15"),
    ("14:00", "Ocean Avenue: doces e casinhas", "Cottage of Sweets, Carmel Bakery e Lula's "
     "Chocolates, mais as casinhas de conto de fadas (Hansel e Gretel, na Torres com a 6th)",
     "1h15"),
    ("15:20", "Mission Ranch", "5 min de carro, na Dolores St. Chegar antes de o bar abrir, "
     "às 16h, para pegar mesa no pátio: vinho e entrada olhando o pasto das ovelhas e o mar. "
     "Poente às 16:58", "2h15"),
    ("17:45", "Volta a Pacific Grove", "20 min. Descansar e trocar de roupa", "2h"),
    ("19:45", "Sair para o La Bicyclette", "Mesa às 20h15, em Carmel. Tolerância de 15 min",
     "20 min"),
  ],
  "notas": [
    "O dia foi refeito em 06/12/2026, a pedido de vocês, para caber o Stationæry, os doces "
    "de Carmel e o poente no Mission Ranch. Saíram Cannery Row, o Old Fisherman's Wharf e "
    "o almoço no Monterey's Fish House.",
    "Bixby Bridge passou do poente para a manhã, porque o pôr do sol agora é no Mission "
    "Ranch. Na ida, em 22/12, não cabe: a chegada é pela US 101, já no escuro.",
    "O Mission Ranch não aceita reserva, segundo as avaliações, e a fila do jantar começa às "
    "17h. O horário do bar (16h) vem de um jornal local, e o site oficial não abriu: ligar "
    "na véspera. Se o pátio estiver cheio, vinho e entrada no salão, como no vídeo.",
    "A Missão de Carmel fica a 5 min do Mission Ranch e abre das 10h às 16h (US$ 15). Só "
    "cabe trocando por parte do tempo na Ocean Avenue.",
    "Lovers Point, a sete minutos a pé da pousada, continua disponível nas duas noites.",
    "A McWay Falls, 60 km ao sul de Carmel, foi cogitada e ficou de fora em 07/12/2026: o "
    "parque avisou que o mirante, o estacionamento e a trilha fecham por obra a partir de "
    "14/12, sem data de reabertura.",
  ]},

 {"dia": "2026-12-24", "regiao": "ca", "titulo": "Volta: Pacific Grove ao LAX",
  "cabecalho": "Saída às 3h15, missa às 8h na Old Mission de Santa Barbara, carro devolvido antes das 13h e voo às 15h18",
  "trechos": [
    ("03:15", "Sair de Pacific Grove", "CA 68 até Salinas, no escuro: amanhece às 7h17. "
     "Farol baixo se houver neblina", "37 km, 30 min"),
    ("03:45", "Salinas Valley", "US-101 sul. É aqui que mora o único risco de neblina da viagem, "
     "e é neblina de vale, não de costa", "153 km, 1h25"),
    ("05:10", "Paso Robles, parada rápida", "Posto na saída da 101 para banheiro e café. "
     "Nada de comida depois das 7h30, por causa do jejum", "10 min"),
    ("05:20", "Paso Robles até Santa Barbara", "US-101 por San Luis Obispo, Santa Maria, Buellton "
     "e a orla de Gaviota. Em Santa Barbara, saída da Mission St e 1,5 km até a missão",
     "215 km, 2h15"),
    ("07:35", "Chegada à Old Mission Santa Barbara", "2201 Laguna St. Estacionamento da própria "
     "missão. Visita ao Santíssimo antes da missa", "25 min"),
    ("08:00", "Missa na Old Mission Santa Barbara", "Missa da manhã da véspera de Natal, na igreja "
     "da missão, sem inscrição", "45 min"),
    ("08:45", "Da missão ao Taco Bell da Milpas St", "821 N Milpas St, ao lado da 101", "10 min"),
    ("08:55", "Taco Bell, café da manhã e almoço para viagem", "Conferir o horário da loja na "
     "véspera. Se estiver fechada, parar no primeiro Taco Bell de Ventura, à beira da 101", "25 min"),
    ("09:20", "Santa Barbara até Ventura", "US-101 na praia", "44 km, 30 min"),
    ("09:50", "Ventura até Woodland Hills", "US-101 pelo San Fernando Valley, já com "
     "trânsito de véspera de Natal", "70 km, 50 min"),
    ("10:40", "Woodland Hills até o LAX", "I-405 sul pela Sepulveda Pass, o trecho que "
     "mais trava. Não passar pelo centro", "41 km, 45 min"),
    ("11:25", "Abastecer perto do aeroporto", "A Alamo cobra caro pelo tanque. Posto na "
     "Century Blvd ou na Sepulveda", "15 min"),
    ("11:40", "Devolver o carro", "Alamo, 5251 W 98th St. Devolução marcada para 13h, "
     "depois o ônibus da locadora até o terminal", "folga de 1h20"),
    ("15:18", "Voo AA 143 para Honolulu", "Chegada às 19h22, e cerca de 30 minutos de "
     "aplicativo até Waikiki", "—"),
  ],
  "notas": [
    "O voo mudou por falta de lugar no das 17h43 (Meu Agente, 30/11/2026): agora é às 15h18 "
    "e o carro volta até 13h. A missa das 8h30 em Paso Robles não cabe: com ela, a devolução "
    "cairia por volta de 14h15.",
    "A missa da manhã é a das 8h na Old Mission de Santa Barbara, publicada no calendário da "
    "paróquia para 24/12/2026. A San Roque avisou por e-mail que não tem missa de manhã nesse dia, "
    "e a Missão Santa Inés, em Solvang, não respondeu. É missa do Advento; a de Natal é a Missa "
    "do Galo em Honolulu (aba Oʻahu).",
    "Se a Santa Inés confirmar a missa das 8h, ela vira alternativa: saída às 4h e meia hora a "
    "mais de sono, com chegada ao LAX uns 30 minutos depois.",
    "Não existe trecho cênico possível na volta. Voltar pela SR-1 por Malibu dá "
    "quase a mesma distância, mas é mais lento e joga vocês no trânsito de véspera "
    "de Natal em Santa Monica com hora marcada para devolver o carro.",
    "A neblina do Salinas Valley é radiativa, de madrugada, e some por volta das 10h. "
    "Saindo às 3h15, vocês atravessam o vale no pior horário dela. Se o painel mostrar "
    "visibilidade abaixo de 1,5 km, ir devagar: há 25 minutos de folga antes da missa.",
    "Tempos de estrada conferidos no Google Maps em 17/12/2026: 241 milhas (388 km) de Pacific "
    "Grove à Old Mission, cerca de 4h10 de volante de madrugada, mais 10 minutos de parada.",
  ]},

 {"dia": "2026-12-25", "regiao": "oahu", "titulo": "Natal em Waikiki",
  "cabecalho": "Dia tranquilo perto do hotel, com a Ana Cecília poupando a garganta: missa de Natal às 10h em St. Augustine, descanso e jantar no Duke's",
  "trechos": [
    ("07:45", "Café no Eggs 'n Things", "Saratoga Rd, 8 min a pé. Chegar antes das 8h por causa da fila "
     "e terminar até 9h30 (jejum)", "1h30"),
    ("09:20", "Aplicativo até St. Augustine", "2 km pela Kalākaua; poupar a Ana Cecília da caminhada",
     "10 min"),
    ("09:40", "Visita ao Santíssimo", "", "20 min"),
    ("10:00", "Missa de Natal em St. Augustine by-the-Sea", "", "1h10"),
    ("11:15", "Almoço para levar no Poké Bar Waikiki", "2526 Kalākaua Ave, em frente à igreja. "
     "Abre às 10h no Natal", "15 min"),
    ("11:30", "Aplicativo de volta ao hotel", "Sem praia nem snorkel hoje, por causa da garganta",
     "10 min"),
    ("11:45", "Almoço no quarto", "O poke da saída da missa", "45 min"),
    ("12:30", "Farmácia na Kalākaua", "CVS/Longs Drugs de Waikiki, a poucos minutos a pé (só o "
     "Rafael, ela fica descansando): pastilhas para a garganta, analgésico e água. Conferir o "
     "horário de Natal", "30 min"),
    ("13:00", "Hotel: descanso", "Chá quente e muita água", "4h15"),
    ("17:15", "A pé até o Duke's", "12 min. Levar um casaco leve: venta na beira da praia", "15 min"),
    ("17:30", "Poente no Barefoot Bar do Duke's", "Sem reserva. Sol se põe por volta das 18h", "1h"),
    ("18:30", "Hotel: descanso", "Sem o passeio pela orla, para ela se poupar", "2h30"),
    ("20:55", "A pé até o Duke's", "", "15 min"),
    ("21:15", "Jantar de Natal no Duke's", "Reservado pela agência", "1h45"),
  ],
  "notas": ["Dia leve porque a Ana Cecília está com dor de garganta (o Oura prevê que ela vai "
            "ficar doente). Se piorar, trocar o jantar do Duke's por comida no quarto e avisar a "
            "agência da reserva.",
            "Quase tudo fecha no Natal: conferir o horário da farmácia.",
            "Se a Missa do Galo for de madrugada, vale dormir mais e ir à missa das 10h sem pressa."]},

 {"dia": "2026-12-26", "regiao": "oahu", "titulo": "Diamond Head e Pearl Harbor",
  "cabecalho": "Missa às 7h, trilha com entrada das 8h às 9h, almoço em Kalihi e USS Arizona às 15h15. Sem carro",
  "trechos": [
    ("06:30", "A pé até St. Augustine", "2 km pela orla", "25 min"),
    ("07:00", "Missa em St. Augustine by-the-Sea", "", "40 min"),
    ("07:40", "Café da manhã no The Sunrise Shack", "2570 Kalākaua Ave (Twin Fin), a 2 min a pé "
     "da igreja. Açaí e bowls de frutas, no balcão; abre às 6h", "25 min"),
    ("08:05", "Aplicativo até o Diamond Head", "Entrada das 8h às 9h, ingresso no Meu Agente. "
     "10 a 15 min de carro", "15 min"),
    ("08:20", "Trilha do Diamond Head", "1,3 km de subida até o mirante. Levar água, boné e protetor", "1h30"),
    ("09:50", "Aplicativo até o hotel", "", "15 min"),
    ("10:05", "Hotel: banho e descanso", "", "1h40"),
    ("11:45", "Aplicativo até o Alicia's Market", "Kalihi", "25 min"),
    ("12:15", "Almoço no Alicia's Market", "Poke e assados. Aberto só até 14h", "1h"),
    ("13:45", "Aplicativo até Pearl Harbor", "15 min. Bolsas não entram: levar só o essencial", "30 min"),
    ("14:15", "Chegada ao Pearl Harbor Visitor Center", "Uma hora antes do horário do ingresso", "1h"),
    ("15:15", "USS Arizona Memorial", "Filme e barco até o memorial, ingresso no Meu Agente", "1h15"),
    ("16:30", "Aplicativo de volta a Waikiki", "Direto de Pearl Harbor para o hotel", "30 min"),
    ("17:00", "Hotel: descanso", "O iPhone fica para amanhã, com o carro", "45 min"),
    ("17:45", "A pé até a Sephora de Waikiki", "Waikiki Shopping Plaza, 2250 Kalākaua Ave, 8 min", "10 min"),
    ("17:55", "Sephora", "Fecha às 21h ou 22h, conforme a fonte", "1h20"),
    ("19:15", "A pé até o Side Street Inn", "Beach Walk, cerca de 10 min da Sephora", "15 min"),
    ("19:30", "Jantar no Side Street Inn", "Reservado pela agência, limite de 2 horas", "1h45"),
  ],
  "notas": ["Alicia's Market: confirmar o horário na véspera pelo (808) 841-1921.",
            "Sephora de Waikiki: conferir o horário de fim de ano no site da loja."]},

 {"dia": "2026-12-27", "regiao": "oahu", "titulo": "A volta de Oʻahu",
  "cabecalho": "cerca de 180 km, o único dia com carro na ilha: mirantes do leste, Lanikai, Turtle Bay pela areia, poente às 17:58 e o iPhone na volta",
  "trechos": [
    ("10:00", "Retirar o carro", "1778 Ala Moana Blvd, a poucos minutos do hotel a "
     "pé. Loja abre só das 8h às 12h no domingo. Pedir sedã: \"a sedan, Versa or Corolla if "
     "available, not a Mirage\" (ver a escolha do carro nas observações)", "20 min"),
    ("10:45", "Lānaʻi Lookout", "SR-72, 25 min da Alamo, passando a Hanauma Bay (esgotada). "
     "Mirante sobre o mar de lava, com Molokaʻi ao fundo", "15 min"),
    ("11:05", "Hālona Blowhole", "1 km adiante. O jato de água entre as pedras e a enseada "
     "logo abaixo. Só olhar: não descer à água", "15 min"),
    ("11:30", "Makapuʻu Point Lookout", "SR-72 contornando o extremo leste. O farol e "
     "a vista das ilhas Mānana", "30 min"),
    ("12:10", "Lanikai e Kailua", "SR-72 e depois SR-61. Praia de areia branca e água rasa, "
     "boa para nadar. Snorkel fraco aqui, e o de Kuilima caiu por causa do mar alto no norte", "1h"),
    ("13:10", "Almoço em Kailua", "Kalapawai Market, ao lado da praia", "45 min"),
    ("13:55", "Kailua até Kualoa", "Kamehameha Hwy (SR-83), a estrada da Windward Coast",
     "35 min"),
    ("14:30", "Kualoa", "Mokoliʻi (Chinaman's Hat) e os vales do Kualoa Ranch, do parque "
     "da praia", "20 min"),
    ("14:50", "Kualoa até Kahuku", "SR-83 para o norte. Parada curta no Giovanni's Shrimp Truck",
     "30 min de estrada e 20 de parada"),
    ("15:40", "Turtle Bay e Kuilima Cove, só pela areia", "Turtle Bay Resort, 5 min depois do "
     "Giovanni's. Sem snorkel hoje: alerta de mar alto na costa norte. Caminhar pela parte alta "
     "da areia e pelos jardins do resort, vendo as ondas de longe, sem entrar na água nem subir "
     "nas pedras. Estacionamento público de acesso à praia no resort, poucas vagas", "45 min"),
    ("16:30", "Sunset Beach e Waimea Bay", "SR-83 pelo North Shore. Ondas gigantes "
     "de inverno. Ver de cima, não entrar", "45 min"),
    ("17:20", "Poente e jantar leve em Haleʻiwa", "Food trucks. Poente às 17:58. Sair às 18h30 "
     "em ponto", "1h10"),
    ("18:30", "Haleʻiwa até a Best Buy de Iwilei", "H-2 sul e H-1 leste, pelo centro da ilha; "
     "saída para Iwilei antes do centro", "50 km, 50 min"),
    ("19:20", "Best Buy: comprar o iPhone Air", "478 Alakawa St. Domingo fecha às 20h. 256 GB "
     "branco (Cloud White), desbloqueado (unlocked), US$ 999,99. Levar o passaporte; pagar por "
     "aproximação com o cartão virtual da Wise (se não passar, no C6 Black). Conferir na caixa "
     "que é o modelo desbloqueado", "30 min"),
    ("19:50", "Best Buy até o hotel", "Nimitz Hwy e Ala Moana Blvd", "8 km, 15 min"),
  ],
  "notas": [
    "Escolha do carro (categoria compacta, \"Nissan Versa ou similar\"): Nissan Versa, porta-malas "
    "de 14,7 pés³ (cerca de 415 L), o maior dos compactos, 122 cv: bom. Kia Rio sedã, 13,7 pés³, "
    "120 cv: bom, um pouco menor. Hyundai Accent, 13,7 pés³, 120 cv: bom, mas saiu de linha e é "
    "raro. Mitsubishi Mirage G4, 12,3 pés³, 78 cv: evitar, fraco nas subidas da H-3 e dos mirantes. "
    "Toyota Corolla, Hyundai Elantra ou Kia Forte, cerca de 14 pés³, 140 a 147 cv: às vezes aparecem "
    "na fila do compacto sem custo a mais; se aparecer, é o melhor. Preferir sedã a hatch: malas e "
    "snorkel ficam fora de vista no porta-malas.",
    "Best Buy de Iwilei: domingo 9h às 20h (Google Maps, 25/12). Na véspera, conferir o estoque do "
    "iPhone Air branco e de preferência reservar pelo site para retirada na loja: com a reserva, "
    "a compra leva poucos minutos. Se a volta atrasar, ligar (808) 525-7182.",
    "Se a Windward Coast estiver com chuva de manhã, inverter o laço: subir pelo centro "
    "até o North Shore primeiro e voltar por Kailua à tarde. O painel compara a "
    "chuva dos dois lados entre 8h e 13h e diz qual sentido pegar.",
    "Hanauma Bay esgotou para 27/12 (25/12, 7h28) e fecha segundas e terças. Se aparecer "
    "desistência no site de reservas, ela entra no lugar do Lānaʻi Lookout e do Hālona.",
    "O hotel cobra USD 51 de valet por noite, e vocês ficam com o carro uma noite "
    "só. Vale contar esse valor na conta do dia, porque estacionar em Waikiki na "
    "rua durante a noite não é opção.",
    "Devolução às 10h do dia 28 no aeroporto, não no centro. São endereços "
    "diferentes na reserva: retirada em Ala Moana, devolução no HNL.",
  ]},

 {"dia": "2026-12-28", "regiao": "bi", "titulo": "De Waikiki a Hilo",
  "cabecalho": "Missa às 7h perto do hotel, café no Eggs 'n Things, carro devolvido antes das 10h, voo às 14h25 e fim de tarde na baía de Hilo",
  "trechos": [
    ("06:40", "Carro do valet até Sts. Peter & Paul", "800 Kaheka St, 1,9 km do hotel, 7 min. "
     "Pedir o carro ao valet às 6h30. Malas ficam no quarto. A igreja tem garagem própria, com "
     "entrada pelo prédio; não confirmei se abre para a missa das 7h. Reserva: vaga na rua, na "
     "Kaheka St ou na Amana St", "20 min"),
    ("07:00", "Missa em Sts. Peter & Paul", "Santos Inocentes. Termina por volta de 7h35", "35 min"),
    ("07:35", "Volta ao hotel", "Deixar o carro no valet e ir a pé ao café", "15 min"),
    ("07:50", "Café da manhã no Eggs 'n Things", "343 Saratoga Rd, 7 min a pé do hotel: não precisa de vaga. "
     "Se forem de carro, há estacionamento pago no terreno do correio de Waikiki, em frente. Costuma "
     "ter fila: se passar de 20 min, pedir para levar no balcão. Sair até 8h50", "1h"),
    ("08:55", "Check-out do Ambassador, malas no carro", "A pé de volta; sair com tudo", "15 min"),
    ("09:10", "Hotel até o aeroporto, com abastecimento", "25 min pela Nimitz Hwy. Encher o tanque "
     "num posto da Nimitz antes da devolução", "35 min"),
    ("09:45", "Devolver o carro no HNL", "Alamo, 300 Rodgers Blvd. Devolução marcada para as 10h: "
     "entregar antes. É no aeroporto, não na Ala Moana, onde o carro foi retirado", "30 min"),
    ("10:00", "Pedir o poke do Alicia's pelo DoorDash", "O Alicia's abre os pedidos às 10h. "
     "Entrega no Terminal 1 do HNL, calçada de embarque (Departures), porta da Alaska. Dá para "
     "deixar o pedido agendado antes, com \"order for later\"", "15 min"),
    ("10:15", "Despachar as malas e esperar a entrega", "Duas malas despachadas no balcão da "
     "Alaska. Não passar pela segurança ainda: o entregador só chega até a calçada", "45 min"),
    ("11:00", "Receber o poke e passar pela segurança", "Poke passa no raio X como comida sólida; "
     "molho e gelo derretido, não. Se a entrega atrasar além de 11h45, cancelar e almoçar no terminal", "40 min"),
    ("11:40", "Almoço no portão: o poke do Alicia's", "Comer logo: peixe cru não deve passar de "
     "2h fora da geladeira", "1h"),
    ("12:40", "Tempo livre no portão", "Leitura e descanso", "1h05"),
    ("13:45", "Embarque do AS 1072", "Decola às 14h25 e pousa em Hilo às 15h21", "56 min de voo"),
    ("15:21", "Pouso em Hilo e malas", "Aeroporto pequeno, tudo a poucos passos", "35 min"),
    ("16:00", "Retirar o Jeep Wrangler 4x4", "Confirmar no balcão que o carro entregue tem "
     "tração 4x4 (4WD): sem ela não se sobe ao Mauna Kea", "20 min"),
    ("16:30", "Check-in no Hilo Hawaiian Hotel", "71 Banyan Dr, 5 min do aeroporto", "45 min"),
    ("17:15", "Poente nos Liliʻuokalani Gardens", "A pé do hotel, de frente para a baía. Poente "
     "por volta de 17h50", "45 min"),
    ("18:05", "Estátua de Kamehameha no Wailoa River State Park", "5 min de carro, no caminho do "
     "jantar. Parada curta ao entardecer: a estátua do rei fica de frente para a baía, ao lado das "
     "pontes da lagoa", "15 min"),
    ("18:30", "Jantar no Kuhio Grille", "80 Pauahi St, ao lado do parque. Fecha às 19h30: "
     "não atrasar", "1h"),
    ("19:35", "Passeio pelo centro histórico de Hilo", "5 min de carro até a Kamehameha Ave, "
     "com vaga na rua. Caminhar pelas fachadas antigas de frente para a baía, entre a Mamo St e o "
     "Palace Theater (38 Haili St). A maioria das lojas já fechou: é passeio de vitrine. Para "
     "sobremesa ou música ao vivo, o Pineapples (332 Keawe St), se estiver aberto", "45 min"),
    ("20:25", "Volta ao hotel", "5 min de carro. Amanhã a missa é às 12h15: dá para dormir até mais tarde", "5 min"),
  ],
  "notas": [
    "Kīlauea: a fonte de lava do episódio 59 começou e parou hoje de manhã, antes do voo. Por isso "
    "o parque saiu do dia. Os episódios costumam vir com duas semanas ou mais de pausa.",
    "O Mauna Kea Summit não cabe hoje: o Jeep sai às 16h, o poente é às 17h53 e a subida pede "
    "1h15 de estrada até a VIS, meia hora de aclimatação e mais meia hora até o cume. As noites "
    "possíveis são 29/12 e 30/12, de Hilo, e 01/01, de Kona.",
    "Em Hilo não há missa à tarde: por isso a de hoje é em Honolulu, às 7h.",
  ]},

 {"dia": "2026-12-29", "regiao": "bi", "titulo": "Snorkel em Hilo: Carlsmith",
  "cabecalho": "Snorkel na lagoa de Carlsmith, a 10 minutos do hotel, com a cachoeira de manhã e o poke no almoço",
  "trechos": [
    ("10:25", "Café da manhã no Café 100", "969 Kilauea Ave. Pedido no guichê e mesas na área "
     "coberta. O Ken's estava lotado. Terminar até 11h10, por causa do jejum eucarístico", "45 min"),
    ("11:15", "Centro de Hilo e Hilo Farmers Market", "Mamo St com Kamehameha Ave, 5 min de "
     "carro. Terça é dia de feira pequena. Rainbow Falls passou para amanhã cedo, por causa do "
     "céu fechado", "1h"),
    ("12:25", "Descanso no hotel", "10 min de carro. Pausa para a Ana Cecília, antes do almoço", "1h20"),
    ("13:55", "Almoço no Ken's House of Pancakes", "1730 Kamehameha Ave, 5 min de carro. No "
     "almoço de dia de semana a fila é menor. O poke do Suisan passou para 31/12, na saída para "
     "Kona", "50 min"),
    ("14:45", "Snorkel 1: Carlsmith Beach Park (Four Mile)", "10 min de carro. Lagoa protegida pelo "
     "recife, com tartarugas; salva-vidas até 16h45, banheiro e chuveiro; estacionar no James "
     "Kealoha. Só entrar se o salva-vidas liberar. Com chuva, trocar pelo ʻImiloa Astronomy Center "
     "(600 ʻImiloa Pl, aberto até 16h30, planetário incluído)", "1h30"),
    ("16:15", "Volta ao hotel", "10 min de carro. Banho e troca de roupa", "35 min"),
    ("16:55", "Hotel até a Malia Puka o Kalani", "326 Desha Ave, em Keaukaha, 10 min de carro", "10 min"),
    ("17:15", "Missa na Malia Puka o Kalani", "Horário do app de missas; a página da diocese só "
     "lista sábado e domingo. Vale ligar antes: (808) 935-9338", "40 min"),
    ("18:05", "Jantar no Hilo Bay Cafe", "123 Lihiwai St, 10 min de carro da igreja. Terça, jantar "
     "das 17h às 20h30", "1h15"),
    ("19:25", "Compras na Target de Hilo", "391 E Makaala St, 10 min de carro, ao lado do "
     "Prince Kuhio Plaza. Fecha por volta das 22h ou 23h (conferir no app). Estacionamento grátis. Comprar uma bolsa "
     "térmica e gelo para o poke do Suisan de 31/12", "1h"),
    ("20:30", "Volta ao hotel", "10 min de carro. Amanhã a missa é às 6h", "10 min"),
  ],
  "notas": [
    "Regra para toda a Big Island: se houver erupção em qualquer dia, aquele dia vira o dia "
    "do parque, e o programa dele passa para 31/12, o dia reservado ao parque (nos dias de "
    "Kona, para 01/01, o dia livre). O painel mostra a troca do dia e avisa no Telegram.",
    "Hoje, com erupção, o parque vem antes. Se o Kīlauea estiver em fonte de lava, ou com erupção "
    "prevista para estes dias, trocar: parque hoje (Crater Rim, Nāhuku, Chain of Craters e "
    "o mirante até o escuro, jantar no The Rim) e snorkel na manhã de 31/12, antes de seguir "
    "para Kona. Com a fonte acontecendo, ir na hora, de qualquer dia de Hilo: são 45 minutos. "
    "O painel avisa no Telegram.",
    "Sem erupção, o parque fica para 31/12, no caminho de Hilo a Kona.",
    "Máscaras: as trazidas do Brasil, na mala.",
    "O snorkel depende do mar. Hoje a ondulação de norte está alta, e por isso Richardson, "
    "mais aberta, saiu do roteiro; fica só Carlsmith, que é protegida. Chuva forte turva a "
    "água. Se o salva-vidas não liberar, trocar por passeio no Liliʻuokalani Gardens. Coconut Island está fechada desde nov/2025 (ponte).",
    "Hilo chove em 72% dos dias desta janela. Chuva fraca não atrapalha o snorkel.",
  ]},

 {"dia": "2026-12-30", "regiao": "bi", "titulo": "Hamakua Coast de dia, Mauna Kea de noite",
  "cabecalho": "o cume a 4.207 m, poente às 17:53, e 4x4 obrigatório acima da VIS",
  "trechos": [
    ("06:30", "Oferecimento de obras e oração da manhã", "No quarto, meia hora de oração mental. "
     "Antes de sair, pôr no carro os casacos, as calças compridas e a lanterna do Mauna Kea: "
     "o dia não volta ao hotel antes da noite", "35 min"),
    ("07:05", "Rainbow Falls", "10 min de carro do hotel, pela Waianuenue Ave. Mirante ao lado do "
     "estacionamento, grátis. Nada a comprar", "15 min"),
    ("07:35", "Café da manhã no Ken's House of Pancakes", "10 min de Rainbow Falls. Comer bem: "
     "é a última refeição antes da missa. Comprar: só o café (cerca de US$ 35)", "40 min"),
    ("08:15", "Hilo até Akaka Falls", "SR-19 norte até Honomū e subir. No carro, quem não "
     "dirige lê o Evangelho do dia em voz alta", "25 min"),
    ("08:40", "Akaka Falls", "Aberto desde 8h30. Trilha de 600 m em laço. Comprar: entrada de "
     "US$ 5 por pessoa mais US$ 10 de estacionamento, só no cartão", "40 min"),
    ("09:20", "Akaka Falls até o jardim", "Descer a Honomū e pegar a Scenic Route de "
     "Onomea. Chegando antes das 10h, esperar no mirante de Onomea Bay", "25 min, com folga"),
    ("10:00", "Hawaii Tropical Bioreserve Garden", "Abre às 10h. Ingressos já comprados "
     "(entrada geral, sem hora marcada), no Meu Agente: nada a comprar. Sair às 11h10 em ponto, "
     "que a missa não espera", "1h10"),
    ("11:10", "Jardim até Hilo", "SR-19 sul. Jejum eucarístico: nada de comer depois de 11h40", "20 min"),
    ("11:30", "Compras do dia em Hilo: posto, KTA e Taco Bell", "Tudo na região da Puainako St. "
     "Comprar: (1) gasolina, tanque cheio, porque não haverá posto em Waimea; (2) no KTA Super "
     "Stores, o almoço (dois poke bowls), o jantar para comer na VIS (bentô, musubi ou "
     "sanduíche), 3 litros de água e um doce; (3) no Taco Bell, o lanche da estrada "
     "(burritos, que viajam melhor que tacos). Endereços e horários não conferidos", "30 min"),
    ("12:00", "Ângelus e ida à St. Joseph", "Rezar o Ângelus no carro. 43 Kapiolani St, "
     "estacionamento da igreja", "10 min"),
    ("12:15", "Missa na St. Joseph", "Missa, comunhão, ação de graças de 10 minutos e visita "
     "ao Santíssimo antes de sair", "45 min"),
    ("13:00", "Almoço no carro", "Os poke bowls do KTA, com o carro parado no estacionamento, "
     "antes de pegar a estrada", "15 min"),
    ("13:15", "Hilo até Waipiʻo Valley Lookout", "SR-19 norte até Honokaʻa e SR-240. Rezar o "
     "terço no caminho. Se a Ana Cecília não estiver bem, pular este trecho: subir direto pela "
     "Saddle Road dá 1h30 de descanso no hotel", "80 km, 1h15"),
    ("14:30", "Waipiʻo Valley Lookout", "Mirante sobre o vale e o mar. A descida do vale está "
     "fechada a quem não mora lá desde 2022. Grátis, nada a comprar", "20 min"),
    ("14:50", "Waipiʻo até a Mauna Kea VIS, por Waimea", "SR-240, SR-19 até Waimea, HI 190 e "
     "HI 200 (Saddle Road), sem parar. Leitura espiritual em voz alta e o lanche do Taco Bell "
     "no caminho. Beber água: subir desidratado é como a altitude derruba as pessoas. "
     "Só parar em Waimea se faltar algo (Foodland)", "105 km, 1h40"),
    ("16:30", "Aclimatação na VIS, a 2.804 m, e oração da tarde", "Meia hora parado é o "
     "mínimo e é regra. Fazer aqui a meia hora de oração mental da tarde. Vestir os casacos. "
     "Nada a comprar", "40 min"),
    ("17:10", "Mauna Kea VIS até o Mauna Kea Summit", "13 km, os primeiros 7 sem asfalto "
     "e em rampa de 15%. Tração nas quatro rodas exigida, e o Wrangler da reserva "
     "atende", "30 min"),
    ("17:53", "Poente no cume", "Acima das nuvens, com a sombra da montanha se "
     "projetando no mar de nuvens a leste", "30 min"),
    ("18:20", "Descer para a VIS, jantar e olhar estrelas", "O cume tem de ser desocupado "
     "até meia hora depois do poente, ou seja, 18h23. A observação de estrelas é na VIS "
     "(aberta até 21h), não lá em cima; o jantar é o que veio do KTA", "1h10"),
    ("19:30", "Volta a Hilo", "HI 200 (Saddle Road) leste, no escuro e sem iluminação",
     "73 km, 1h30"),
    ("21:00", "Hotel: exame de consciência e três Ave-Marias", "Fechar o dia e dormir: "
     "amanhã tem check-out e estrada para Kona", "15 min"),
  ],
  "notas": [
    "O que fecha a estrada do cume é gelo, e gelo se antecipa: o painel vigia o "
    "nível de congelamento contra os 4.207 m do cume. Quando ele cai abaixo disso "
    "com chuva prevista, a estrada fecha e 4x4 não resolve. A média histórica do "
    "cume nesta janela é 5°C de máxima e 3,8°C abaixo de zero de mínima.",
    "Esta é a decisão flexível do roteiro, e por isso ela é que deve ceder. O cume "
    "alcança de Hilo em 1h30 e de Kona em cerca de 1h45, mas só três noites cabem "
    "de verdade: 29/12 e 30/12, de Hilo, e 01/01, de Kona. O painel escolhe a melhor e, se "
    "não for 30/12, reescreve a linha do tempo dos dias trocados.",
    "Por Waimea em vez de voltar a Hilo depois do Waipiʻo: medido no roteador, 285 km "
    "contra 321 km no dia e 40 minutos a menos ao volante. E Waimea tem onde almoçar "
    "e o último posto antes da Saddle Road, o que resolve as duas coisas que a volta "
    "a Hilo resolvia.",
    "Não há posto de gasolina na Saddle Road nem sinal de celular acima da VIS. "
    "Tanque cheio em Waimea, agasalho de verdade e água.",
    "Descer é o perigo real, não subir: freio de motor em marcha baixa, porque "
    "freio a disco superaquece e falha nos 15% de rampa. A locadora avisa, e a "
    "razão é essa.",
  ]},

 {"dia": "2026-12-31", "regiao": "bi", "titulo": "Hilo a Kona pelo parque dos vulcões",
  "cabecalho": "260 km com o Hawaii Volcanoes National Park no caminho, com o poke do Suisan para o almoço",
  "trechos": [
    ("06:45", "Café da manhã sem pressa e check-out", "Depois da missa das 6h. Fechar as malas e "
     "sair do hotel até 8h40", "1h55"),
    ("08:40", "Liliʻuokalani Gardens", "Em frente ao Suisan, 2 min do hotel. Volta curta pelo "
     "jardim enquanto o mercado não abre", "20 min"),
    ("09:00", "Poke do Suisan Fish Market, para viagem", "93 Lihiwai St. Abre às 9h (horário "
     "normal de quinta, no site oficial; sem aviso de fim de ano). Véspera de Ano-Novo costuma "
     "ter fila para sashimi: chegar na abertura. Guardar na bolsa térmica com gelo. Se estiver "
     "fechado, o almoço volta a ser da Kilauea General Store, em Volcano. Tel. (808) 935-9349", "15 min"),
    ("09:15", "Sair de Hilo", "SR-11 sudoeste até o parque", "47 km, 45 min"),
    ("10:00", "Crater Rim Drive e os mirantes", "Uēkahuna, Kīlauea Overlook e Steam Vents, de "
     "frente para Halemaʻumaʻu, o palco dos episódios. O lado de Keanakākoʻi está fechado "
     "desde out/2026", "1h30"),
    ("11:30", "Nāhuku (Thurston Lava Tube)", "O estacionamento lota no fim da manhã", "45 min"),
    ("12:15", "Almoço: o poke do Suisan", "No carro ou numa mesa de piquenique do parque, antes "
     "de descer a Chain of Craters", "30 min"),
    ("12:45", "Chain of Craters Road até o mar", "60 km ida e volta, descendo 1.100 m até o "
     "Hōlei Sea Arch. Sem posto, sem água, sem sinal. Se o dia apertar, é o trecho que sai",
     "2h15"),
    ("15:00", "Parque até Punaluʻu", "SR-11 sul por Pāhala", "50 km, 50 min"),
    ("15:50", "Punaluʻu Black Sand Beach", "Areia vulcânica preta. Tartarugas verdes "
     "descansando ao sol são comuns, e é proibido tocar ou chegar perto. O parque do condado "
     "está fechado desde 29/08/2026: a areia segue acessível, mas pode não haver "
     "estacionamento oficial nem banheiro", "30 min"),
    ("16:20", "Punaluʻu até Keauhou", "SR-11 por Nāʻālehu, Ocean View e os cafezais de "
     "Captain Cook e Kealakekua. O poente é às 17h55: os últimos 40 min são no escuro", "150 km, 2h15"),
    ("18:35", "Check-in no Outrigger Kona, em Keauhou", "Jantar de réveillon no PIKO às "
     "20h30, confirmação OpenTable 214390", "chegada"),
  ],
  "notas": [
    "Sem erupção, o parque é hoje, na passagem. O passe (titular Ana Cecília) vale de 28/12 "
    "a 03/01.",
    "Se a erupção levou vocês ao parque em 29/12, hoje é o dia do snorkel: Carlsmith e "
    "Richardson das 8h às 10h30, e depois direto a Kona por Punaluʻu, com só uma parada no "
    "Kīlauea Overlook.",
    "Depois de Kona, a ida noturna à cratera passa a custar 2h15 por trecho.",
    "O South Point (Ka Lae) e o centro de Kailua-Kona não cabem mais neste dia.",
  ]},

 {"dia": "2027-01-01", "regiao": "bi", "titulo": "Makalawena, a praia do dia livre",
  "cabecalho": "Areia branca e quase ninguém, a 45 minutos de carro e 25 de trilha",
  "trechos": [
    ("07:30", "Café da manhã no Outrigger", "Montar a mochila: 3 litros de água, lanche, "
     "protetor, chapéu e calçado fechado", "45 min"),
    ("08:20", "Snorkel em Kahaluʻu Bay", "Um dos dois melhores snorkels da viagem, com o Two "
     "Step. 2 km do hotel. Entrada pela areia, água rasa, "
     "tartarugas e muito peixe; fundo de pedra, usar sapatilha. De manhã cedo o mar é mais "
     "calmo e a baía está vazia", "1h10"),
    ("09:35", "Kahaluʻu até Kekaha Kai State Park", "Hwy 11 e Hwy 19 norte; entrada de Mahaiʻula "
     "entre as milhas 90 e 91, 4 km depois do aeroporto. Os últimos 2,4 km são de lava "
     "irregular: devagar, o Jeep passa", "50 min"),
    ("10:25", "Trilha de Mahaiʻula a Makalawena", "Do estacionamento, pela areia de Mahaiʻula e "
     "pela trilha sobre a lava, para o norte. Sem sombra", "25 min"),
    ("10:50", "Makalawena", "Três enseadas de areia branca com dunas. A do meio é a mais "
     "protegida para entrar na água. Sem salva-vidas, sem água e sem banheiro. Almoço de "
     "piquenique", "2h15"),
    ("13:05", "Trilha de volta até Mahaiʻula", "Pela mesma trilha sobre a lava", "20 min"),
    ("13:25", "Snorkel em Mahaiʻula", "Baía de areia ao lado do estacionamento, mais abrigada "
     "que Makalawena. Snorkel junto às pedras, só com mar calmo. Sem salva-vidas", "40 min"),
    ("14:05", "Estrada de volta", "2,4 km de lava e Hwy 19 sul. O portão do parque fecha no fim "
     "da tarde", "50 min"),
    ("15:00", "Hotel: banho e descanso", "Roupa de missa. Nada de comer depois das 16h30", "1h15"),
    ("16:15", "Hotel até Holualoa", "Immaculate Conception, 76-5960 Mamalahoa Hwy, na encosta "
     "acima de Kailua-Kona", "20 min"),
    ("16:40", "Missa das 17h em Immaculate Conception", "Santa Maria, Mãe de Deus. Visita ao "
     "Santíssimo antes", "1h30"),
    ("18:30", "Jantar no Umekes", "Kailua-Kona, 15 min de Holualoa", "1h30"),
  ],
  "notas": [
    "Se o painel indicar sol e mar calmo, é o dia. Com onda acima de 2 m, Makalawena e Kua Bay "
    "ficam ruins juntas, porque são a mesma costa: trocar com 03/01 (Kaunaʻoa e Waialea hoje) "
    "ou ficar no resort.",
    "Sem vontade de trilha: Kua Bay (Maniniʻōwali), 5 km adiante na mesma estrada, com asfalto "
    "até a areia e chuveiro. Mesma hora de saída.",
    "Conferir no contrato do Jeep se estrada sem asfalto é permitida. Se não for, deixar o "
    "carro em Kua Bay e ir a Makalawena a pé pela costa, 30 minutos para o sul.",
    "Levar máscara e snorkel: em Mahaiʻula não há aluguel.",
    "A missa das 17h em Holualoa é o horário regular de sexta e não foi confirmada para o "
    "feriado: ligar para a paróquia na véspera, (808) 326-7771. Se não houver, a alternativa "
    "é a das 7h em St. Michael, empurrando o resto do dia em 1 hora.",
    "Feriado: comprar o piquenique na véspera, na chegada a Kona, ou conferir de manhã se o "
    "KTA do Keauhou Shopping Center, ao lado do hotel, está aberto.",
  ]},

 {"dia": "2027-01-02", "regiao": "bi", "titulo": "Two Step e o café de Kona",
  "cabecalho": "O melhor snorkel da viagem, no Two Step em Hōnaunau, cedo; fazenda de café, missa às 16h e noite livre no resort",
  "trechos": [
    ("08:00", "Café da manhã no Outrigger", "Sem demorar", "40 min"),
    ("08:40", "Estrada até o Two Step", "Hōnaunau Bay, cerca de 40 min ao sul pela Hwy 11. Levar "
     "roupa seca e sapato fechado para a fazenda", "40 min"),
    ("09:20", "Snorkel no Two Step", "O melhor snorkel da viagem. Entrada pelos dois degraus de lava, água cristalina e "
     "coral logo na saída. Não há areia e a água já começa funda: entrar com calma e ficar "
     "perto da borda", "1h30"),
    ("10:50", "Trocar de roupa e estrada até a Greenwell Farms", "Cerca de 20 min ao norte, em "
     "Kealakekua, na Mamalahoa Highway", "30 min"),
    ("11:30", "Tour na fazenda de café Greenwell", "Gratuito, guiado e sem reserva: cafezal e "
     "beneficiamento. Sai um a cada 30 min, das 8h30 às 14h", "1h"),
    ("12:30", "Degustação e loja da fazenda", "Provar os cafés e comprar para levar", "20 min"),
    ("12:50", "Estrada até o hotel", "Cerca de 25 min", "25 min"),
    ("13:15", "Hotel: banho", "Roupa de missa", "35 min"),
    ("14:05", "Almoço no Umekes", "Kailua-Kona, 15 min do hotel e 5 min de St. Michael", "1h10"),
    ("15:20", "Carro até St. Michael", "5 min; estacionar na igreja", "20 min"),
    ("15:40", "Missa das 16h em St. Michael", "Visita ao Santíssimo antes", "1h20"),
    ("17:30", "Jantar no Broke Da Mouth Grindz", "74-5565 Luhia St, 10 min de St. Michael. Fecha às 19h30", "1h"),
    ("19:00", "Volta ao Outrigger", "15 min. Noite livre: do deck do resort dá para ver as "
     "arraias-manta na água iluminada, sem entrar no mar", "livre"),
  ],
  "notas": [
    "Terminar o almoço até 15h15 e nada depois: a comunhão é por volta de 16h30.",
    "Se perder o tour das 11h30, o das 12h ainda cabe, encurtando a loja.",
    "Com mar grande, o Two Step sai: o painel avisa, e a manhã vira Kahaluʻu (parte rasa) ou piscina.",
    "Levar máscara e snorkel: no Two Step não há aluguel na beira da água.",
  ]},

 {"dia": "2027-01-03", "regiao": "bi", "titulo": "Kaunaʻoa e Waialea",
  "cabecalho": "Duas baías abrigadas de areia branca em Kohala, com snorkel, baleias-jubarte no mirante "
                "de Puʻukoholā e missa às 16h em Kona",
  "trechos": [
    ("07:00", "Café da manhã no Outrigger", "Cedo: as vagas de Kaunaʻoa acabam antes das 9h", "40 min"),
    ("07:45", "Hotel até o Mauna Kea Beach Hotel", "Hwy 19 norte, passando o aeroporto e Waikoloa",
     "65 km, 1h10"),
    ("08:55", "Passe de acesso público na guarita", "Pedir na guarita do hotel o passe de praia: "
     "são poucas vagas. Se já acabaram, seguir para Waialea, a 10 min, e ficar lá a manhã toda", "5 min"),
    ("09:00", "Kaunaʻoa (Mauna Kea Beach): praia e snorkel", "Meia-lua de areia branca, mar em geral calmo; "
     "snorkel nas pedras das pontas. Chuveiro e banheiro públicos. De frente para a baía de "
     "Kawaihae: entre um snorkel e outro, olhar o horizonte atrás de borrifos de baleia", "2h"),
    ("11:10", "Almoço em Kawaihae", "Porto a 10 min. Lanche simples; conferir no dia o que está "
     "aberto", "40 min"),
    ("11:55", "Mirante de Puʻukoholā Heiau", "Baleias-jubarte: a 2 min do porto, de graça. "
     "Do centro de visitantes, trilha curta até o heiau e o mirante sobre a baía de Kawaihae. "
     "Na temporada há voluntários do santuário das baleias ajudando a avistar. Levar o binóculo", "25 min"),
    ("12:35", "Waialea Bay (Beach 69): praia e snorkel", "Baía abrigada com árvores até a areia, 5 min ao sul "
     "de Hāpuna. Snorkel junto às pedras dos dois lados. Estacionamento do parque estadual. "
     "Puakō também é ponto de baleia: ficar de olho no mar", "1h40"),
    ("14:15", "Chuveiro e roupa de missa", "Trocar em Waialea: não há tempo de passar no hotel", "15 min"),
    ("14:30", "Waialea até St. Michael", "Hwy 19 sul até Kailua-Kona", "50 km, 1h"),
    ("16:00", "Missa em St. Michael", "Epifania, de preceito. Chegar 15h30 para a oração", "1h10"),
    ("17:30", "Jantar no Pine Tree Cafe", "73-4040 Hulikoa Dr, 15 min ao norte da igreja. Fecha às 19h", "1h"),
  ],
  "notas": [
    "Hāpuna, a praia grande entre as duas, fica como reserva: tem salva-vidas, mas é praia "
    "de onda, sem snorkel.",
    "Levar máscara e snorkel: não há aluguel em Kaunaʻoa nem em Waialea.",
    "Kaunaʻoa e Waialea são a alternativa quando o mar está grande em Makalawena e Kua Bay, e "
    "vice-versa: o painel compara a onda dos dois trechos e sugere a troca com 01/01.",
    "Almoço até 13h: a comunhão é por volta de 16h30.",
    "Baleias-jubarte: Kohala é a melhor costa da ilha para vê-las (temporada de dezembro a abril, "
    "pico em janeiro e fevereiro). Mais avistamentos pela manhã, com o mar calmo. Puʻukoholā abre "
    "das 8h30 às 16h30; o estacionamento fecha às 16h.",
  ]},

 {"dia": "2027-01-04", "regiao": "bi", "titulo": "Kua Bay antes do voo",
  "cabecalho": "Última praia, a 10 minutos do aeroporto, e o Jeep de volta às 14h",
  "trechos": [
    ("08:15", "Café da manhã no Outrigger", "Depois da missa das 7h em St. Michael", "45 min"),
    ("09:15", "Fechar as malas e check-out", "Roupa de viagem separada por cima, numa sacola; "
     "documentos e eletrônicos na mochila que vai para a areia", "45 min"),
    ("10:15", "Abastecer e buscar o poke", "Posto em Kailua-Kona e Da Poke Shack, na Aliʻi "
     "Drive, que abre às 10h30. Para viagem", "35 min"),
    ("10:50", "Kailua-Kona até Kua Bay", "Hwy 19 norte, 4 km depois do aeroporto, entrada à "
     "esquerda para Maniniʻōwali. Asfalto até o estacionamento", "35 min"),
    ("11:30", "Kua Bay (Maniniʻōwali)", "Areia branca e água turquesa. Almoçar o poke na "
     "chegada. Sem sombra: chapéu e protetor. Com onda quebrando na areia, só molhar os pés", "1h30"),
    ("13:00", "Chuveiro e roupa de viagem", "No chuveiro da praia", "15 min"),
    ("13:15", "Kua Bay até o aeroporto de Kona", "10 min", "15 min"),
    ("13:30", "Devolver o Jeep", "A devolução é às 14h. Voo AA 58 às 16h30", "30 min"),
  ],
  "notas": [
    "As malas ficam no Jeep durante a praia: nada à vista, e passaportes, carteiras e "
    "eletrônicos vão com vocês para a areia. Se preferirem não arriscar, pular a praia e "
    "almoçar no Da Poke Shack com calma.",
    "Com mar grande ou chuva, o painel avisa na véspera: manhã no resort e poke às 11h.",
  ]},

 {"dia": "2027-01-05", "regiao": "ca", "titulo": "Venice, Getty Center e Santa Monica",
  "cabecalho": "De aplicativo: calçadão de Venice cedo, Getty Center, missa ao meio-dia em St. Monica, poente no píer e voo à 0h59",
  "trechos": [
    ("07:45", "Uber do hotel até o Gjusta", "Rápido: Uber, 25 min, cerca de US$ 25 a 35. Barato: "
     "transfer do hotel até o LAX, ônibus grátis até o LAX/Metro Transit Center e Big Blue Bus Rapid 3 "
     "pela Lincoln Blvd (cerca de US$ 1,25), cerca de 1h10: sair às 7h", "30 min"),
    ("08:15", "Café no Gjusta", "Abre às 7h. Senha na chegada, pedido no balcão", "45 min"),
    ("09:00", "Calçadão de Venice", "A pé: o Gjusta fica a 3 quadras da praia. Ocean Front Walk, "
     "Muscle Beach e a pista de skate", "50 min"),
    ("09:50", "Uber até o Getty Center", "Rápido: Uber, 30 min pela I-405, cerca de US$ 30 a 40; "
     "desce na área de embarque e desembarque da entrada, de onde sai o bondinho. Barato não cabe: de "
     "ônibus é cerca de 1h15 com baldeação (Metro E Line e ônibus 761 até a Sepulveda Blvd)", "35 min"),
    ("10:25", "Getty Center", "Reservado: 2 entradas grátis às 10h30, ingressos no e-mail e no Wallet. "
     "Bondinho até o topo, Central Garden, vista de LA e as galerias de pintura (Van Gogh, "
     "Irises; Monet). Aberto das 10h às 18h30 na terça", "1h20"),
    ("11:45", "Uber até St. Monica", "Rápido: Uber, 20 min, cerca de US$ 20 a 30. De ônibus "
     "passa de 50 min e perde o início da missa", "25 min"),
    ("12:10", "Missa em St. Monica", "", "50 min"),
    ("13:00", "Uber até o Gjelina", "Rápido: Uber, 15 min, cerca de US$ 15 a 20. Barato: patinete "
     "elétrico (Lime ou Bird) pela ciclovia da praia, cerca de 20 min e US$ 8 por pessoa, ou Big Blue "
     "Bus linha 1 pela Main St, cerca de 30 min (chega atrasado para a reserva das 13h15)", "15 min"),
    ("13:15", "Almoço no Gjelina", "Reservado pela agência", "1h15"),
    ("14:45", "Abbot Kinney e Salt & Straw", "A pé, 2 quadras do Gjelina. Lojas e sorvete", "40 min"),
    ("15:25", "Canais de Venice a pé", "10 min a pé da Abbot Kinney: pontes e casas na beira da água", "25 min"),
    ("15:50", "A pé pela orla até o píer de Santa Monica", "Calçadão de Venice e a ciclovia da praia, "
     "cerca de 4 km e 50 min. Se cansar: Uber, 15 min, cerca de US$ 12 a 18", "55 min"),
    ("16:45", "Píer de Santa Monica e Palisades Park", "Poente às 16h58", "50 min"),
    ("17:35", "Uber até o Versailles", "Rápido: Uber, 25 min, cerca de US$ 15 a 20. Depois do jantar, "
     "Uber até o hotel, 20 min, cerca de US$ 20 a 25", "25 min"),
    ("18:00", "Jantar no Versailles", "Cubano, frango ao alho", "1h"),
    ("19:15", "Hotel: banho e malas", "", "2h45"),
    ("22:00", "Saída para o aeroporto", "Transfer grátis do hotel até o terminal internacional (TBIT)", "30 min"),
    ("22:30", "Check-in internacional", "Voo UA 491 para Houston à 0h59 de 06/01", "2h30"),
  ],
  "notas": ["Gjusta até 9h: a comunhão é por volta de 12h40, então o jejum fica cumprido.",
            "Deslocamentos: tudo de Uber (ou Lyft) é o jeito rápido; o dia inteiro fica em cerca de US$ 150 a 200 "
            "(estimativa, varia com a demanda). O barato que cabe no horário: ir a pé do Gjusta ao calçadão e da "
            "Abbot Kinney ao píer (tarde toda a pé, com os canais), e patinete de St. Monica ao Gjelina. O Getty não tem opção barata que caiba.",
            "Getty Center: reservado para 2 às 10h30 (grátis), ingressos no e-mail do Rafael. "
            "De aplicativo não há estacionamento a pagar. Fecha às segundas; na terça abre das 10h às 18h30. "
            "O Getty Villa, em Malibu, fecha às terças."]},
]

# Destino de cada parada do roteiro, para o link "Rota" abrir o Google Maps
# tracando o caminho de onde a pessoa estiver ate la. {dia: {hora: busca}}
DESTINOS = {
    "2026-12-22": {
        "09:00": "Alamo Rent A Car, Los Angeles International Airport",
        "11:10": "Old Mission Santa Barbara, 2201 Laguna St, Santa Barbara, CA",
        "12:05": "Santa Barbara County Courthouse, 1100 Anacapa St, Santa Barbara, CA",
        "13:50": "Copenhagen Drive, Solvang, CA",
        "16:00": "Pismo Beach Pier, Pismo Beach, CA",
        "17:30": "St. Patrick Catholic Church, 501 Fair Oaks Ave, Arroyo Grande, CA",
        "21:00": "Gosby House Inn, 643 Lighthouse Ave, Pacific Grove, CA",
        "21:15": "Taco Bell, 1830 Fremont Blvd, Seaside, CA"},
    "2026-12-23": {
        "08:40": "Monarch Grove Sanctuary, 250 Ridge Rd, Pacific Grove, CA",
        "09:00": "17-Mile Drive Pacific Grove Gate, Pacific Grove, CA",
        "10:50": "Bixby Creek Bridge, Big Sur, CA",
        "11:50": "Point Lobos State Natural Reserve, Carmel, CA",
        "12:45": "Stationaery, San Carlos Square, Carmel-by-the-Sea, CA",
        "14:00": "Cottage of Sweets, Ocean Ave, Carmel-by-the-Sea, CA",
        "15:20": "Mission Ranch Restaurant, 26270 Dolores St, Carmel, CA",
        "17:45": "Gosby House Inn, 643 Lighthouse Ave, Pacific Grove, CA",
        "19:45": "La Bicyclette, Dolores St and 7th Ave, Carmel-by-the-Sea, CA"},
    "2026-12-24": {
        "07:35": "Old Mission Santa Barbara, 2201 Laguna St, Santa Barbara, CA",
        "08:55": "Taco Bell, 821 N Milpas St, Santa Barbara, CA",
        "11:25": "gas station near Los Angeles International Airport",
        "11:40": "Alamo Rent A Car, 5251 W 98th St, Los Angeles, CA",
        "15:18": "Los Angeles International Airport"},
    "2026-12-27": {
        "10:00": "1778 Ala Moana Blvd, Honolulu, HI",
        "10:45": "Lanai Lookout, Honolulu, HI",
        "11:05": "Halona Blowhole Lookout, Honolulu, HI",
        "11:30": "Makapuu Point Lookout, Waimanalo, HI",
        "12:10": "Lanikai Beach, Kailua, HI",
        "13:10": "Kalapawai Market, Kailua, HI",
        "14:30": "Kualoa Regional Park, Kaneohe, HI",
        "15:40": "Kuilima Cove, Turtle Bay, Kahuku, HI",
        "16:30": "Waimea Bay Beach Park, Haleiwa, HI",
        "17:20": "Haleiwa, HI",
        "19:20": "Best Buy, 478 Alakawa St, Honolulu, HI"},
    "2027-01-01": {
        "09:35": "Mahaiula Beach, Kekaha Kai State Park, Kailua-Kona, HI",
        "10:45": "Makalawena Beach, Kailua-Kona, HI",
        "08:20": "Kahaluu Beach Park, Kailua-Kona, HI",
        "18:30": "Umekes Fish Market Bar and Grill, 74-5599 Pawai Pl, Kailua-Kona, HI"},
    "2027-01-02": {
        "09:20": "Two Step, Honaunau Bay, Captain Cook, HI",
        "11:30": "Greenwell Farms, 81-6581 Mamalahoa Hwy, Kealakekua, HI",
        "15:40": "St. Michael the Archangel Church, 75-5769 Alii Dr, Kailua-Kona, HI",
        "17:30": "Broke Da Mouth Grindz, 74-5565 Luhia St, Kailua-Kona, HI"},
    "2027-01-03": {
        "09:00": "Kaunaoa Beach, Mauna Kea Beach Hotel, Waimea, HI",
        "11:10": "Kawaihae Harbor, Kawaihae, HI",
        "11:55": "Puukohola Heiau National Historic Site, Kawaihae, HI",
        "12:35": "Waialea Beach, Puako, HI",
        "16:00": "St. Michael the Archangel Church, 75-5769 Alii Dr, Kailua-Kona, HI",
        "17:30": "Pine Tree Cafe, 73-4040 Hulikoa Dr, Kailua-Kona, HI"},
    "2027-01-04": {
        "10:15": "Da Poke Shack, 76-6246 Alii Dr, Kailua-Kona, HI",
        "11:30": "Maniniowali Beach (Kua Bay), Kailua-Kona, HI",
        "13:30": "Ellison Onizuka Kona International Airport, Kailua-Kona, HI"},
    "2026-12-28": {
        "06:40": "Sts. Peter and Paul Catholic Church, 800 Kaheka St, Honolulu, HI",
        "07:50": "Eggs 'n Things, 343 Saratoga Rd, Honolulu, HI",
        "09:45": "Alamo Rent A Car, 300 Rodgers Blvd, Honolulu, HI",
        "16:00": "Hilo International Airport, Hilo, HI",
        "16:30": "Hilo Hawaiian Hotel, 71 Banyan Dr, Hilo, HI",
        "17:15": "Liliuokalani Gardens, Hilo, HI",
        "18:05": "King Kamehameha Statue, Wailoa River State Park, Hilo, HI",
        "18:30": "Kuhio Grille, 80 Pauahi St, Hilo, HI",
        "19:35": "Palace Theater, 38 Haili St, Hilo, HI",
        "20:25": "Hilo Hawaiian Hotel, 71 Banyan Dr, Hilo, HI"},
    "2026-12-29": {
        "10:25": "Cafe 100, 969 Kilauea Ave, Hilo, HI",
        "11:15": "Hilo Farmers Market, Mamo St, Hilo, HI",
        "12:25": "Hilo Hawaiian Hotel, 71 Banyan Dr, Hilo, HI",
        "13:55": "Ken's House of Pancakes, 1730 Kamehameha Ave, Hilo, HI",
        "14:45": "Carlsmith Beach Park, Hilo, HI",
        "16:15": "Hilo Hawaiian Hotel, 71 Banyan Dr, Hilo, HI",
        "16:55": "Malia Puka o Kalani Church, 326 Desha Ave, Hilo, HI",
        "17:15": "Malia Puka o Kalani Church, 326 Desha Ave, Hilo, HI",
        "18:05": "Hilo Bay Cafe, 123 Lihiwai St, Hilo, HI",
        "19:25": "Target, 391 E Makaala St, Hilo, HI",
        "20:30": "Hilo Hawaiian Hotel, 71 Banyan Dr, Hilo, HI"},
    "2026-12-30": {
        "07:05": "Rainbow Falls, Hilo, HI",
        "07:35": "Ken's House of Pancakes, 1730 Kamehameha Ave, Hilo, HI",
        "08:40": "Akaka Falls State Park, Honomu, HI",
        "10:00": "Hawaii Tropical Bioreserve and Garden, Papaikou, HI",
        "11:30": "KTA Super Stores Puainako, Hilo, HI",
        "12:15": "St. Joseph Catholic Church, 43 Kapiolani St, Hilo, HI",
        "14:30": "Waipio Valley Lookout, Honokaa, HI",
        "14:50": "Mauna Kea Visitor Information Station, HI",
        "16:30": "Mauna Kea Visitor Information Station, HI",
        "17:10": "Mauna Kea Summit, HI",
        "17:53": "Mauna Kea Summit, HI",
        "19:30": "Hilo Hawaiian Hotel, 71 Banyan Dr, Hilo, HI"},
    "2026-12-31": {
        "08:40": "Liliuokalani Gardens, Hilo, HI",
        "09:00": "Suisan Fish Market, 93 Lihiwai St, Hilo, HI",
        "10:00": "Kilauea Overlook, Hawaii Volcanoes National Park",
        "11:30": "Nahuku Thurston Lava Tube, Hawaii Volcanoes National Park",
        "12:45": "Holei Sea Arch, Hawaii Volcanoes National Park",
        "15:50": "Punaluu Black Sand Beach, HI",
        "18:35": "Outrigger Kona Resort and Spa, 78-128 Ehukai St, Kailua-Kona, HI"},
}
for _p in ROTEIRO:
    _p["destinos"] = DESTINOS.get(_p["dia"], {})

# ---------------------------------------------------------------- hoteis
_H_LAX = ("Holiday Inn LAX", "Holiday Inn Los Angeles LAX Airport, 9901 S La Cienega Blvd, Los Angeles, CA")
_H_GOSBY = ("Gosby House Inn", "Gosby House Inn, 643 Lighthouse Ave, Pacific Grove, CA")
_H_AMB = ("The Ambassador of Waikiki", "The Ambassador Hotel of Waikiki, 2040 Kuhio Ave, Honolulu, HI")
_H_HILO = ("Hilo Hawaiian Hotel", "Hilo Hawaiian Hotel, 71 Banyan Dr, Hilo, HI")
_H_KONA = ("Outrigger Kona Resort & Spa", "Outrigger Kona Resort and Spa, 78-128 Ehukai St, Kailua-Kona, HI")
# hotel onde se dorme na noite de cada dia (as datas da lista "Honeymoon" do Maps)
_H_TULIP = ("Royal Tulip Brasília Alvorada",
            "Royal Tulip Brasilia Alvorada, SHTN Trecho 1 Conjunto 1B Bloco C, Brasilia, DF")
_H_CHAPADA = ("Agra Refúgios · casa Jacarandá", "Agra Refúgios, São Jorge, Alto Paraíso de Goiás, GO")
HOTEIS = {"2026-12-12": _H_TULIP, "2026-12-14": _H_CHAPADA, "2026-12-15": _H_CHAPADA,
          "2026-12-16": _H_CHAPADA,
          "2026-12-21": _H_LAX, "2026-12-22": _H_GOSBY, "2026-12-23": _H_GOSBY,
          "2026-12-24": _H_AMB, "2026-12-25": _H_AMB, "2026-12-26": _H_AMB, "2026-12-27": _H_AMB,
          "2026-12-28": _H_HILO, "2026-12-29": _H_HILO, "2026-12-30": _H_HILO,
          "2026-12-31": _H_KONA, "2027-01-01": _H_KONA, "2027-01-02": _H_KONA, "2027-01-03": _H_KONA,
          "2027-01-04": _H_LAX}

# ---------------------------------------------------------------- reservas
# Passeios que exigem reserva com data marcada, conferidos em 13/11/2026.
# "abre" = dia (em Brasilia) em que a reserva passa a existir; "" = ja da para fazer.
def _rs(dia, nome, abre, quando, nota, url):
    return {"dia": dia, "nome": nome, "abre": abre, "quando": quando, "nota": nota, "url": url}


RESERVAS = [
    # Hanauma Bay 27/12: esgotou em 25/12 (Rafael), saiu do roteiro.
]

# ---------------------------------------------------------------- refeicoes
# Revisto em 30/11/2026 a pedido do Rafael: cafe, almoco e jantar em todos os
# dias; em Waikiki e Hilo os hoteis nao tem cafe (LAX 21/12, Gosby e Outrigger tem, pelos vouchers) (Waikiki: a pe do Ambassador,
# 2040 Kuhio Ave; Hilo: de carro). Lugares dos locais e baratos primeiro; um
# "bom da cidade" por cidade (bom=True). "plano" = reservado ou decidido por eles.
# Preco em USD para os dois, com taxa e gorjeta. Nada de sopa (regra de saude):
# no Aha 'Aina, pedir troca da chowder.
def _r(dia, ref, nome, onde, busca, preco, nota="", plano=False, hora="", bom=False,
       reserva=""):
    return {"dia": dia, "ref": ref, "nome": nome, "onde": onde, "busca": busca,
            "preco": preco, "nota": nota, "plano": plano, "hora": hora, "bom": bom,
            "reserva": reserva}


REFEICOES = [
    # 21/12, chegada a LA
    _r("2026-12-21", "Almoço", "Aeroporto do Panamá (PTY)", "Na escala, antes do UA 1031 das 11h35",
       "Aeropuerto Internacional de Tocumen, Panamá", 40,
       "Almoçar no Panamá, por volta das 10h30: a conexão em Houston tem 1h25 com imigração e "
       "nova inspeção, sem tempo de comer. Levar um lanche para o trecho até Los Angeles."),
    _r("2026-12-21", "Jantar", "Chipotle", "La Tijera Blvd, a 3 km do hotel",
       "Chipotle, 6719 La Tijera Blvd, Los Angeles, CA 90045", 35,
       "Terminar até 20h15, uma hora antes da comunhão da missa das 21h (jejum eucarístico). "
       "Se o voo atrasar, jantar depois da missa: aberto até 23h. Faz entrega no hotel.", plano=True),
    # 22/12
    _r("2026-12-22", "Café da manhã", "No Holiday Inn LAX", "Incluído para os dois",
       "Holiday Inn Los Angeles LAX Airport, 9901 S La Cienega Blvd, Los Angeles, CA", 0,
       "Se quiserem o clássico de LA: Randy's Donuts, o donut gigante, a 3 km da Alamo."),
    _r("2026-12-22", "Almoço", "Em Solvang", "Copenhagen Drive, o vilarejo dinamarquês",
       "Copenhagen Drive, Solvang, CA", 60, "Por volta de 14h. Terminar até 16h50 por causa do jejum.",
       plano=True),
    _r("2026-12-22", "Jantar", "Taco Bell", "Seaside, para comer no quarto",
       "Taco Bell, 1830 Fremont Blvd, Seaside, CA", 25,
       "Depois do check-in das 21h, a 10 min da Gosby House. Aberto até 2h (Google Maps, 22/12). "
       "O drive-thru costuma demorar: pedir pelo app ou no balcão.", plano=True),
    _r("2026-12-23", "Café da manhã", "Na Gosby House", "Pacific Grove",
       "Gosby House Inn, 643 Lighthouse Ave, Pacific Grove, CA", 0,
       "Depois da missa das 7h30 em San Carlos (jejum eucarístico)."),
    _r("2026-12-23", "Almoço", "Stationæry", "San Carlos Square, Carmel",
       "Stationaery, San Carlos St, Carmel-by-the-Sea, CA", 80,
       "O brunch mais falado de Carmel, servido todo dia das 8h às 15h. O cinnamon roll é o "
       "prato famoso e, segundo o vídeo, pode acabar ainda de manhã: pedir logo ao sentar. "
       "Tel. (831) 250-7183.", plano=True, hora="12h45",
       reserva="Brunch para 2, reservado pela agência no Tock. Cancelar com 24 horas de antecedência."),
    _r("2026-12-23", "Lanche", "Doces da Ocean Avenue", "Carmel, a pé depois do brunch",
       "Cottage of Sweets, Ocean Ave, Carmel-by-the-Sea, CA", 30,
       "Cottage of Sweets (fudge e balas inglesas, 10h às 20h), Carmel Bakery (a padaria de "
       "1906, 7h às 19h) e Lula's Chocolates, na Carmel Plaza (caramelos, 10h às 18h, horário "
       "de um agregador). Também há a It's All About the Chocolate, na Dolores com a 7th."),
    _r("2026-12-23", "Lanche", "Mission Ranch", "Dolores St, Carmel, 5 min de carro",
       "Mission Ranch Restaurant, 26270 Dolores St, Carmel, CA", 70,
       "O rancho do Clint Eastwood: vinho e uma entrada no pátio, com as ovelhas no pasto e o "
       "mar ao fundo, no poente das 16h58. Não aceita reserva: chegar às 15h30, antes de o bar "
       "abrir às 16h. Não jantar aqui: a mesa do La Bicyclette é às 20h15.",
       plano=True, hora="15h30"),
    _r("2026-12-23", "Jantar", "La Bicyclette", "Carmel-by-the-Sea",
       "La Bicyclette, Dolores St and 7th Ave, Carmel-by-the-Sea, CA", 200,
       "No dia 24 a saída é às 4h: não esticar a noite.",
       plano=True, hora="20h15", bom=True,
       reserva="Mesa para 2, OpenTable 43012. Tolerância de 15 min; faltar ou cancelar com "
               "menos de 24h custa US$ 30 por pessoa."),
    # 24/12
    _r("2026-12-24", "Café da manhã", "Taco Bell", "Milpas St, Santa Barbara, depois da missa",
       "Taco Bell, 821 N Milpas St, Santa Barbara, CA", 18,
       "Com a saída às 3h15, nada abre antes: café de posto em Paso Robles às 5h10 e o café da "
       "manhã de verdade em Santa Barbara, depois da missa das 8h. Pedir junto com o almoço. "
       "Conferir o horário da loja na véspera; se estiver fechada, parar no primeiro Taco Bell "
       "de Ventura. Vale levar fruta ou biscoito comprados na véspera em Carmel."),
    _r("2026-12-24", "Almoço", "Taco Bell para viagem", "Comprado em Santa Barbara, na parada das 8h55",
       "Taco Bell, 821 N Milpas St, Santa Barbara, CA", 22,
       "Comer no carro ou no portão de embarque, em vez de almoçar no aeroporto. Burritos e "
       "quesadillas aguentam melhor a estrada do que tacos crocantes. Comida sólida passa na "
       "inspeção do aeroporto; bebida não. Se a loja atrasar na véspera de Natal, seguir viagem "
       "e almoçar no terminal."),
    _r("2026-12-24", "Jantar", "Musubi Cafe Iyasume", "Kūhiō Ave, 12 min a pé do hotel",
       "Musubi Cafe Iyasume, 2427 Kuhio Ave, Honolulu, HI", 25,
       "Chegada ao hotel perto de 20h30. Musubi e onigiri dos locais, só dinheiro. As fontes "
       "divergem sobre o fechamento (20h ou 21h), e é véspera de Natal: se estiver fechado, a "
       "Cheesecake Factory do Royal Hawaiian Center costuma abrir até 23h (conferir na "
       "véspera). Missa do Galo à meia-noite."),
    # 25/12, Natal em Waikiki
    _r("2026-12-25", "Café da manhã", "Eggs 'n Things", "Saratoga Rd, 8 min a pé",
       "Eggs 'n Things, 343 Saratoga Rd, Honolulu, HI", 50,
       "Panquecas, clássico de Waikiki, abre às 6h. Fila no Natal: chegar antes das 8h e terminar até 9h30, uma hora antes da comunhão da missa das 10h (jejum eucarístico)."),
    _r("2026-12-25", "Almoço", "Poké Bar Waikiki", "Em frente à St. Augustine, para levar e comer no quarto",
       "Poké Bar Waikiki, 2526 Kalakaua Ave, Honolulu, HI", 40,
       "Nota 4,7 no Google Maps; abre às 10h no Natal. Comprar na saída da missa e comer no "
       "quarto, para a Ana Cecília descansar. Plano B: Liliha Bakery, aberta até 15h hoje."),
    _r("2026-12-25", "Jantar", "Duke's Waikiki", "Na areia, 12 min a pé",
       "Duke's Waikiki, 2335 Kalakaua Ave, Honolulu, HI", 110,
       "Era o único horário livre. Antes, o poente no Barefoot Bar do próprio Duke's, sem "
       "reserva, por volta das 17h30.", plano=True, hora="21h15", bom=True,
       reserva="Mesa para 2, reservada pela agência, sem cartão de garantia."),
    # 26/12
    _r("2026-12-26", "Café da manhã", "The Sunrise Shack", "A 2 min a pé da St. Augustine, no balcão",
       "The Sunrise Shack, 2570 Kalakaua Ave, Honolulu, HI", 30,
       "Depois da missa das 7h (jejum eucarístico). Açaí e bowls; nota 4,8 (2.557) no Google Maps, "
       "abre às 6h. Outras opções rápidas a pé: Musubi Cafe Iyasume e Coffee Window, ambos em "
       "2427 Kūhiō Ave, abrem às 6h30. Com mesa: Lulu's Waikiki, em frente à igreja, abre às 7h."),
    _r("2026-12-26", "Almoço", "Alicia's Market", "Kalihi, 15 min de Pearl Harbor",
       "Alicia's Market, 267 Mokauea St, Honolulu, HI", 40,
       "Poke e assados. De aplicativo. Almoçar entre 11h e 13h: a fonte mais recente indica "
       "funcionamento só das 10h às 14h. Confirmar na véspera: (808) 841-1921.", plano=True),
    _r("2026-12-26", "Jantar", "Side Street Inn on Beach Walk", "280 Beach Walk Ave, em Waikiki, a pé",
       "Side Street Inn, 280 Beach Walk Ave, Honolulu, HI", 80,
       "O favorito dos moradores: porções grandes para dividir, com o arroz frito e as "
       "costeletas de porco da casa. É a unidade de Waikiki, não a da Kapahulu. A casa limita "
       "a mesa a 2 horas. Tel. (808) 739-3939.", plano=True, hora="19h30",
       reserva="Mesa para 2, reservada pela agência. Limite de 2 horas na mesa."),
    # 27/12, dia com carro
    _r("2026-12-27", "Café da manhã", "Island Vintage Coffee", "Royal Hawaiian Center, 10 min a pé",
       "Island Vintage Coffee, Royal Hawaiian Center, Honolulu, HI", 35,
       "Depois da missa das 8h (jejum eucarístico) e antes do carro às 10h. Açaí e café de Kona."),
    _r("2026-12-27", "Almoço", "Kalapawai Market", "Kailua",
       "Kalapawai Market, 306 S Kalaheo Ave, Kailua, HI", 40, "Sanduíches, ao lado da praia."),
    _r("2026-12-27", "Lanche", "Giovanni's Shrimp Truck", "Kahuku, entre Kualoa e Sunset Beach",
       "Giovanni's Shrimp Truck, 56-505 Kamehameha Hwy, Kahuku, HI", 40,
       "O camarão no alho do North Shore, por volta das 16h. As fontes divergem sobre o "
       "fechamento em Kahuku (17h ou 18h30): chegar antes das 16h30. Tel. (808) 293-1839."),
    _r("2026-12-27", "Jantar", "Food trucks de Haleʻiwa", "Haleʻiwa, no poente",
       "Haleiwa food trucks, Kamehameha Hwy, Haleiwa, HI", 35,
       "Jantar leve no poente (17h58), antes de voltar. O Rainbow Drive-In, plano anterior, "
       "fecha às 20h no domingo, antes da chegada a Waikiki."),
    # 28/12
    _r("2026-12-28", "Café da manhã", "Eggs 'n Things", "Saratoga Rd, 7 min a pé do hotel, depois da missa",
       "Eggs 'n Things, 343 Saratoga Rd, Honolulu, HI", 45,
       "Depois da missa das 7h em Sts. Peter & Paul (jejum eucarístico). Clássico de Waikiki para "
       "panquecas e omeletes; costuma ter fila. Sair até 8h50 para devolver o carro antes das 10h. "
       "Tel. (808) 923-3447.", hora="7h50"),
    _r("2026-12-28", "Almoço", "Poke do Alicia's Market", "Entregue pelo DoorDash no Terminal 1 do HNL, comido no portão",
       "Alicia's Market, 267 Mokauea St, Honolulu, HI", 55,
       "Pedido pelo DoorDash a partir das 10h (o Alicia's aceita pedidos das 10h às 13h40), entrega na "
       "calçada de embarque do Terminal 1. Receber antes de passar pela segurança. Tel. (808) 841-1921. "
       "Plano B: Waialua Bar & Café ou Stinger Ray's, no Terminal 1."),
    _r("2026-12-28", "Jantar", "Kuhio Grille", "Centro de Hilo, 5 min de carro do hotel",
       "Kuhio Grille, 80 Pauahi St, Hilo, HI", 45,
       "Comida havaiana caseira, a casa do laulau de 1 libra. Segunda das 9h às 19h30 (Google "
       "Maps, 17/12/2026): chegar às 18h30 em ponto. Fecha às terças, por isso é hoje.", plano=True),
    # 29/12, snorkel em Hilo
    _r("2026-12-29", "Café da manhã", "Café 100", "Kilauea Ave, Hilo",
       "Cafe 100, 969 Kilauea Ave, Hilo, HI", 30,
       "Berço do loco moco, com pedido no guichê. O Ken's estava lotado.", hora="10h25"),
    _r("2026-12-29", "Almoço", "Ken's House of Pancakes", "Hilo, 5 min de carro do hotel",
       "Ken's House of Pancakes, 1730 Kamehameha Ave, Hilo, HI", 45,
       "O diner clássico de Hilo, das 6h às 21h. De manhã estava lotado; no almoço costuma ser mais tranquilo.", hora="13h55"),
    _r("2026-12-29", "Jantar", "Hilo Bay Cafe", "Na baía, depois da missa das 17h15",
       "Hilo Bay Cafe, 123 Lihiwai St, Hilo, HI", 80,
       "Cozinha local contemporânea de frente para a baía. Terça, jantar das 17h às 20h30 (Yelp, "
       "dez/2026). Outras opções: Pineapples, 332 Keawe St, de terça a domingo das 11h às 22h; "
       "Cafe Pesto, 308 Kamehameha Ave (horário não conferido).", plano=True, hora="18h05"),
    # 30/12, Hamakua e Mauna Kea
    _r("2026-12-30", "Café da manhã", "Ken's House of Pancakes", "Hilo, 10 min de Rainbow Falls",
       "Ken's House of Pancakes, 1730 Kamehameha Ave, Hilo, HI", 35,
       "Às 7h35, depois de Rainbow Falls. Sair até 8h15 para Akaka Falls. É a última "
       "refeição antes da missa das 12h15.", hora="7h35"),
    _r("2026-12-30", "Almoço", "Poke do KTA Super Stores, para viagem", "Hilo, Puainako St",
       "KTA Super Stores Puainako, Hilo, HI", 30,
       "Comprar às 11h30 e comer no carro às 13h, depois da missa (jejum eucarístico). "
       "O Suisan fecha às quartas. Horário do KTA não conferido.", hora="13h"),
    _r("2026-12-30", "Jantar", "Para viagem, do KTA de Hilo", "Para comer na VIS, vendo as estrelas",
       "KTA Super Stores Puainako, Hilo, HI", 30,
       "Comprar junto com o almoço, às 11h30: bentô, musubi ou sanduíche, mais a água. "
       "O lanche da estrada é do Taco Bell de Hilo. A volta a Hilo é perto das 21h, quando o Ken's fecha.",
       hora="18h50"),
    _r("2026-12-31", "Café da manhã", "Hawaiian Style Cafe", "Hilo, Manono St, 5 min de carro",
       "Hawaiian Style Cafe, 681 Manono St, Hilo, HI", 35,
       "Depois da missa das 6h (jejum eucarístico). Se o Ken's de 30/12 tiver agradado, voltar lá "
       "(abre às 6h). O Café 100 hoje só abre às 11h."),
    _r("2026-12-31", "Almoço", "Poke do Suisan Fish Market", "Comprado às 9h em Hilo, comido no parque",
       "Suisan Fish Market, 93 Lihiwai St, Hilo, HI", 35,
       "Para viagem, na bolsa térmica com gelo, e comido por volta das 12h15 no parque dos vulcões. "
       "Quinta das 9h às 15h (site oficial, sem aviso de fim de ano). Se estiver fechado, comprar o "
       "almoço na Kilauea General Store, em Volcano.", hora="12h15"),
    _r("2026-12-31", "Jantar", "Aha ʻAina, réveillon no PIKO", "Outrigger Kona",
       "Outrigger Kona Resort and Spa, 78-128 Ehukai St, Kailua-Kona, HI", 370,
       "US$ 149 por pessoa com vinhos. O menu tem chowder: pedir troca.",
       plano=True, hora="20h30",
       reserva="Mesa para 2, OpenTable 214390 (vale o horário do voucher)."),
    # 01/01
    _r("2027-01-01", "Café da manhã", "No Outrigger Kona", "Incluído na diária, para os dois",
       "Outrigger Kona Resort and Spa, 78-128 Ehukai St, Kailua-Kona, HI", 0,
       "Às 7h30: a missa do dia é às 17h."),
    _r("2027-01-01", "Almoço", "Piquenique em Makalawena", "Na praia, levado na mochila",
       "Makalawena Beach, Kailua-Kona, HI", 30,
       "Sanduíches, poke, fruta e 3 litros de água, comprados na véspera ou de manhã no KTA do "
       "Keauhou Shopping Center, ao lado do hotel (conferir o horário de feriado). Se ficarem no "
       "resort, brunch no Island Lava Java, na Aliʻi Drive."),
    _r("2027-01-01", "Jantar", "Umekes Fish Market Bar & Grill", "Kailua-Kona, 15 min do hotel",
       "Umekes Fish Market Bar and Grill, 74-5599 Pawai Pl, Kailua-Kona, HI", 65,
       "Poke dos locais, pratos quentes e peixe grelhado, com lugar para sentar. Aberto todo dia "
       "das 11h às 21h, sem reserva; no feriado de 1º de janeiro, conferir o horário no dia. "
       "A mesa do Big Kahuna Beach Grill (20h) fica sem uso: não tem cartão de garantia "
       "nem multa. Às 18h30, depois da missa das 17h.", plano=True, hora="18h30"),
    # 02/01
    _r("2027-01-02", "Café da manhã", "No Outrigger Kona", "Incluído na diária, para os dois",
       "Outrigger Kona Resort and Spa, 78-128 Ehukai St, Kailua-Kona, HI", 0),
    _r("2027-01-02", "Almoço", "Umekes Fish Market Bar & Grill", "Kailua-Kona, 15 min do hotel",
       "Umekes Fish Market Bar and Grill, 74-5599 Pawai Pl, Kailua-Kona, HI", 60,
       "O bom de Kona: o poke dos locais, com pratos quentes, peixe grelhado e lugar para "
       "sentar. Aberto todo dia das 11h às 21h. Às 14h05, depois do tour e do banho.", bom=True),
    _r("2027-01-02", "Jantar", "Broke Da Mouth Grindz", "Kailua-Kona, 10 min de St. Michael",
       "Broke Da Mouth Grindz, 74-5565 Luhia St, Kailua-Kona, HI", 40,
       "Prato feito local muito bem avaliado: frango com alho e furikake, costela kalbi. Sábado "
       "das 11h às 14h30 e das 16h às 19h30 (Google Maps, 17/12/2026). Às 17h30, depois da missa "
       "das 16h. Sem reserva.", plano=True, hora="17h30"),
    # 03/01
    _r("2027-01-03", "Café da manhã", "No Outrigger Kona", "Incluído na diária, para os dois",
       "Outrigger Kona Resort and Spa, 78-128 Ehukai St, Kailua-Kona, HI", 0),
    _r("2027-01-03", "Almoço", "Kawaihae, perto de Kaunaʻoa", "Kohala",
       "Kawaihae Harbor, HI", 40,
       "Lanche simples no porto de Kawaihae, a 10 min de Kaunaʻoa. Conferir no dia o que está "
       "aberto; plano B: Foodland de Waimea."),
    _r("2027-01-03", "Jantar", "Pine Tree Cafe", "Kailua-Kona, 15 min ao norte de St. Michael",
       "Pine Tree Cafe, 73-4040 Hulikoa Dr, Kailua-Kona, HI", 35,
       "Prato feito dos locais, perto do aeroporto. Todo dia das 6h às 19h (Google Maps, "
       "17/12/2026): chegar até as 17h45. Fica na direção contrária do hotel, 35 min de volta.",
       plano=True, hora="17h30"),
    _r("2027-01-04", "Café da manhã", "No Outrigger Kona", "Incluído na diária, para os dois",
       "Outrigger Kona Resort and Spa, 78-128 Ehukai St, Kailua-Kona, HI", 0,
       "Depois da missa das 7h (jejum eucarístico)."),
    _r("2027-01-04", "Almoço", "Da Poke Shack", "Aliʻi Drive, 10 min do hotel",
       "Da Poke Shack, 76-6246 Alii Dr, Kailua-Kona, HI", 35,
       "O poke mais famoso da ilha, num balcão simples. Fecha sábado e domingo; na segunda abre "
       "das 10h30 às 16h, ou até acabar o peixe. Buscar às 10h30, para viagem, e comer em Kua Bay, a "
       "10 min do aeroporto, antes de devolver o Jeep às 14h. Plano B: Pine Tree Cafe, a 5 min do aeroporto, "
       "aberto das 6h às 19h."),
    _r("2027-01-04", "Jantar", "No aeroporto de Kona", "Antes do AA 58 das 16h30",
       "Ellison Onizuka Kona International Airport, Kailua-Kona, HI", 30,
       "Voo de 5h29 sem refeição: comprar algo no aeroporto ou levar um prato do Pine Tree Cafe."),
    # 05/01, ultimo dia em LA
    _r("2027-01-05", "Café da manhã", "Gjusta", "Sunset Ave, Venice, a 3 quadras da praia",
       "Gjusta, 320 Sunset Ave, Venice, CA", 50,
       "O bom de Los Angeles: padaria e delicatéssen num galpão, das 7h às 16h. Pega-se a senha "
       "na chegada, pede-se no balcão e a mesa do pátio vem depois. Sair do hotel às 7h45, 25 min "
       "de aplicativo, para chegar ao Getty às 10h30. Tel. (310) 314-0320.", bom=True, hora="8h15"),
    _r("2027-01-05", "Almoço", "Gjelina", "Abbot Kinney Blvd, Venice",
       "Gjelina, 1429 Abbot Kinney Blvd, Venice, CA", 90,
       "Pizzas de forno a lenha e pratos de legumes para dividir. Almoço das 11h30 às 14h30: "
       "chegar às 13h15, vindo da missa das 12h10 em St. Monica (15 min de aplicativo). "
       "Tel. (310) 450-1429. Opção barata: Teddy's "
       "Red Tacos, 46 Windward Ave, tacos de birria; conferir no Google Maps se a loja segue "
       "aberta.", plano=True, hora="13h15",
       reserva="Mesa para 2, reservada pela agência no SevenRooms. Avisar com 24 horas se mudar."),
    _r("2027-01-05", "Lanche", "Salt & Straw", "Abbot Kinney Blvd, a 2 quadras do Gjelina",
       "Salt & Straw, 1357 Abbot Kinney Blvd, Venice, CA", 15,
       "Sorvete artesanal, aberto das 12h às 23h. Depois do almoço, passeando pela Abbot Kinney."),
    _r("2027-01-05", "Jantar", "Versailles", "Venice Blvd, a caminho do hotel",
       "Versailles, 10319 Venice Blvd, Los Angeles, CA", 55,
       "Cubano, famoso pelo frango ao alho. Listagens dão aberto das 11h às 21h, por ordem de "
       "chegada: jantar às 18h, 25 min de aplicativo desde o píer. Tel. (310) 558-3168. Depois, "
       "hotel e saída para o aeroporto às 22h.", hora="18h"),
]

# O que pedir em cada refeicao: comentarios do Rafael (25/12/2026), chave (dia, refeicao).
PEDIR = {
    ("2026-12-25", "Café da manhã"): "As Strawberry Whip Cream Pancakes (com montanha de chantilly e macadâmia) são o clássico absoluto, ou o Loco Moco se preferir salgado.",
    ("2026-12-25", "Almoço"): "Monte uma tigela com Spicy Ahi (atum apimentado) ou Shoyu Ahi, base de arroz de sushi e finalize com furikake, abacate e cebolinha crocante.",
    ("2026-12-25", "Jantar"): "A Hula Pie (torta de sorvete de macadâmia com base de biscoito de chocolate e calda) é obrigatória. Para jantar, vá de Macadamia Nut & Herb Crusted Fresh Fish.",
    ("2026-12-26", "Café da manhã"): "O Bullet Coffee (café com óleo de coco/MCT e baunilha) e uma tigela de açaí (Blue Dream Bowl ou Tropical Bowl).",
    ("2026-12-26", "Almoço"): "Um dos melhores lugares para Poke e Roast Pork (porco assado). Peça o Spicy Ahi Poke ou o Smoked Meat (carne defumada havaiana) e um Char Siu Pork.",
    ("2026-12-26", "Jantar"): "As porções são gigantes, ótimas para dividir. Peça as Famous Pan Fried Island Pork Chops, o Kimchee Fried Rice e as Garlic Chicken Wings.",
    ("2026-12-27", "Café da manhã"): "O Island Latte (com mel de macadâmia e coco) e o Original Acai Bowl ou o Kona Mocha.",
    ("2026-12-27", "Almoço"): "Ótimo para pegar sanduíches artesanais, café e snacks para a praia. O Pastrami Reuben ou o Turkey Avocado são ótimos.",
    ("2026-12-27", "Lanche"): "O clássico Shrimp Scampi (camarão no alho e manteiga, suja as mãos mesmo, vale a pena!). Se gostar de pimenta, vá de Hot & Spicy.",
    ("2026-12-27", "Jantar"): "Se sobrar espaço, procure pelo Matsumoto Shave Ice (não é truck, mas é ali perto: peça com sorvete de baunilha no fundo e leite condensado por cima) ou tacos de peixe no Surf N Salsa.",
    ("2026-12-28", "Café da manhã"): "Panquecas com chantilly e a calda de coco ou de goiaba da casa, ou um omelete com Portuguese sausage e arroz. Para dividir: as panquecas de macadâmia.",
    ("2026-12-28", "Almoço"): "Poke do Alicia's, pelo DoorDash: limu ahi, spicy ahi e char siu, sem molho à parte. Receber na calçada do Terminal 1 antes da segurança e comer no portão (o AS 1072 saiu do A20 em 25/12). Plano B no Terminal 1: Waialua Bar & Café ou Stinger Ray's.",
    ("2026-12-28", "Jantar"): "Famoso pelo Loco Moco (enorme e tradicional) e pelo Laulau (porco e peixe cozidos no vapor em folha de taro).",
    ("2026-12-29", "Café da manhã"): "Loco Moco tradicional com o ovo over easy; para algo mais leve, ovos com arroz e linguiça portuguesa ou o fried rice.",
    ("2026-12-29", "Almoço"): "Kalua pig com repolho, mahi-mahi ou frango katsu, com arroz e salada de macarrão. De sobremesa, torta de creme de macadâmia ou de lilikoi.",
    ("2026-12-29", "Jantar"): "Peixe fresco do dia, sushi e pratos com ingredientes da ilha, de frente para a baía.",
    ("2026-12-30", "Café da manhã"): "Macadamia Nut Pancakes com calda de coco (haupia) ou o Sumo Breakfast, se a fome for grande.",
    ("2026-12-30", "Almoço"): "Dois poke bowls do balcão de peixe: Spicy Ahi e Shoyu Ahi, com arroz. Pedir talheres e guardanapos.",
    ("2026-12-30", "Jantar"): "Bentô ou Spam Musubi do balcão de pratos prontos, que se comem frios na VIS. Levar também 3 litros de água e um doce. No Taco Bell, para o lanche: burritos (Bean Burrito, Burrito Supreme).",
    ("2026-12-31", "Almoço"): "Poke bowl do peixe do dia: Limu Ahi (com algas) ou Shoyu Ahi, com arroz. Pedir os molhos à parte para aguentar a viagem.",
    ("2026-12-31", "Jantar"): "Aproveite o menu especial da virada, mas foque nos clássicos havaianos que costumam brilhar lá: Poi, Kalua Pig, Lomi Salmon e peixes locais frescos.",
    ("2027-01-01", "Almoço"): "Leve bastante água e frutas/sanduíches comprados cedo (o acesso é por trilha/4x4, não tem estrutura lá).",
    ("2027-01-01", "Jantar"): "O Brand-New-Style Poke (servido sobre arroz e chips de taro), os Umekes Nachos (com atum e molho de wasabi) ou o Ahi Katsu.",
    ("2027-01-02", "Almoço"): "Aproveite para provar um poke diferente do dia anterior, como o Hawaiian Style (com limu e inamona) ou o Fisherman’s Platter.",
    ("2027-01-02", "Jantar"): "O Garlic Furikake Chicken é o carro-chefe e inesquecível. O Kalbi (costela coreana) e o Pork Adobo também são excelentes.",
    ("2027-01-03", "Almoço"): "Recomendo muito o Blue Dragon Restaurant (ambiente legal, pizzas no forno a lenha e pratos locais) ou o Harbor Grill & Seafood Bar (mais rústico, focado em peixe fresco e fish & chips).",
    ("2027-01-03", "Jantar"): "Perfeito para um plate lunch autêntico. Peça o Mochiko Chicken, o Teriyaki Beef ou o Ahi Katsu.",
    ("2027-01-04", "Almoço"): "Chegue cedo (antes do meio-dia) porque acaba rápido. Os melhores são o Shack Special (molho cremoso apimentado) e o Wet Hawaiian (shoyu e óleo de gergelim).",
    ("2027-01-04", "Jantar"): "O Stinger Ray's (a unidade ao ar livre é bem agradável) serve bons tacos de peixe e bebidas locais antes de embarcar.",
    ("2027-01-05", "Café da manhã"): "A padaria/deli definitiva. Peça o Smoked Fish Plate (ou o bagel de salmão defumado), o sanduíche de Porchetta ou o Baklava Croissant.",
    ("2027-01-05", "Almoço"): "Famosa pelas pizzas de fermentação natural e vegetais na brasa. Peça a pizza de Lamb Sausage (linguiça de cordeiro) ou Mushroom, e não pule os Roasted Maitake Mushrooms ou o Charred Broccolini.",
    ("2027-01-05", "Lanche"): "Os sabores sazonais sempre valem a pena, mas dos fixos os melhores são Sea Salt with Caramel Ribbons, Honey Lavender e Olive Oil (surpreendentemente bom!).",
    ("2027-01-05", "Jantar"): "Clássico cubano em LA. O Famous Garlic Chicken (frango no alho e limão com muita cebola) acompanhado de arroz, feijão preto e banana da terra frita (plantains) é obrigatório, ou um Cubano Sandwich.",
}
for _x in REFEICOES:
    _x["pedir"] = PEDIR.get((_x["dia"], _x["ref"]), "")
_faltou = set(PEDIR) - {(x["dia"], x["ref"]) for x in REFEICOES}
assert not _faltou, _faltou

# Cardapios (30/11/2026): (link, tem preco na pagina). Paginas da Toast pedem
# uma verificacao anti-robo que o celular passa sozinho.
CARDAPIOS = {
    "Chipotle": ("https://www.chipotle.com/order", True),
    "Gjusta": ("https://gjusta.com/", False),
    "Gjelina": ("https://www.gjelina.com/", False),
    "Salt & Straw": ("https://saltandstraw.com/pages/abbot-kinney", False),
    "Brophy Bros": ("https://www.brophybros.com/menu", False),
    "Rudolfo's": ("https://www.rudolfoseatery.com/s/Rudolfos-Menu-2026-fall.pdf", True),
    "Stationæry": ("https://www.stationaerycarmel.com/", False),
    "Side Street Inn on Beach Walk": ("https://sidestreetinn.com/in-house-dining-menu/", False),
    "La Bicyclette": ("https://www.labicycletterestaurant.com/", False),
    "Taco Bell (drive-thru)": ("https://www.tacobell.com/food/breakfast", True),
    "Taco Bell para viagem": ("https://www.tacobell.com/food", True),
    "Musubi Cafe Iyasume": ("https://iyasumehawaii.com/menu/", False),
    "Eggs 'n Things": ("https://www.eggsnthings.com/menu", False),
    "Liliha Bakery": ("https://www.lilihabakery.com/_files/ugd/eac7c2_6a148f2a2e054f07b438b7265dfbdb92.pdf", True),
    "Duke's Waikiki": ("https://www.dukeswaikiki.com/menus/", False),
    "Leonard's Bakery": ("https://leonardshawaii.com/menu/", False),
    "Alicia's Market": ("https://www.aliciasmarket.com/menu", False),
    "Island Vintage Coffee": ("https://www.toasttab.com/local/order/ivcroyalhawaiian", True),
    "Cafe Pesto Hilo Bay": ("https://www.cafepesto.com/hilo-bay", True),
    "Kalapawai Market": ("https://www.toasttab.com/local/order/kalapawai-market/r-4cbfb3fe-ff69-4fcf-bf38-5f7f22290fce", True),
    "Rainbow Drive-In": ("https://www.rainbowdrivein.com/menu-kapahulu", True),
    "Hilo Bay Cafe": ("https://hilobaycafe.com/menus/", False),
    "Ken's House of Pancakes": ("https://places.singleplatform.com/kens-house-of-pancakes/menu", False),
    "The Rim, na Volcano House": ("https://hawaiivolcanohouse.com/dining/", False),
    "Hawaiian Style Cafe": ("https://www.toasttab.com/local/order/hawaiianstylecafe", True),
    "Big Island Brewhaus": ("https://www.toasttab.com/bigislandbrewhaus/", True),
    "Café 100": ("https://cafe100.com/menu/", False),
    "Punaluʻu Bake Shop": ("https://www.bakeshophawaii.com/", False),
    "Island Lava Java": ("https://order.toasttab.com/online/island-lava-java", True),
    "Da Poke Shack": ("https://dapokeshack.com/menu/", False),
    "Umekes Fish Market Bar & Grill": ("https://umekes.com/", True),
    "Kona Brewing Hawaii": ("https://konabrewinghawaii.com/assets/resources/locations/menus/Kona-Pub/Kona-Pub-Menu-2026.pdf", True),
    "République": ("https://republiquela.com/menu/", False),
    "Grand Central Market": ("https://grandcentralmarket.com/vendors/", False),
    "Versailles": ("https://www.versaillescubanfood.com/menu", False),
}
# Sem cardapio online: o preco vai na nota.
PRECO_SEM_CARDAPIO = {
    "Giovanni's Shrimp Truck": "Sem cardápio online: prato de camarão com arroz cerca de US$ 17,50; só a janela do caminhão.",
    "Kilauea General Store": "Sem cardápio online: sanduíches da deli Big O's a partir de cerca de US$ 7,50.",
    "Pine Tree Cafe": "Sem cardápio online: plate lunch e loco moco, balcão; preço na parede.",
    "Food trucks de Haleʻiwa": "Sem cardápio único: pratos de US$ 12 a 20 nos caminhões.",
    "Para viagem, do Foodland de Waimea": "Balcão de poke e pratos prontos do mercado: US$ 10 a 18 por pessoa.",
    "Aha ʻAina, réveillon no PIKO": "Menu fechado de réveillon: US$ 149 por pessoa com vinhos.",
}
for _r_ in REFEICOES:
    _c_ = CARDAPIOS.get(_r_["nome"])
    _r_["menu"], _r_["menu_preco"] = _c_ if _c_ else ("", False)
    _r_["preco_nota"] = PRECO_SEM_CARDAPIO.get(_r_["nome"], "")

# ---------------------------------------------------------------- missas
# Conferido em 13/09/2026 nos sites das proprias paroquias (e, onde o site
# bloqueia leitura, no diretorio oficial da diocese). Agregadores erraram quatro
# vezes: vigilia de Kona (e 16h, nao 17h), Little Blue Church de Keauhou (esta
# fechada), catedral de Monterey (7h30, nao 7h45) e os dias de semana de
# Waikiki. Natal e Ano Novo de 2026 ainda nao foram publicados: onde aparece
# "2025", e o horario do ano passado, a confirmar em dezembro.
IGREJAS = {
    "rainhapaz": {
        "nome": "Paróquia Rainha da Paz", "lugar": "Octogonal, Brasília",
        "horarios": "segunda a sábado 7h · quarta 19h",
        "busca": "Paróquia Rainha da Paz, AOS 3/8 Área Especial, Octogonal, Brasília",
        "fonte": "https://arqbrasilia.com.br/todas_paroquias/rainha-da-paz/"},
    "saojudas": {
        "nome": "Paróquia São Judas Tadeu", "lugar": "908 Sul, Brasília",
        "horarios": "domingo 12h15 (informado pelo Rafael)",
        "busca": "Paróquia São Judas Tadeu, SGAS 908, Asa Sul, Brasília",
        "fonte": "https://arqbrasilia.com.br/todas_paroquias/"},
    "curadars": {
        "nome": "Paróquia Santo Cura d'Ars", "lugar": "914 Sul, Brasília",
        "horarios": "segunda a sexta 8h, 12h15 e 18h30",
        "busca": "Paróquia Santo Cura d'Ars, SGAS 914, Asa Sul, Brasília",
        "fonte": "https://arqbrasilia.com.br/todas_paroquias/santo-cura-dars-2/"},
    "saude": {
        "nome": "Santuário Nossa Senhora da Saúde", "lugar": "702 Norte, Brasília",
        "horarios": "segunda a sexta 7h15, 12h15 e 18h30",
        "busca": "Santuário Nossa Senhora da Saúde, SGAN 702, Asa Norte, Brasília",
        "fonte": "https://arqbrasilia.com.br/todas_paroquias/nossa-senhora-da-saude/"},
    "santarita": {
        "nome": "Paróquia Santa Rita de Cássia", "lugar": "609 Sul, Brasília",
        "horarios": "dias de semana 12h30 e 18h",
        "busca": "Paróquia Santa Rita de Cássia, SGAS 609, Asa Sul, Brasília",
        "fonte": "https://arqbrasilia.com.br/todas_paroquias/santa-rita-de-cassia/"},
    "apmatriz": {
        "nome": "Matriz Nossa Senhora das Graças", "lugar": "Rua do Moinho, 131, Alto Paraíso",
        "horarios": "quinta 19h · domingo 7h30 e 19h · confissão terça, quinta e domingo 18h",
        "busca": "Paróquia Nossa Senhora das Graças, Rua do Moinho 131, Alto Paraíso de Goiás",
        "fonte": "https://www.pnsdasgracas.com.br/secretaria/"},
    "apsebastiao": {
        "nome": "Capela São Sebastião e São Francisco", "lugar": "Alto Paraíso",
        "horarios": "terça 19h",
        "busca": "Capela São Sebastião, Alto Paraíso de Goiás",
        "fonte": "https://www.pnsdasgracas.com.br/"},
    "apsaojose": {
        "nome": "Centro Catequético São José Operário", "lugar": "Cidade Alta, Alto Paraíso",
        "horarios": "quarta 19h",
        "busca": "Centro Catequético São José, Alto Paraíso de Goiás",
        "fonte": "https://www.pnsdasgracas.com.br/comunidades/"},
    "saojorgecap": {
        "nome": "Capela São Jorge", "lugar": "Vila de São Jorge",
        "horarios": "sábado 19h30 · hora santa quinta 19h30",
        "busca": "Capela São Jorge, Rua São Jorge, São Jorge, Alto Paraíso de Goiás",
        "fonte": "https://www.pnsdasgracas.com.br/comunidades/"},
    "colinas": {
        "nome": "Paróquia Sagrado Coração de Jesus", "lugar": "Colinas do Sul",
        "horarios": "terça a sexta 7h · quinta 19h · domingo 8h30 e 19h (app Horários de Missa, "
                    "confirmado em 21/06/2025)",
        "busca": "Paróquia Sagrado Coração de Jesus, Rua Anhanguera 6, Colinas do Sul, GO",
        "fonte": "https://www.horariodemissa.com.br/"},
    "visitation": {
        "nome": "Church of the Visitation", "lugar": "Westchester, Los Angeles",
        "horarios": "segunda a sexta 8h · sábado 17h · domingo 8h, 9h30 e 11h",
        "busca": "Church of the Visitation, 6561 W 88th St, Los Angeles",
        "fonte": "https://www.visitationchurch-la.com/"},
    "anastasia": {
        "nome": "St. Anastasia", "lugar": "Westchester, Los Angeles",
        "horarios": "segunda, quarta e sexta 8h · terça e quinta 6h30",
        "busca": "St. Anastasia Catholic Church, 7390 W Manchester Ave, Los Angeles, CA",
        "fonte": "https://www.st-anastasia.org/mass-schedule"},
    "sancarlos": {
        "nome": "San Carlos Cathedral (Royal Presidio Chapel)", "lugar": "Monterey",
        "horarios": "segunda a sexta 7h30 e 12h (exceto feriados) · sábado 16h · "
                    "domingo 7h30, 9h, 10h30, 12h em espanhol e 17h30",
        "busca": "San Carlos Cathedral, 500 Church St, Monterey, CA",
        "fonte": "https://sancarloscathedral.org/mass-schedule/"},
    "angela": {
        "nome": "St. Angela Merici", "lugar": "Pacific Grove",
        "horarios": "terça a sexta 8h30 · sábado 17h · domingo 8h, 10h e 12h",
        "busca": "St. Angela Merici Catholic Church, Pacific Grove, CA",
        "fonte": "https://stangelamericipacificgrove.org/mass-times"},
    "carmel": {
        "nome": "Carmel Mission Basilica", "lugar": "Carmel-by-the-Sea",
        "horarios": "quarta a sexta 12h · sábado 17h30 · domingo 9h e 11h",
        "busca": "Carmel Mission Basilica, 3080 Rio Rd, Carmel, CA",
        "fonte": "https://carmelmission.org/mass-and-events/"},
    "olacatedral": {
        "nome": "Cathedral of Our Lady of the Angels", "lugar": "Downtown Los Angeles",
        "horarios": "segunda a sexta 7h e 12h10 · domingo 8h, 10h e 12h30 em espanhol",
        "busca": "Cathedral of Our Lady of the Angels, 555 W Temple St, Los Angeles",
        "fonte": "https://olacathedral.org/mass-schedule"},
    "oldmissionsb": {
        "nome": "Old Mission Santa Barbara", "lugar": "Santa Barbara",
        "horarios": "dias de semana 8h · 24/12/2026: 8h, 16h (ao ar livre) e 22h",
        "busca": "Old Mission Santa Barbara, 2201 Laguna St, Santa Barbara, CA",
        "fonte": "https://www.saintbarbaraparish.org/events"},
    "santaines": {
        "nome": "Old Mission Santa Inés", "lugar": "Solvang",
        "horarios": "segunda a sábado 8h (boletim de 13/12/2026) · sábado 17h e 19h (espanhol) · dias santos 8h e 12h",
        "busca": "Old Mission Santa Ines, 1760 Mission Dr, Solvang, CA",
        "fonte": "https://missionsantaines.org/bulletins"},
    "stpatrickag": {
        "nome": "St. Patrick", "lugar": "Arroyo Grande",
        "horarios": "terça 17h30 (diretório, não confirmado)",
        "busca": "St. Patrick Catholic Church, 501 Fair Oaks Ave, Arroyo Grande, CA",
        "fonte": "https://masstime.us/st-patrick-catholic-church-arroyo-grande-california/"},
    "strosepaso": {
        "nome": "St. Rose of Lima", "lugar": "Paso Robles",
        "horarios": "segunda a sexta 8h30 · terça 19h em espanhol",
        "busca": "St. Rose of Lima Catholic Church, 820 Creston Rd, Paso Robles, CA",
        "fonte": "https://www.saintrosechurch.org/im-new-here"},
    "monica": {
        "nome": "St. Monica", "lugar": "Santa Monica",
        "horarios": "segunda a sexta 7h e 12h10 · em feriado, uma missa só, às 9h30",
        "busca": "St. Monica Catholic Community, 725 California Ave, Santa Monica",
        "fonte": "https://stmonica.net/"},
    "augustine": {
        "nome": "St. Augustine by-the-Sea", "lugar": "Waikiki",
        "horarios": "terça a sábado 7h (segunda é só culto de comunhão) · sábado 17h · "
                    "domingo 6h, 8h, 10h e 17h · Natal 2026: dia 24 às 17h e 19h, dia 25 às 6h, 8h, "
                    "10h e 17h · 1º de janeiro às 8h",
        "busca": "St. Augustine by-the-Sea, 130 Ohua Ave, Honolulu",
        "fonte": "https://staugustinebythesea.com/"},
    "catedralhnl": {
        "nome": "Cathedral Basilica of Our Lady of Peace",
        "lugar": "Kamiano Center, 1159 Fort Street Mall, Downtown Honolulu",
        "horarios": "segunda a sexta 6h30 e 12h · sábado 7h, 12h e 17h · "
                    "domingo 8h, 10h, 12h e 17h (missas no Kamiano Center, ao lado da catedral)",
        "busca": "Kamiano Center, 1159 Fort Street Mall, Honolulu",
        "fonte": "https://honolulucathedral.org/mass-schedule/"},
    "theresa": {
        "nome": "Co-Cathedral of St. Theresa", "lugar": "Honolulu",
        "horarios": "segunda a quinta 6h30 · sexta e sábado 8h · sábado 17h · "
                    "domingo 6h15, 8h, 10h30 e 18h",
        "busca": "Co-Cathedral of Saint Theresa, 712 N School St, Honolulu",
        "fonte": "https://www.catholichawaii.org/parish-listing/co-cathedral-of-saint-theresa/?viewFull=true"},
    "peterpaul": {
        "nome": "Sts. Peter & Paul", "lugar": "Kaheka St, Honolulu, 1,9 km do Ambassador",
        "horarios": "segunda a sexta 7h e 12h · sábado 17h · domingo 7h, 9h, 11h e 18h",
        "busca": "Sts. Peter and Paul Catholic Church, 800 Kaheka St, Honolulu",
        "fonte": "app Horário de Missa, 01/12/2026"},
    "sacredhnl": {
        "nome": "Sacred Heart", "lugar": "Wilder Ave, Honolulu, 2,5 km do Ambassador",
        "horarios": "segunda a sexta 6h30 · sábado 6h30 e 17h · domingo 7h, 9h, 11h e 17h",
        "busca": "Sacred Heart Catholic Church, 1701 Wilder Ave, Honolulu",
        "fonte": "app Horário de Missa, 01/12/2026"},
    "maliapuka": {
        "nome": "Malia Puka o Kalani", "lugar": "Desha Ave, Hilo, 4,5 km do hotel",
        "horarios": "terça a sexta 17h15 · sábado 17h15 e domingo 9h, com música havaiana",
        "busca": "Malia Puka o Kalani Church, 326 Desha Ave, Hilo",
        "fonte": "app Horário de Missa, 01/12/2026"},
    "johnbaptist": {
        "nome": "St. John the Baptist", "lugar": "Kealakekua, 17 km ao sul de Kailua-Kona",
        "horarios": "sábado 18h · domingo 10h",
        "busca": "St. John the Baptist Catholic Mission, 81-6402 Mamalahoa Hwy, Kealakekua",
        "fonte": "app Horário de Missa, 01/12/2026"},
    "joseph": {
        "nome": "St. Joseph", "lugar": "Hilo",
        "horarios": "segunda a sexta 6h e 12h15 · sábado 7h e 17h · domingo 7h, 9h, 11h45 e 18h · "
                    "feriado legal, uma missa só, às 7h",
        "busca": "St. Joseph Catholic Church, 43 Kapiolani St, Hilo",
        "fonte": "https://stjoehilo.com/"},
    "michael": {
        "nome": "St. Michael the Archangel", "lugar": "Aliʻi Drive, Kailua-Kona",
        "horarios": "segunda a sábado 7h, segundo o informativo de dez/2026 da paróquia (o app "
                    "Horário de Missa não mostrava a de sábado de manhã) · sábado 16h · domingo "
                    "7h, 9h, 12h em espanhol e 16h",
        "busca": "St. Michael the Archangel Church, 75-5769 Alii Dr, Kailua-Kona",
        "fonte": "https://saintmichaelparishkona.org/our-parish/mass-times-and-locations/"},
    "immaculate": {
        "nome": "Immaculate Conception", "lugar": "Holualoa, 20 min do Outrigger",
        "horarios": "segunda, terça, quinta e sexta 17h · quarta 18h em espanhol (igreja da "
                    "paróquia St. Michael)",
        "busca": "Immaculate Conception Church, 76-5960 Mamalahoa Hwy, Holualoa, HI",
        "fonte": "https://saintmichaelparishkona.org/our-parish/mass-times-and-locations/"},
    "rose": {
        "nome": "St. Rose of Lima", "lugar": "Paso Robles, na US 101",
        "horarios": "segunda a sexta 8h30 · sábado 8h e 17h · domingo 8h e 10h, e 13h e 18h em espanhol",
        "busca": "St. Rose of Lima Catholic Church, Paso Robles, CA",
        "fonte": "http://saintrosechurch.org/"},
    "sorrows": {
        "nome": "Our Lady of Sorrows", "lugar": "Santa Barbara",
        "horarios": "dias de semana 12h10, segundo o MassTimes (o site da paróquia bloqueia leitura)",
        "busca": "Our Lady of Sorrows Catholic Church, Santa Barbara, CA",
        "fonte": "https://masstimes.org/"},
    "usc": {
        "nome": "Our Savior e USC Caruso Catholic Center", "lugar": "University Park, Los Angeles",
        "horarios": "semestre de outono: segunda a sexta 21h · sábado 9h · domingo 10h, 17h e 20h",
        "busca": "USC Caruso Catholic Center, 844 W 32nd St, Los Angeles",
        "fonte": "https://www.catholictrojan.org/mass"},
    "santuariopty": {
        "nome": "Santuario Nacional del Corazón de María", "lugar": "Ciudad de Panamá",
        "horarios": "segunda a sexta 6h30, 8h30 e 17h30 (quinta 17h15), e 7h30 às segundas na cripta · "
                    "sábado 6h30, 8h30, 16h e 18h · domingo 6h30, 8h30, 10h30, 12h30, 16h, 18h e 20h",
        "busca": "Santuario Nacional del Corazón de María, Ciudad de Panamá",
        "fonte": "https://santuarionacional.net/sacramentos/"},
    "stjosephhou": {
        "nome": "St. Joseph Catholic Church", "lugar": "Houston",
        "horarios": "segunda, quarta e sexta 12h10 · terça 17h45 · quinta 7h · quarta e quinta 18h30 "
                    "em espanhol · sábado 17h · domingo 10h15 e 18h30",
        "busca": "St. Joseph Catholic Church, 1505 Kane St, Houston, TX",
        "fonte": "http://www.saintjoseph.org/en"},
    "stjameshou": {
        "nome": "St. James the Apostle", "lugar": "Spring, perto do aeroporto IAH",
        "horarios": "terça a sexta 8h · sábado 17h · domingo 7h30, 9h, 11h e 13h em espanhol",
        "busca": "St. James the Apostle Catholic Church, Spring, TX",
        "fonte": "http://www.stjta.org/"},
    "nazarebsb": {
        "nome": "Paróquia Nossa Senhora de Nazaré", "lugar": "Lago Sul, QI 01, Brasília",
        "horarios": "terça a quinta 19h30 · sábado 18h30 · domingo 9h30 e 19h30",
        "busca": "Paróquia Nossa Senhora de Nazaré, SHIS QI 01, Lago Sul, Brasília",
        "fonte": "https://arqbrasilia.com.br/todas_paroquias/nossa-senhora-de-nazare-lago-sul/"},
    "domboscobsb": {
        "nome": "Santuário São João Bosco", "lugar": "Asa Sul, Brasília",
        "horarios": "segunda a sexta 7h e 18h30 · sábado 12h e 18h · domingo 8h, 11h, 18h e 19h30",
        "busca": "Santuário Dom Bosco, Brasília",
        "fonte": "https://www.salesianos.br/institucional/santuario-sao-joao-bosco-horario-das-missas"},
    "catedralbsb": {
        "nome": "Catedral Metropolitana Nossa Senhora Aparecida", "lugar": "Esplanada, Brasília",
        "horarios": "terça a sexta 12h15 · sábado 17h · domingo 8h, 10h30 e 18h",
        "busca": "Catedral Metropolitana de Brasília",
        "fonte": "https://catedral.org.br/veja-as-orientacoes-para-participar-da-santa-missa-na-catedral.html"},
    "stgregoryhou": {
        "nome": "St. Gregory the Great", "lugar": "Houston, 20 km do aeroporto IAH",
        "horarios": "quarta a sexta 7h e terça 18h, segundo o MassTimes e o CatholicMassTime "
                    "(o site da paróquia bloqueia leitura)",
        "busca": "St. Gregory the Great Catholic Church, 10500 Nold Rd, Houston, TX",
        "fonte": "https://masstimes.org/"},
    "benedict": {
        "nome": "St. Benedict's Painted Church", "lugar": "Hōnaunau, South Kona",
        "horarios": "terça a sexta 7h · sábado 16h · domingo 8h · dias de preceito 7h",
        "busca": "St. Benedict's Painted Church, Captain Cook, HI",
        "fonte": "https://www.catholichawaii.org/parish-listing/saint-benedict/?viewFull=true"},
}

# rec: a que encaixa melhor no dia. alts: as outras possiveis. sem: quando
# nenhuma cabe, e por que. confirmar: horario de 2025 ou nao publicado.
MISSAS = [
    {"dia": "2026-12-12", "regiao": "go", "liturgia": "Nossa Senhora de Guadalupe",
     "sem": "A missa do dia é a do casamento."},
    {"dia": "2026-12-13", "regiao": "go", "liturgia": "3º Domingo do Advento", "preceito": True,
     "rec": {"hora": "12h15", "igreja": "saojudas", "dist": "908 Sul",
             "porque": "Depois do check-out do Royal Tulip, que é até 12h."},
     "alts": [{"hora": "18h", "igreja": "catedralbsb", "nota": ""},
              {"hora": "8h, 11h, 18h ou 19h30", "igreja": "domboscobsb", "nota": ""},
              {"hora": "9h30 ou 19h30", "igreja": "nazarebsb", "nota": ""}]},
    {"dia": "2026-12-14", "regiao": "go", "liturgia": "São João da Cruz",
     "rec": {"hora": "7h", "igreja": "rainhapaz", "dist": "na Octogonal, ao lado do Sudoeste",
             "porque": "Bem cedo e perto de casa: missa, café e estrada para a Chapada. Segunda "
                       "não tem missa em Alto Paraíso nem em São Jorge."},
     "alts": [{"hora": "7h15", "igreja": "saude", "nota": ""},
              {"hora": "8h", "igreja": "curadars", "nota": ""}]},
    {"dia": "2026-12-15", "regiao": "go", "liturgia": "Advento",
     "rec": {"hora": "19h", "igreja": "apsebastiao", "dist": "em Alto Paraíso, 37 km da casa",
             "porque": "A missa de terça da paróquia de Alto Paraíso, depois do dia de passeio. "
                       "Confissão às 18h, na matriz."},
     "alts": [{"hora": "7h", "igreja": "colinas", "nota": "Do lado de São Jorge, mais longe."}]},
    {"dia": "2026-12-16", "regiao": "go", "liturgia": "Advento",
     "rec": {"hora": "19h", "igreja": "apsaojose", "dist": "na Cidade Alta, Alto Paraíso, 37 km da casa",
             "porque": "A missa de quarta da paróquia."},
     "alts": [{"hora": "7h", "igreja": "colinas", "nota": ""}]},
    {"dia": "2026-12-17", "regiao": "go", "liturgia": "Advento",
     "rec": {"hora": "18h30", "igreja": "curadars", "dist": "914 Sul",
             "porque": "No fim do dia, na chegada da Chapada."},
     "alts": [{"hora": "18h30", "igreja": "saude", "nota": ""},
              {"hora": "18h", "igreja": "santarita", "nota": ""},
              {"hora": "18h30", "igreja": "domboscobsb", "nota": "A mais tarde da lista fora "
                                                               "das paróquias preferidas."}]},
    {"dia": "2026-12-20", "regiao": "go", "liturgia": "4º Domingo do Advento", "preceito": True,
     "rec": {"hora": "12h15", "igreja": "saojudas", "dist": "908 Sul",
             "porque": "Escolha do Rafael (20/12/2026): missa ao meio-dia, tarde livre para as malas "
                       "e aeroporto às 22h."},
     "alts": [{"hora": "18h ou 19h30", "igreja": "domboscobsb", "nota": "No caminho do aeroporto."},
              {"hora": "18h", "igreja": "catedralbsb", "nota": ""}]},
    {"dia": "2026-12-21", "regiao": "ca", "liturgia": "Advento",
     "rec": {"hora": "21h", "igreja": "usc", "dist": "20 km do Holiday Inn LAX",
             "porque": "Pouso às 18h10: dá para deixar as malas no hotel, jantar e ir de Uber. "
                       "O site da paróquia publica missa de segunda a sexta às 21h, mas como "
                       "horário do semestre de outono e sem aviso para as férias da USC: "
                       "confirmar por e-mail (info@catholictrojan.org) ou pelo (213) 516-3959."},
     "confirmar": True},
    {"dia": "2026-12-22", "regiao": "ca", "liturgia": "Advento",
     "rec": {"hora": "17h30", "igreja": "stpatrickag", "dist": "Arroyo Grande, 5 min de Pismo",
             "porque": "Escolha do Rafael (22/12/2026): sair de Los Angeles de manhã e assistir "
                       "à missa no caminho. Terça às 17h30 só em diretório: ligar antes, (805) 489-2680."},
     "alts": [{"hora": "19h", "igreja": "strosepaso", "nota": "Em espanhol, confirmada no site "
               "oficial, mas a chegada passaria das 21h."},
              {"hora": "12h10", "igreja": "monica", "nota": "Confirmada, mas obriga a sair de "
               "Los Angeles depois do meio-dia."}],
     "descartadas": "Old Mission Santa Barbara só celebra às 8h; Our Lady of Sorrows, em Santa "
                    "Barbara, tem terça só às 18h; Old Mission San Luis Obispo às 12h10 não dá "
                    "tempo de chegar."},
    {"dia": "2026-12-23", "regiao": "ca", "liturgia": "Advento",
     "rec": {"hora": "7h30", "igreja": "sancarlos", "dist": "5 km da Gosby House Inn",
             "porque": "Igreja fundada por São Junípero Serra em 1770. Dá tempo de voltar para o "
                       "café da pousada e sair às 9h30 para as borboletas."},
     "alts": [{"hora": "8h30", "igreja": "angela",
               "nota": "A 1 km, dá para ir a pé; atrasa a manhã em meia hora."},
              {"hora": "12h", "igreja": "carmel",
               "nota": "Onde está sepultado São Junípero Serra. Obriga a refazer a tarde; "
                       "melhor visitar a basílica 20 minutos a caminho de Point Lobos, que "
                       "fica colada na SR 1."}]},
    {"dia": "2026-12-24", "regiao": "ca", "liturgia": "Véspera de Natal",
     "rec": {"hora": "8h", "igreja": "oldmissionsb", "dist": "1,5 km da 101, em Santa Barbara",
             "porque": "Publicada no calendário da paróquia para 24/12/2026, na igreja da missão. "
                       "Saída às 3h15 de Pacific Grove, chegada às 7h35, Taco Bell depois da missa "
                       "e o carro de volta por volta de 11h40. É missa do Advento; a de Natal é a "
                       "Missa do Galo em Honolulu."},
     "alts": [{"hora": "8h", "igreja": "santaines",
               "nota": "Em Solvang, com saída às 4h. Não confirmada para 24/12: e-mail enviado "
                       "em 16/12/2026, sem resposta."}],
     "descartadas": "San Roque, em Santa Barbara, avisou por e-mail que não tem missa de manhã em "
                    "24/12. St. Rose of Lima, em Paso Robles, às 8h30, e San Carlos, em Monterey, às "
                    "7h30: com qualquer uma das duas a devolução do carro passaria das 14h. A Old "
                    "Mission de San Luis Obispo e a St. Patrick de Arroyo Grande têm missa às 7h "
                    "só segundo listas de terceiros, sem confirmação no site das paróquias. O LAX "
                    "não tem capela."},
    {"dia": "2027-01-05", "regiao": "ca", "liturgia": "São João Neumann",
     "rec": {"hora": "12h10", "igreja": "monica", "dist": "15 min de aplicativo, desde Venice",
             "porque": "Missa ao meio-dia em St. Monica, entre o Getty Center (20 min) e o "
                       "almoço no Gjelina, às 13h15."},
     "alts": [{"hora": "7h", "igreja": "monica",
               "nota": "Antes do café no Gjusta, se acordarem cedo."},
              {"hora": "8h", "igreja": "visitation",
               "nota": "Perto do hotel, antes de sair para Venice."}]},
    {"dia": "2027-01-06", "regiao": "ca", "liturgia": "Tempo do Natal", "confirmar": True,
     "rec": {"hora": "7h", "igreja": "stgregoryhou", "dist": "20 km do aeroporto IAH",
             "porque": "Pouso em Houston às 6h16 (UA 491, horário novo) e embarque para o Panamá "
                       "às 9h34. Aplicativo às 6h35, chegada por volta de 7h05 com a missa "
                       "começada, volta ao aeroporto por volta de 8h05 para passar de novo pela "
                       "segurança. É a única missa possível no dia: no "
                       "Panamá a escala é de 1h42 e a chegada a Brasília já é 07/01."},
     "aviso": "Com o pouso às 6h16 a missa das 7h fica no limite: só sair do aeroporto se o voo "
              "pousar no horário. Confirmar em dezembro se há missa mais tarde perto do IAH. Jejum "
              "eucarístico: o lanche de bordo só até 6h15."},
    {"dia": "2026-12-24", "regiao": "oahu", "liturgia": "Noite de Natal", "confirmar": True,
     "rec": {"hora": "0h (cânticos às 23h30)", "igreja": "catedralhnl", "dist": "5 km do hotel, de táxi",
             "porque": "A Missa do Galo: pouso às 19h22, check-in, jantar e catedral. As missas "
                       "são no Kamiano Center, 1159 Fort Street Mall, ao lado da catedral."},
     "aviso": "Horário de 2025 (cânticos às 23h30 e missa à meia-noite, Fort Street Mall). Em "
              "15/12/2026 o site, o boletim de 13/12 e o Instagram da catedral ainda não traziam "
              "o horário de Natal; conferir no boletim de 20/12 ou pelo (808) 536-7036. Se não "
              "houver missa à meia-noite, o preceito fica com a das 10h do dia 25.",
     "alts": [{"hora": "17h ou 19h", "igreja": "augustine",
               "nota": "Horários publicados no site da paróquia para 24/12/2026. Não cabem: o "
                       "pouso é às 19h22."}]},
    {"dia": "2026-12-25", "regiao": "oahu", "liturgia": "Natal do Senhor", "preceito": True,
     "rec": {"hora": "10h", "igreja": "augustine", "dist": "2 km a pé do The Ambassador",
             "porque": "Fica no caminho do Kapiʻolani Park, que já é o plano do dia de Natal."},
     "alts": [{"hora": "6h, 8h ou 17h", "igreja": "augustine",
               "nota": "Publicados no site da paróquia para 25/12/2026, junto com a das 10h."}]},
    {"dia": "2026-12-26", "regiao": "oahu", "liturgia": "Santo Estêvão",
     "rec": {"hora": "7h", "igreja": "augustine", "dist": "2 km a pé",
             "porque": "Antes do Diamond Head (entrada das 8h às 9h): missa às 7h, açaí no "
                       "Sunrise Shack, ao lado da igreja, e trilha às 8h20."},
     "alts": [{"hora": "17h", "igreja": "augustine",
               "nota": "Vigília da Sagrada Família, na volta de Pearl Harbor, sem folga: o USS "
                       "Arizona termina por volta das 16h15."}]},
    {"dia": "2026-12-27", "regiao": "oahu", "liturgia": "Sagrada Família", "preceito": True,
     "rec": {"hora": "8h", "igreja": "augustine", "dist": "2 km a pé",
             "porque": "Missa do domingo, antes de pegar o carro às 10h na Ala Moana Blvd."},
     "alts": [{"hora": "6h", "igreja": "augustine", "nota": "Se preferirem começar mais cedo."}]},
    {"dia": "2026-12-28", "regiao": "oahu", "liturgia": "Santos Inocentes",
     "rec": {"hora": "7h", "igreja": "peterpaul", "dist": "1,9 km do hotel, 7 min de carro",
             "porque": "St. Augustine não tem missa às segundas. Sts. Peter & Paul é a mais perto do "
                       "hotel: termina por volta de 7h35, com café no Eggs 'n Things e o carro "
                       "devolvido antes das 10h. Em Hilo não há missa à tarde."},
     "alts": [{"hora": "6h30", "igreja": "theresa",
               "nota": "Mais perto da H-1, também no caminho do aeroporto."},
              {"hora": "6h30", "igreja": "sacredhnl",
               "nota": "A 2,5 km do hotel, mais perto que a catedral."},
              {"hora": "6h30", "igreja": "catedralhnl",
               "nota": "A 5 km, no caminho do aeroporto; onde São Damião de Molokai foi ordenado."}]},

    {"dia": "2026-12-29", "regiao": "bi", "liturgia": "Oitava do Natal",
     "rec": {"hora": "17h15", "igreja": "maliapuka", "dist": "4,5 km do Hilo Hawaiian Hotel",
             "porque": "Escolha de vocês para hoje. Horário do app; a página da diocese só lista sábado "
                       "e domingo, então vale ligar antes: (808) 935-9338."}},
    {"dia": "2026-12-30", "regiao": "bi", "liturgia": "Oitava do Natal",
     "rec": {"hora": "12h15", "igreja": "joseph", "dist": "3 km",
             "porque": "Missa do meio-dia para a Ana Cecília dormir mais. A manhã fica com Rainbow "
                       "Falls, Akaka Falls e o jardim; Waipiʻo e o Mauna Kea vêm depois da missa."},
     "alts": [{"hora": "6h", "igreja": "joseph", "nota": "A opção anterior, antes do café."}]},
    {"dia": "2026-12-31", "regiao": "bi", "liturgia": "Oitava do Natal",
     "rec": {"hora": "6h", "igreja": "joseph", "dist": "3 km",
             "porque": "Antes do café, do Suisan às 9h e da saída para Kona pelo parque dos vulcões."}},
    {"dia": "2027-01-01", "regiao": "bi", "liturgia": "Santa Maria, Mãe de Deus",
     "confirmar": True,
     "rec": {"hora": "17h", "igreja": "immaculate", "dist": "20 min do Outrigger, na encosta",
             "porque": "À tarde, como vocês preferem: é a missa regular de sexta da paróquia St. "
                       "Michael, celebrada em Holualoa. A paróquia não publicou horário de 1º de "
                       "janeiro: confirmar na véspera pelo (808) 326-7771. Na Diocese de Honolulu "
                       "o dia 1º não é de preceito (só 8 e 25 de dezembro), então pode valer o "
                       "horário comum ou um horário especial."},
     "alts": [{"hora": "7h", "igreja": "michael",
               "nota": "Horário regular de segunda a sábado. Plano B se a das 17h não acontecer."},
              {"hora": "7h", "igreja": "benedict",
               "nota": "Horário regular de terça a sexta, com vista para a Kealakekua Bay."}]},
    {"dia": "2027-01-02", "regiao": "bi", "liturgia": "São Basílio e São Gregório",
     "rec": {"hora": "16h", "igreja": "michael", "dist": "12 km pela Aliʻi Drive",
             "porque": "É a vigília da Epifania, às 16h. A manhã fica livre para a "
                       "praia."},
     "alts": [{"hora": "18h", "igreja": "johnbaptist",
               "nota": "Em Kealakekua, perto da Kealakekua Bay."}],
     "descartadas": "A das 7h na St. Michael, que só existe de segunda a sexta."},
    {"dia": "2027-01-03", "regiao": "bi", "liturgia": "Epifania do Senhor", "preceito": True,
     "rec": {"hora": "16h", "igreja": "michael", "dist": "12 km",
             "porque": "Praia de manhã, com luz melhor e mar mais calmo. A missa é no centro "
                       "histórico de Kailua-Kona, onde o roteiro já fecha o dia, com o pôr do sol "
                       "e o jantar na Aliʻi Drive em seguida."},
     "alts": [{"hora": "7h ou 9h", "igreja": "michael", "nota": "Antes de ir para a praia."}]},
    {"dia": "2027-01-04", "regiao": "bi", "liturgia": "Santa Isabel Ana Seton",
     "rec": {"hora": "7h", "igreja": "michael", "dist": "12 km",
             "porque": "Café depois e a manhã livre até entregar o carro às 14h no aeroporto de Kona."}},
]


# ---------------------------------------------------------------- rotas
# Paradas na ORDEM em que voces passam, com coordenadas conferidas no
# OpenStreetMap em 13/09/2026 (o Hōlei Sea Arch estava 4 km fora no chute).
# "trajeto": True = dia de estrada do roteiro, desenhado em todo mapa de aviso
# daquela regiao. As outras sao os recortes que as decisoes usam.
_GOSBY = (36.6216, -121.9196, "Gosby House Inn")
# lado leste, onde ficam as locadoras; o centro do aeroporto fazia a rota contornar a pista
_LAX = (33.9491, -118.3868, "LAX")
# Ponto de passagem SEM nome (nao vira marcador): prende a rota na US 101 pela
# orla. Livre, o roteador corta Santa Barbara-Buellton pela CA 154 (San Marcos
# Pass), 22 km mais curta e por dentro da serra, que nao e o que o roteiro quer.
_ORLA_101 = (34.4630, -120.0710, None)
_HILO = (19.7281, -155.0667, "Hilo Hawaiian Hotel")
ROTAS = {
    "ida_2212": {
        "dia": "2026-12-22", "regiao": "ca", "trajeto": True,
        "titulo": "LAX até Pacific Grove",
        "resumo": "US 101 até Santa Barbara, pela orla até Gaviota, Solvang, Pismo e pelo interior até Salinas",
        "paradas": [_LAX, (34.4383, -119.7139, "Old Mission Santa Barbara"),
                    (34.4100, -119.6858, "Santa Barbara"), _ORLA_101,
                    (34.5958, -120.1376, "Solvang"), (35.1406, -120.6413, "Pismo Beach"),
                    (35.1236, -120.5880, "St. Patrick, Arroyo Grande"), _GOSBY],
        "passagens": [(35.6266, -120.6910, "Paso Robles"), (36.6777, -121.6555, "Salinas")]},
    "peninsula_2312": {
        "dia": "2026-12-23", "regiao": "ca", "trajeto": True,
        "titulo": "17-Mile Drive, Bixby Bridge e Carmel",
        "resumo": "17-Mile Drive, SR 1 até Bixby Bridge, Point Lobos e Carmel-by-the-Sea",
        "paradas": [_GOSBY, (36.5687, -121.9652, "Lone Cypress"),
                    (36.3716, -121.9019, "Bixby Bridge"), (36.5147, -121.9428, "Point Lobos"),
                    (36.5552, -121.9233, "Carmel-by-the-Sea"), _GOSBY],
        "passagens": []},
    "volta_2412": {
        "dia": "2026-12-24", "regiao": "ca", "trajeto": True,
        "titulo": "Pacific Grove até LAX",
        "resumo": "US 101 do começo ao fim, San Fernando Valley e I-405 até o LAX",
        # ponto na propria US 101: o centro de Salinas desviava a rota e dava 564 km
        "paradas": [_GOSBY, (36.6400, -121.6230, "Salinas"), _ORLA_101, (34.4381, -119.7137, "Old Mission Santa Barbara"), _LAX],
        "passagens": [(35.6266, -120.6910, "Paso Robles"), (34.6136, -120.1929, "Buellton"),
                      (34.2805, -119.2945, "Ventura")]},
    "oahu_2712": {
        "dia": "2026-12-27", "regiao": "oahu", "trajeto": True,
        "titulo": "A volta de Oʻahu",
        "resumo": "SR 72 pela costa leste, SR 83 pela Windward Coast e North Shore, H-2 e H-1 na volta",
        "paradas": [(21.2855, -157.8375, "Alamo, Ala Moana Blvd"), (21.2810, -157.6650, "Lānaʻi Lookout"),
                    (21.2830, -157.6730, "Hālona Blowhole"),
                    (21.3110, -157.6490, "Makapuʻu Point"), (21.3925, -157.7150, "Lanikai"),
                    (21.5130, -157.8367, "Kualoa Regional Park"), (21.7050, -157.9960, "Kuilima Cove"),
                    (21.6708, -158.0457, "Sunset Beach"),
                    (21.6414, -158.0668, "Waimea Bay"), (21.5936, -158.1045, "Haleʻiwa"),
                    (21.2842, -157.8323, "The Ambassador Hotel Waikiki")]},
    "snorkel_2912": {
        "dia": "2026-12-29", "regiao": "bi", "trajeto": True,
        "titulo": "Snorkel em Hilo",
        "resumo": "Rainbow Falls, Carlsmith Beach Park, Suisan e Richardson Ocean Park, todos a 10 minutos do hotel",
        "paradas": [_HILO, (19.7192, -155.1084, "Rainbow Falls"), (19.7335, -155.0277, "Carlsmith Beach Park"),
                    (19.7253, -155.0807, "Suisan Fish Market"), (19.7356, -155.0134, "Richardson Ocean Park"), _HILO]},
    "hamakua_3012": {
        "dia": "2026-12-30", "regiao": "bi", "trajeto": True,
        "titulo": "Hamakua Coast e Mauna Kea Summit",
        "resumo": "SR 19 pela Hamakua Coast, missa em Hilo, Waipiʻo, Waimea sem parada, HI 190, Saddle Road (HI 200) e Mauna Kea Access Road",
        "paradas": [_HILO, (19.8547, -155.1536, "Akaka Falls State Park"),
                    (20.1180, -155.5844, "Waipiʻo Valley Lookout"), (20.0230, -155.6718, "Waimea"),
                    (19.7607, -155.4563, "Mauna Kea VIS"), (19.8207, -155.4681, "Mauna Kea Summit"), _HILO]},
    "sul_3112": {
        "dia": "2026-12-31", "regiao": "bi", "trajeto": True,
        "titulo": "Hilo até Kona pelo parque dos vulcões",
        "resumo": "SR 11 até o parque, Crater Rim, Nāhuku e Chain of Craters, depois o sul da ilha até Kona",
        "paradas": [_HILO, (19.4296, -155.2571, "Kīlauea Visitor Center"), (19.4145, -155.2373, "Nāhuku"),
                    (19.2958, -155.0957, "Hōlei Sea Arch"), (19.1361, -155.5046, "Punaluʻu Black Sand Beach"),
                    (19.5584, -155.9647, "Outrigger Kona Resort")]},
    # recortes das decisoes
    "bixby": {
        "dia": "2026-12-23", "regiao": "ca", "titulo": "Carmel-by-the-Sea até Bixby Bridge",
        "resumo": "SR 1 sul, passando por Point Lobos e Rocky Creek",
        "paradas": [(36.5552, -121.9233, "Carmel-by-the-Sea"), (36.5147, -121.9428, "Point Lobos"),
                    (36.3716, -121.9019, "Bixby Bridge")]},
    "mk_subida": {
        "dia": "2026-12-30", "regiao": "bi", "titulo": "Hilo até Mauna Kea Summit",
        "resumo": "Saddle Road (SR 200), Mauna Kea VIS e os 13 km da Mauna Kea Access Road",
        "paradas": [_HILO, (19.7607, -155.4563, "Mauna Kea VIS"), (19.8207, -155.4681, "Mauna Kea Summit")]},
    "kilauea_noite": {
        "dia": "2026-12-29", "regiao": "bi", "titulo": "Hilo até Kīlauea Caldera",
        "resumo": "SR 11, 45 minutos por trecho",
        "paradas": [_HILO, (19.4296, -155.2571, "Kīlauea Visitor Center")]},
    "northshore": {
        "dia": "2026-12-27", "regiao": "oahu", "titulo": "Haleʻiwa até Sunset Beach",
        "resumo": "Kamehameha Hwy (SR 83) pelo North Shore",
        "paradas": [(21.5936, -158.1045, "Haleʻiwa"), (21.6414, -158.0668, "Waimea Bay"),
                    (21.6708, -158.0457, "Sunset Beach")]},
}
ROTA_DO_DIA = {r["dia"]: rid for rid, r in ROTAS.items() if r.get("trajeto")}
ROTA_DA_DECISAO = {"mk_cume": "mk_subida", "kilauea": "kilauea_noite",
                   "oahu_sentido": "oahu_2712", "ca_ida": "ida_2212", "ca_volta": "volta_2412",
                   "bixby": "bixby", "northshore": "northshore"}


# Condados e lugares que importam para a rota da California. O boletim da
# Caltrans traz o estado inteiro; sem este filtro a pagina grita por causa de
# Fort Bragg e Point Reyes, a centenas de quilometros do roteiro.
CONDADOS_ROTA = ("monterey", "san luis obispo", "santa barbara", "ventura",
                 "los angeles", "big sur", "carmel", "salinas", "santa cruz",
                 "san benito", "cambria", "morro", "gaviota", "lompoc")

# Para casar os avisos do NWS (que vem por zona) com cada regiao.
ZONAS_NWS = {
    "ca": ("monterey", "santa cruz", "san benito", "san luis obispo", "santa barbara",
           "ventura", "los angeles", "big sur", "salinas", "carmel", "santa lucia",
           "cuyama", "santa ynez", "point conception", "malibu", "catalina"),
    "oahu": ("oahu", "honolulu", "koolau", "waianae", "kauai channel"),
    "bi": ("hawaii", "kona", "hilo", "kohala", "mauna", "volcano", "big island",
           "haleakala", "south point", "puna", "kau"),
}

HORAS_FRESCOR = 0.75       # guarda de frescor: pula a rodada se acabou de publicar
HORAS_RESUMO = 5           # resumo completo no Telegram: no maximo um a cada 5 h
DIAS_GRADE = 7             # colunas da grade windguru


# ---------------------------------------------------------------- rede

def fetch(url, ua=UA, tentativas=3, timeout=45, accept=None):
    cab = {"User-Agent": ua}
    if accept:
        cab["Accept"] = accept
    ultimo = None
    for t in range(1, tentativas + 1):
        try:
            with urlopen(Request(url, headers=cab), timeout=timeout) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            ultimo = e
            if t < tentativas:
                time.sleep(4 * t)
    raise RuntimeError(f"{url}: {ultimo}")


def fetch_json(url, **kw):
    # Resposta cortada no meio (Open-Meteo, 23/11/2026) chega com HTTP 200 e
    # so quebra no json.loads: baixar de novo, em vez de derrubar a rodada.
    for t in range(1, 4):
        texto = fetch(url, **kw)
        try:
            return json.loads(texto)
        except json.JSONDecodeError as e:
            if t == 3:
                raise RuntimeError(f"{url}: JSON invalido em 3 tentativas ({e})") from e
            print(f"aviso: JSON cortado ({len(texto)} bytes, {e}); baixando de novo")
            time.sleep(5 * t)


def _partes_telegram(texto, limite=3500):
    """Corta o texto em pedacos que cabem numa mensagem do Telegram (4096
    caracteres, com folga para titulo e escape), sempre em quebra de linha."""
    partes, atual = [], ""
    for linha in texto.split("\n"):
        linha = linha[:limite]
        if atual and len(atual) + len(linha) + 1 > limite:
            partes.append(atual)
            atual = linha
        else:
            atual = atual + "\n" + linha if atual else linha
    if atual.strip():
        partes.append(atual)
    return partes or [texto[:limite]]


# ---------------------------------------------------------------- previsao

HORARIAS = ("temperature_2m,precipitation,precipitation_probability,snowfall,"
            "wind_speed_10m,wind_gusts_10m,wind_direction_10m,cloud_cover,visibility,"
            "freezing_level_height,relative_humidity_2m")
DIARIAS = ("temperature_2m_max,temperature_2m_min,precipitation_sum,"
           "precipitation_probability_max,wind_gusts_10m_max,sunrise,sunset")


def previsoes_lote(pontos):
    """UMA chamada para todos os pontos. O Open-Meteo aceita lista de
    coordenadas e devolve lista na mesma ordem; a elevacao tambem e por ponto,
    o que importa muito numa ilha vulcanica: sem forcar, o modelo escolhe o
    ponto de grade encosta acima e o Mauna Kea Summit vira uma colina."""
    fusos = {r[0]: r[2] for r in REGIOES}
    out = {}
    for reg, tz in sorted({(p[5], fusos[p[5]]) for p in pontos}):
        grupo = [p for p in pontos if p[5] == reg]
        lats = ",".join(str(p[2]) for p in grupo)
        lons = ",".join(str(p[3]) for p in grupo)
        elev = ",".join(("nan" if p[4] is None else str(p[4])) for p in grupo)
        url = (f"https://api.open-meteo.com/v1/forecast?latitude={lats}&longitude={lons}"
               f"&elevation={elev}&hourly={HORARIAS}&daily={DIARIAS}"
               f"&timezone={quote(tz)}&forecast_days=16&wind_speed_unit=kn")
        # 5 tentativas: em 13/11/2026 o Open-Meteo falhou 3 vezes seguidas e derrubou a rodada
        d = fetch_json(url, timeout=60, tentativas=5)
        blocos = d if isinstance(d, list) else [d]
        if len(blocos) != len(grupo):
            raise RuntimeError(f"{reg}: pedi {len(grupo)} pontos, voltaram {len(blocos)}")
        for p, b in zip(grupo, blocos):
            out[p[0]] = {"hourly": b["hourly"], "daily": b["daily"],
                         "elev": b.get("elevation")}
        print(f"previsao {reg}: {len(grupo)} pontos")
    return out


def mar_lote(pontos):
    """Altura de onda para os pontos de mar. Decide snorkel e diz se o North
    Shore esta no modo espetaculo (ondas grandes) ou no modo praia."""
    mar = [p for p in pontos if p[8]]
    if not mar:
        return {}
    fusos = {r[0]: r[2] for r in REGIOES}
    out = {}
    for reg, tz in sorted({(p[5], fusos[p[5]]) for p in mar}):
        grupo = [p for p in mar if p[5] == reg]
        url = ("https://marine-api.open-meteo.com/v1/marine?latitude="
               + ",".join(str(p[2]) for p in grupo)
               + "&longitude=" + ",".join(str(p[3]) for p in grupo)
               + "&hourly=wave_height,swell_wave_height,swell_wave_period"
               + f"&timezone={quote(tz)}&forecast_days=16")
        try:
            d = fetch_json(url, timeout=90)
        except Exception as e:  # noqa: BLE001 - onda e complemento
            print(f"aviso: dados de onda em {reg} falharam ({e})")
            continue
        blocos = d if isinstance(d, list) else [d]
        for p, b in zip(grupo, blocos):
            out[p[0]] = b.get("hourly", {})
        print(f"ondas {reg}: {len(grupo)} pontos")
    return out


def alertas_por_area(areas=("CA", "HI")):
    """Avisos ativos do NWS por estado, numa chamada cada, e depois atribuidos
    a regiao pelo texto da area afetada. Consultar ponto por ponto seriam 27
    chamadas para a mesma informacao."""
    out = []
    for a in areas:
        try:
            d = fetch_json(f"https://api.weather.gov/alerts/active?area={a}",
                           accept="application/geo+json")
        except Exception as e:  # noqa: BLE001
            print(f"aviso: NWS area {a} falhou ({e})")
            continue
        for f in d.get("features", []):
            p = f.get("properties", {})
            onde = (p.get("areaDesc") or "").lower()
            regs = [r for r, chaves in ZONAS_NWS.items()
                    if any(c in onde for c in chaves)]
            if not regs:
                continue        # aviso em outra parte do estado: nao e nosso
            out.append({
                "evento": p.get("event", ""),
                "severidade": p.get("severity", ""),
                "manchete": (p.get("headline") or "").strip(),
                "descricao": (p.get("description") or "").strip()[:900],
                "onde": (p.get("areaDesc") or "")[:110],
                "regioes": regs,
                "zonas": p.get("affectedZones") or [],
                "fim": p.get("ends") or p.get("expires") or "",
                "id": p.get("id", ""),
            })
    # o NWS reedita o mesmo aviso: mesma coisa, mesma area e mesmo fim e um so
    unicos, ja = [], set()
    for x in out:
        chave = (x["evento"], x["onde"], x["fim"])
        if chave not in ja:
            ja.add(chave)
            unicos.append(x)
    out = unicos
    print(f"avisos do NWS na rota: {len(out)}")
    return out


def kilauea_status():
    """Cor e nivel do Kilauea pela API HANS do USGS. Ausente da lista de
    vulcoes elevados significa GREEN/NORMAL."""
    try:
        d = fetch_json("https://volcanoes.usgs.gov/hans-public/api/volcano/"
                       "getElevatedVolcanoes")
    except Exception as e:  # noqa: BLE001
        print(f"aviso: USGS falhou ({e})")
        return None
    for v in d if isinstance(d, list) else []:
        if str(v.get("vnum")) == "332010":
            return {"cor": v.get("color_code", ""), "nivel": v.get("alert_level", ""),
                    "aviso": v.get("notice_identifier", ""),
                    "quando": v.get("sent_utc", "")}
    return {"cor": "GREEN", "nivel": "NORMAL", "aviso": "", "quando": ""}


# ---------------------------------------------------------------- estradas

def _limpa(t):
    t = re.sub(r"<br\s*/?>", " ", t, flags=re.I)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", " ", html_mod.unescape(t)).strip()


def estradas(numeros=("1", "101")):
    """Boletim da Caltrans por rodovia, ja recortado nas areas Southern e
    Central California e classificado pelo que toca a rota."""
    out = []
    for n in numeros:
        try:
            h = fetch(f"https://roads.dot.ca.gov/roadscell.php?roadnumber={n}")
        except Exception as e:  # noqa: BLE001
            print(f"aviso: Caltrans {n} falhou ({e})")
            continue
        corpo = h.split("<hr>", 1)[-1]
        area = ""
        itens = []
        for bloco in re.findall(r"<p>(.*?)</p>", corpo, re.S):
            txt = _limpa(bloco)
            if not txt:
                continue
            m = re.match(r"\[IN THE (.+?) AREA\]\s*(.*)", txt, re.I)
            if m:
                area = m.group(1).strip().lower()
                txt = m.group(2).strip()
                if not txt:
                    continue
            # o roteiro nao passa do norte de Monterey: a area norte e ruido
            if "northern" in area:
                continue
            if txt.lower().startswith("no traffic restrictions"):
                itens.append({"area": area, "texto": txt, "fechado": False,
                              "na_rota": True, "livre": True})
                continue
            baixo = txt.lower()
            itens.append({
                "area": area,
                "texto": txt,
                "fechado": "is closed" in baixo or "closed" in baixo,
                "na_rota": any(c in baixo for c in CONDADOS_ROTA),
                "livre": False,
            })
        out.append({"rodovia": f"SR {n}" if n == "1" else f"US {n}", "itens": itens})
    return out


# ---------------------------------------------------------------- El Nino

def enso():
    """Status do boletim ENSO do Climate Prediction Center. E o unico dado com
    valor preditivo a 100 dias: previsao dia a dia nao existe nesse prazo."""
    try:
        h = fetch("https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/"
                  "enso_advisory/ensodisc.shtml")
    except Exception as e:  # noqa: BLE001
        print(f"aviso: CPC falhou ({e})")
        return None
    txt = _limpa(re.sub(r"(?is)<(script|style).*?</\1>", " ", h))
    st = re.search(r"ENSO Alert System Status:\s*([A-Za-zñÑ ]+?)(?:\s{2,}|$|synopsis)", txt, re.I)
    sin = re.search(r"synopsis:\s*(.+?)(?:\s*(?:During|Equatorial|In (?:August|September|October)|$))",
                    txt, re.I)
    emitido = re.search(r"issued by[^|]*?(\d{1,2}\s+\w+\s+20\d\d)", txt, re.I)
    if not emitido:
        emitido = re.search(r"(\d{1,2}\s+(?:January|February|March|April|May|June|July|"
                            r"August|September|October|November|December)\s+20\d\d)", txt)
    return {
        "status": (st.group(1).strip() if st else ""),
        "sinopse": (sin.group(1).strip()[:700] if sin else ""),
        "emitido": (emitido.group(1) if emitido else ""),
    }


# ---------------------------------------------------------------- sol

def _solar(lat, lon, d, nascer, tz=-8, zenite=90.833):
    import math
    N = d.toordinal() - datetime(d.year, 1, 1).date().toordinal() + 1
    lng_h = lon / 15.0
    t = N + ((6 if nascer else 18) - lng_h) / 24.0
    M = (0.9856 * t) - 3.289
    L = (M + 1.916 * math.sin(math.radians(M)) + 0.020 * math.sin(math.radians(2 * M))
         + 282.634) % 360
    RA = math.degrees(math.atan(0.91764 * math.tan(math.radians(L)))) % 360
    RA = (RA + ((L // 90) * 90 - (RA // 90) * 90)) / 15.0
    sin_dec = 0.39782 * math.sin(math.radians(L))
    cos_dec = math.cos(math.asin(sin_dec))
    cos_h = ((math.cos(math.radians(zenite)) - sin_dec * math.sin(math.radians(lat)))
             / (cos_dec * math.cos(math.radians(lat))))
    if abs(cos_h) > 1:
        return None
    H = (360 - math.degrees(math.acos(cos_h))) if nascer else math.degrees(math.acos(cos_h))
    T = H / 15.0 + RA - (0.06571 * t) - 6.622
    h = (((T - lng_h) % 24) + tz) % 24
    return f"{int(h):02d}:{int(round((h % 1) * 60)):02d}"


def sol(lat, lon, dia="2026-12-23", tz=-8):
    d = datetime.fromisoformat(dia).date()
    return _solar(lat, lon, d, True, tz), _solar(lat, lon, d, False, tz)


# ---------------------------------------------------------------- push

def push_ntfy(titulo, corpo, prioridade="default", tags="", anexo=""):
    if not NTFY_TOPIC:
        print("aviso: NTFY_TOPIC nao definido; push pulado")
        return
    cab = {"Title": titulo.encode("ascii", "replace").decode("ascii"),
           "Priority": prioridade, "Click": LINK_SITE}
    if tags:
        cab["Tags"] = tags
    if anexo:
        cab["Attach"] = anexo        # o ntfy baixa a imagem do PythonAnywhere e mostra no push
    req = Request(f"https://ntfy.sh/{NTFY_TOPIC}", data=corpo.encode("utf-8"),
                  method="POST", headers=cab)
    try:
        with urlopen(req, timeout=30) as r:
            print(f"ntfy enviado ({r.getcode()}): {titulo}")
    except Exception as e:  # noqa: BLE001
        print(f"ERRO no ntfy: {e}")


def push_telegram(titulo, corpo, urgente=False):
    if not (TG_TOKEN and TG_CHAT):
        print("aviso: Telegram nao configurado")
        return
    sino = "\U0001f6a8 " if urgente else ""
    texto = (f"{sino}<b>{html_mod.escape(titulo)}</b>\n\n"
             f"<pre>{html_mod.escape(corpo)}</pre>\n{LINK_SITE}")
    dados = json.dumps({"chat_id": TG_CHAT, "text": texto[:4000], "parse_mode": "HTML",
                        "disable_web_page_preview": True,
                        "disable_notification": not urgente}).encode("utf-8")
    req = Request(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage", data=dados,
                  method="POST", headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=30) as r:
            print(f"telegram enviado ({r.getcode()}): {titulo}")
    except Exception as e:  # noqa: BLE001
        print(f"ERRO no telegram: {e}")


def push_telegram_foto(jpeg, legenda_html, urgente=False):
    """Mapa por foto no Telegram. Legenda em HTML, no maximo 1024 caracteres."""
    if not (TG_TOKEN and TG_CHAT) or not jpeg:
        return
    lim = "----tg" + uuid.uuid4().hex
    partes = []
    for k, v in (("chat_id", str(TG_CHAT)), ("caption", legenda_html[:1024]),
                 ("parse_mode", "HTML"), ("disable_notification", "false" if urgente else "true")):
        partes.append(f'--{lim}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))
    partes.append((f'--{lim}\r\nContent-Disposition: form-data; name="photo"; filename="mapa.jpg"\r\n'
                   "Content-Type: image/jpeg\r\n\r\n").encode() + jpeg + b"\r\n")
    corpo = b"".join(partes) + f"--{lim}--\r\n".encode()
    req = Request(f"https://api.telegram.org/bot{TG_TOKEN}/sendPhoto", data=corpo, method="POST",
                  headers={"Content-Type": f"multipart/form-data; boundary={lim}"})
    try:
        with urlopen(req, timeout=60) as r:
            print(f"telegram foto enviada ({r.getcode()}): {legenda_html[:60]}")
    except Exception as e:  # noqa: BLE001
        print(f"ERRO na foto do telegram: {e}")


def historico_cambio():
    """Historico do dolar na Wise para o painel do grafico (dia, semana, mes e
    ano). O endpoint nao tem CORS, entao vem por aqui e vira cambio_hist.json,
    de mesma origem, que o app tambem guarda para abrir sem internet."""
    base = "https://wise.com/rates/history+live?source=USD&target=BRL&"
    pers = {"d": "length=1&resolution=hourly&unit=day", "s": "length=7&resolution=hourly&unit=day",
            "m": "length=30&resolution=daily&unit=day", "a": "length=1&resolution=daily&unit=year"}
    out = {}
    for k, q in pers.items():
        try:
            pts = fetch_json(base + q, timeout=30, tentativas=2)
            out[k] = [[int(p["time"] // 1000), round(float(p["value"]), 5)] for p in pts if p.get("value")]
        except Exception as e:  # noqa: BLE001
            print(f"aviso: historico do dolar ({k}) indisponivel ({type(e).__name__})")
    if not out:
        return None
    return {"atualizado": int(time.time()), "fonte": "Wise", "series": out}


def upload_pa(conteudo, nome="index.html"):
    if not PA_TOKEN:
        print("aviso: PA_TOKEN nao definido; upload pulado")
        return False
    dest = f"/home/{PA_USER}/{PA_DIR}/{nome}"
    url = f"{PA_API}/api/v0/user/{PA_USER}/files/path{dest}"
    data = conteudo if isinstance(conteudo, bytes) else conteudo.encode("utf-8")
    lim = "----pa" + uuid.uuid4().hex
    corpo = ((f"--{lim}\r\n"
              f'Content-Disposition: form-data; name="content"; filename="{nome.split("/")[-1]}"\r\n'
              "Content-Type: application/octet-stream\r\n\r\n").encode()
             + data + f"\r\n--{lim}--\r\n".encode())
    req = Request(url, data=corpo, method="POST", headers={
        "Authorization": f"Token {PA_TOKEN}",
        "Content-Type": f"multipart/form-data; boundary={lim}"})
    for tent in range(1, 4):
        try:
            with urlopen(req, timeout=90) as r:
                print(f"pagina publicada ({r.getcode()}): {dest}")
                return True
        except Exception as e:  # noqa: BLE001
            if tent < 3:
                print(f"upload tentativa {tent} falhou ({e}); repetindo")
                time.sleep(10 * tent)
            else:
                # o corpo da resposta e o que diz o motivo (cota, token, pasta)
                try:
                    motivo = e.read().decode("utf-8", "replace")[:300]
                except Exception:  # noqa: BLE001
                    motivo = ""
                print(f"ERRO: upload falhou: {e} {motivo}")
    return False


def limpa_mapas_pa(atuais):
    """Apaga do PythonAnywhere os mapas de avisos que ja acabaram. Cada aviso
    novo gera um .jpg com nome proprio e nada os removia: em 15/11/2026 a
    cota de disco estourou e todo upload passou a voltar 403."""
    if not PA_TOKEN:
        return
    pasta = f"/home/{PA_USER}/{PA_DIR}/mapas"
    cab = {"Authorization": f"Token {PA_TOKEN}"}
    try:
        with urlopen(Request(f"{PA_API}/api/v0/user/{PA_USER}/files/tree/?path={pasta}",
                             headers=cab), timeout=60) as r:
            arquivos = json.loads(r.read().decode("utf-8"))
    except Exception as e:  # noqa: BLE001
        print(f"aviso: nao listei os mapas publicados ({e})")
        return
    apagados = 0
    for caminho in arquivos:
        nome = str(caminho).rsplit("/", 1)[-1]
        if not (str(caminho).startswith(pasta + "/") and nome.endswith(".jpg")):
            continue
        if nome[:-4] in atuais:
            continue
        try:
            with urlopen(Request(f"{PA_API}/api/v0/user/{PA_USER}/files/path{caminho}",
                                 headers=cab, method="DELETE"), timeout=60):
                apagados += 1
        except Exception as e:  # noqa: BLE001
            # o servidor limita a ~40 chamadas por minuto: o resto fica para
            # a proxima rodada, em vez de 600 tentativas recusadas
            print(f"aviso: nao apaguei {nome} ({e}); paro por esta rodada")
            break
        if apagados >= 100:
            break
        time.sleep(1.6)
    print(f"mapas antigos apagados do servidor: {apagados} de {len(arquivos)} arquivos")


# ---------------------------------------------------------------- decisoes

def janela(hourly, dia, h0, h1):
    """Agrega as horas de um dia entre h0 e h1 (hora local do proprio ponto).
    Devolve None quando o dia esta fora do alcance do modelo, que e o caso
    normal enquanto a viagem estiver longe."""
    idx = [i for i, t in enumerate(hourly.get("time", []))
           if t[:10] == dia and h0 <= int(t[11:13]) < h1]
    if not idx:
        return None

    def vals(k):
        serie = hourly.get(k) or []
        return [serie[i] for i in idx if i < len(serie) and serie[i] is not None]

    def agg(k, f, div=1.0, pad=None):
        v = vals(k)
        return (f(v) / div) if v else pad

    return {
        "t": agg("temperature_2m", lambda v: sum(v) / len(v)),
        "raj": agg("wind_gusts_10m", max),
        "vento": agg("wind_speed_10m", max),
        "chuva": agg("precipitation", sum),
        "prob": agg("precipitation_probability", max),
        "nuv": agg("cloud_cover", lambda v: sum(v) / len(v)),
        "vis": agg("visibility", min, 1000.0),
        "neve": agg("snowfall", sum),
        "congel": agg("freezing_level_height", min),
    }



# Noites em que eles estao na Big Island com o 4x4 na mao (28/12 16h a 04/01 14h).
# O ingresso do parque vale 7 dias, e o cume nao tem hora marcada: as duas
# decisoes podem escolher a melhor noite em vez de obedecer ao roteiro.
# O cume alcanca dos dois lados: de Hilo pela Saddle Road sao 1h30, de
# Kona/Waikoloa cerca de 1h45. Sete noites candidatas.
# 15/12/2026: so tres noites cabem de verdade. 28/12 nao (Jeep as 16h, poente 17h53),
# 31/12 tem o PIKO as 20h30, 02/01 missa as 16h e 03/01 missa as 16h com jantar as 17h30.
NOITES_CUME = ["2026-12-29", "2026-12-30", "2027-01-01"]
# A cratera nao: de Hilo sao 45 min por trecho, de Kona 2h15. Uma ida noturna
# saindo de Kona vira uma viagem de 5 horas. Na pratica so as noites de Hilo
# contam, e sao tres.
NOITES_CRATERA = ["2026-12-28", "2026-12-29", "2026-12-30"]
ORDEM_VER = {"bom": 0, "atencao": 1, "ruim": 2}


def melhor_noite(prev, pid, dias, h0, h1, avaliar, original):
    """Entre as noites possiveis, a de melhor veredito. So troca se outra noite for
    estritamente melhor que a do roteiro; empate, ou roteiro ainda fora da previsao,
    fica com a do roteiro (antes o empate ia para a primeira data com dado: 28/12)."""
    p = prev.get(pid)
    if not p:
        return original
    notas = {}
    for dia in dias:
        w = janela(p["hourly"], dia, h0, h1)
        if w is not None:
            notas[dia] = ORDEM_VER.get(avaliar(w)[0], 3)
    if original not in notas:
        return original
    melhor = min(notas.values())
    if notas[original] == melhor:
        return original
    return next(dia for dia in dias if notas.get(dia) == melhor)


def decisoes(prev, mar, kil):
    """Regras de ida ou nao ida, cada uma amarrada num numero que o modelo
    entrega. Enquanto o dia nao cabe na previsao, a regra fica 'armada': o
    painel mostra o gatilho, nao um palpite."""
    out = []

    def J(pid, dia, h0, h1):
        p = prev.get(pid)
        if not p:
            return None
        w = janela(p["hourly"], dia, h0, h1)
        if w is not None and pid in mar:
            h = mar[pid]
            i = [k for k, t in enumerate(h.get("time", []))
                 if t[:10] == dia and h0 <= int(t[11:13]) < h1]
            ondas = [h["wave_height"][k] for k in i
                     if h.get("wave_height") and h["wave_height"][k] is not None]
            w["onda"] = max(ondas) if ondas else None
        return w

    def add(cid, titulo, dia, quando, regra, w, avaliar, recomenda):
        if w is None:
            out.append({"id": cid, "titulo": titulo, "dia": dia, "quando": quando,
                        "regra": regra, "veredito": "espera", "numeros": "",
                        "motivo": "Fora do alcance do modelo. A regra dispara quando "
                                  "o dia entrar nos 16 dias de previsão.",
                        "recomenda": recomenda})
            return
        ver, motivo, numeros = avaliar(w)
        out.append({"id": cid, "titulo": titulo, "dia": dia, "quando": quando,
                    "regra": regra, "veredito": ver, "motivo": motivo,
                    "numeros": numeros, "recomenda": recomenda})

    # 1. Cume do Mauna Kea. A estrada do cume fecha por gelo, e gelo se antecipa
    #    pelo nivel de congelamento caindo abaixo dos 4.207 m do cume COM chuva.
    def av_mk(w):
        gelo = (w["neve"] or 0) > 0 or ((w["congel"] or 9999) < 4250
                                        and (w["chuva"] or 0) > 0.2)
        raj = w["raj"] or 0
        num = (f"rajada {raj:.0f} nós, nuvens {w['nuv'] or 0:.0f}%, nível de "
               f"congelamento {w['congel'] or 0:.0f} m, neve {w['neve'] or 0:.1f} cm, "
               f"{w['t'] or 0:.0f}°C no cume")
        if gelo:
            return "ruim", ("Gelo ou neve na estrada do cume. A Mauna Kea Access Road "
                            "fecha nessa condição, e 4x4 não resolve gelo."), num
        if raj > 45:
            return "ruim", f"Rajada de {raj:.0f} nós no cume. Acima de 45 não se fica de pé.", num
        if raj > 30 or (w["nuv"] or 0) > 75:
            return "atencao", ("Vento forte ou cume dentro da nuvem. Subir sim, "
                               "contar com estrelas não."), num
        return "bom", "Cume limpo e vento tolerável. É a noite de subir.", num

    dia_mk = melhor_noite(prev, "mk_cume", NOITES_CUME, 15, 21, av_mk, "2026-12-30")
    add("mk_cume", "Mauna Kea Summit: poente e estrelas", dia_mk, "15h às 21h",
        "Não sobe com neve, ou nível de congelamento abaixo de 4.250 m com chuva, "
        "ou rajada acima de 45 nós.",
        J("mk_cume", dia_mk, 15, 21), av_mk,
        "Aclimatar 30 minutos na VIS, a 2.804 m, antes de seguir. Subir com luz e "
        "descer no escuro. Sem posto de gasolina na subida e sem sinal de celular. "
        "O Wrangler 4x4 da reserva atende a exigência da estrada.")

    # 2. Brilho da cratera do Kilauea: depende de estar em erupcao E de ter ceu.
    def av_kil(w):
        cor = (kil or {}).get("cor", "")
        num = (f"nuvens {w['nuv'] or 0:.0f}%, chuva {w['chuva'] or 0:.1f} mm, "
               f"{w['t'] or 0:.0f}°C, USGS {cor or 'sem leitura'}")
        if cor not in ("ORANGE", "RED"):
            return "atencao", ("Sem fonte de lava agora. O mirante vale de dia; o "
                               "brilho noturno só existe em episódio ativo."), num
        if (w["nuv"] or 0) > 80 or (w["chuva"] or 0) > 2:
            return "atencao", ("Em erupção, mas cratera encoberta. Ir mesmo assim: "
                               "a nuvem abre e fecha em minutos."), num
        return "bom", "Em erupção e céu aberto. É a noite.", num

    dia_kil = melhor_noite(prev, "kilauea", NOITES_CRATERA, 17, 22, av_kil, "2026-12-29")
    add("kilauea", "Kilauea Caldera ao anoitecer", dia_kil, "17h às 22h",
        "Aviso urgente se o USGS puser o Kilauea em ORANGE ou RED durante a viagem.",
        J("kilauea", dia_kil, 17, 22), av_kil,
        "Só as três noites de Hilo servem: 28, 29 e 30/12, a 45 minutos do "
        "mirante. Depois da mudança para Kona, no dia 31, a mesma ida noturna "
        "passa a custar 2h15 por trecho, e 5 horas de carro no escuro. Se a "
        "cratera estiver ativa, esta é a decisão a proteger no roteiro, não o "
        "Mauna Kea, que alcança dos dois lados.")

    # 3. Sentido da volta de Oahu: barlavento chove de manha; se chover, inverte.
    lan = J("lanikai", "2026-12-27", 8, 13)
    nor = J("northshore", "2026-12-27", 8, 13)

    def av_oahu(w):
        cl = (lan or {}).get("chuva") or 0
        cn = (nor or {}).get("chuva") or 0
        num = f"chuva de manhã: Windward Coast {cl:.1f} mm, North Shore {cn:.1f} mm"
        if cl > cn + 1.5:
            return "atencao", ("Windward Coast mais molhada. Inverter o laço: subir pelo "
                               "centro até o North Shore e voltar por Kailua à tarde."), num
        return "bom", ("Windward Coast igual ou melhor que o North Shore. Seguir o "
                       "sentido normal: leste primeiro, North Shore no fim."), num

    add("oahu_sentido", "Sentido da volta de Oʻahu", "2026-12-27", "manhã",
        "Inverte o laço se a Windward Coast tiver 1,5 mm mais de chuva que o North "
        "Shore entre 8h e 13h.",
        lan, av_oahu,
        "Hanauma Bay esgotou; o dia começa pelos mirantes do leste. Carro às 10h na Ala Moana Blvd e devolução às 10h "
        "do dia 28 no aeroporto: a volta inteira cabe num dia, 180 km.")

    # 4. Ida pela costa, 22/12.
    def av_ida(w):
        num = (f"chuva 9h-18h {w['chuva'] or 0:.1f} mm, rajada {w['raj'] or 0:.0f} nós, "
               f"visibilidade mínima {w['vis'] or 20:.0f} km")
        if (w["chuva"] or 0) > 15 or (w["raj"] or 0) > 35:
            return "ruim", ("Rio atmosférico no dia da transferência. Cortar Malibu e "
                            "fazer 101 direto: chegar seco vale mais que El Matador."), num
        if (w["chuva"] or 0) > 4:
            return "atencao", "Chuva no caminho. Manter o plano e encurtar as paradas.", num
        return "bom", "Dia de estrada limpo. Plano cheio de pé.", num

    add("ca_ida", "Ida: Los Angeles a Pacific Grove", "2026-12-22", "9h às 18h",
        "Corta as paradas se a chuva do dia passar de 15 mm ou a rajada de 35 nós.",
        J("sb", "2026-12-22", 9, 18), av_ida,
        "PCH de Santa Monica a Malibu, 101 pela orla de Ventura a Gaviota, 101 pelo "
        "interior até Pacific Grove. Em Santa Barbara, recusar a CA 154 que o GPS "
        "sugere. Big Sur não entra na ida: seriam 2h30 a mais e no escuro.")

    # 5. Volta, 24/12. O risco da madrugada aqui e neblina no vale, nao chuva.
    def av_volta(w):
        vis = w["vis"] if w["vis"] is not None else 20
        num = (f"visibilidade mínima 4h-7h {vis:.1f} km, chuva {w['chuva'] or 0:.1f} mm")
        if vis < 1.5:
            return "ruim", ("Neblina fechada no Salinas Valley. Sair às 2h45 e contar "
                            "com 30 minutos a mais até clarear."), num
        if vis < 5:
            return "atencao", ("Neblina no vale. Farol baixo e sem pressa nos "
                               "primeiros 80 km."), num
        return "bom", "Vale limpo. 101 direto até o LAX.", num

    add("ca_volta", "Volta: Pacific Grove ao LAX", "2026-12-24", "4h às 7h",
        "Se a visibilidade no Salinas Valley cair abaixo de 1,5 km, sair às 2h45: a missa das 8h "
        "em Santa Barbara tem só 25 minutos de folga.",
        J("salinas", "2026-12-24", 4, 7), av_volta,
        "São 564 km e cerca de 6 horas de 101 até a devolução às 13h na Alamo e o voo "
        "AA 143 às 15h18. Saindo às 3h15, com a missa das 8h em Santa Barbara, o carro "
        "volta por volta de 11h40. Não cabe desvio cênico.")

    # 6. Ida e volta a Bixby Bridge, no dia da peninsula.
    def av_bixby(w):
        num = (f"nuvens {w['nuv'] or 0:.0f}%, chuva {w['chuva'] or 0:.1f} mm, "
               f"rajada {w['raj'] or 0:.0f} nós")
        if (w["chuva"] or 0) > 5 or (w["raj"] or 0) > 35:
            return "ruim", "Chuva e vento na falésia. Ficar na península.", num
        if (w["nuv"] or 0) > 80:
            return "atencao", "Encoberto. A ponte aparece, o horizonte não.", num
        return "bom", "Manhã boa para o trecho norte de Big Sur.", num

    add("bixby", "Ida e volta de Carmel a Bixby Bridge", "2026-12-23", "10h às 12h",
        "Desiste se a chuva da manhã passar de 5 mm ou a rajada de 35 nós.",
        J("bixby", "2026-12-23", 10, 12), av_bixby,
        "24 km ao sul de Carmel, 35 minutos de carro, no trecho que ficou aberto "
        "depois dos incêndios. É o pedaço de Big Sur que cabe nesta viagem. De "
        "manhã, saindo da 17-Mile Drive às 10h15; o poente fica para o Mission Ranch.")

    # 7. Snorkel em Kealakekua.
    def av_snorkel(w):
        onda = w.get("onda")
        num = ((f"onda {onda:.1f} m" if onda is not None else "sem dado de onda")
               + f", vento {w['vento'] or 0:.0f} nós")
        if onda is not None and onda > 2.0:
            return "ruim", "Mar grande na costa de Kona. Snorkel no Two Step não.", num
        if onda is not None and onda > 1.2:
            return "atencao", "Mar mexido. Entrada pelos degraus fica difícil e a água turva.", num
        return "bom", "Mar calmo na costa de Kona: bom para o Two Step.", num

    add("snorkel", "Snorkel no Two Step", "2027-01-02", "9h às 11h",
        "Mar acima de 2 m fecha a janela de visibilidade.",
        J("kahaluu", "2027-01-02", 9, 11), av_snorkel,
        "Two Step, em Hōnaunau Bay: entrada pelos degraus de lava, sem areia. A leitura de "
        "mar é a de Kahaluʻu, 25 km ao norte, na mesma costa.")

    # 8. North Shore: onda grande e o espetaculo, e tambem o perigo.
    def av_ns(w):
        onda = w.get("onda")
        num = f"onda {onda:.1f} m" if onda is not None else "sem dado de onda"
        if onda is not None and onda > 3.5:
            return "atencao", ("Swell grande: é o espetáculo do inverno em Waimea e "
                               "Sunset. Ver de cima, não entrar na água."), num
        if onda is not None and onda < 1.2:
            return "atencao", "Mar pequeno para o North Shore. Sem show de ondas.", num
        return "bom", "Mar de inverno na medida: onda para ver e praia para andar.", num

    add("northshore", "North Shore: as ondas do inverno", "2026-12-27", "12h às 17h",
        "Acima de 3,5 m é espetáculo para assistir, nunca para nadar.",
        J("northshore", "2026-12-27", 12, 17), av_ns,
        "Waimea Bay e Sunset Beach. Correntes de retorno matam gente ali todo "
        "inverno. Praia de andar é Haleʻiwa, e o almoço é nos food trucks.")

    # 9 a 13 (30/11/2026): dias de praia e de trilha, para o replanejamento ao
    # vivo. O plano B de cada uma esta em _replano.PLANO_B.
    def chuva_dia(lim_ruim, lim_at, frase_ruim, frase_at, frase_bom):
        def av(w):
            mm, pr = w["chuva"] or 0, w["prob"] or 0
            num = f"chuva {mm:.1f} mm, probabilidade até {pr:.0f}%"
            if mm > lim_ruim:
                return "ruim", frase_ruim, num
            if mm > lim_at or pr >= 70:
                return "atencao", frase_at, num
            return "bom", frase_bom, num
        return av

    add("praia_waikiki", "Natal na praia de Waikiki", "2026-12-25", "9h às 17h",
        "Mais de 8 mm no dia troca a praia por programa coberto.",
        J("waikiki", "2026-12-25", 9, 17),
        chuva_dia(8, 2, "Dia de chuva em Waikiki.", "Pancadas no meio do dia.",
                  "Dia de praia."),
        "Em Waikiki a chuva costuma vir em pancadas curtas, e o sol volta em minutos.")

    add("diamond", "Trilha do Diamond Head", "2026-12-26", "8h às 10h",
        "Mais de 4 mm durante a trilha deixa o caminho escorregadio e o mirante na nuvem.",
        J("diamond", "2026-12-26", 8, 10),
        chuva_dia(4, 1, "Chuva forte na hora da trilha.", "Pode chuviscar na trilha.",
                  "Trilha seca e mirante aberto."),
        "Ingresso das 8h às 9h, comprado. Pearl Harbor às 15h15 independe do tempo.")

    def av_snorkel_hilo(w):
        onda = w.get("onda")
        num = ((f"onda {onda:.1f} m" if onda is not None else "sem dado de onda")
               + f", chuva {w['chuva'] or 0:.1f} mm")
        if onda is not None and onda > 2.5:
            return "ruim", "Mar grande em Hilo. Richardson fechada para snorkel; Carlsmith só se o salva-vidas liberar.", num
        if (onda is not None and onda > 1.5) or (w["chuva"] or 0) > 15:
            return "atencao", "Mar mexido ou chuva forte: só Carlsmith, a lagoa protegida.", num
        return "bom", "Mar calmo: os dois snorkels.", num

    add("snorkel_hilo", "Snorkel em Carlsmith e Richardson", "2026-12-29", "9h30 às 14h15",
        "Onda acima de 1,5 m tira Richardson; acima de 2,5 m, só com o salva-vidas liberando.",
        J("richardson", "2026-12-29", 9, 15), av_snorkel_hilo,
        "Carlsmith é lagoa protegida pelo recife; Richardson é mais aberta, com mais peixe.")

    add("parque_vulcao", "Hawaii Volcanoes National Park, na ida a Kona", "2026-12-31", "8h30 às 13h15",
        "Mais de 15 mm no parque corta a Chain of Craters.",
        J("kilauea", "2026-12-31", 8, 13),
        chuva_dia(15, 5, "Chuva forte no parque.", "Pancadas no parque: capa e seguir.",
                  "Parque com tempo firme."),
        "Hilo chove em 72% dos dias desta janela. Chuva moderada não é motivo para desistir.")

    add("punaluu", "Punaluʻu, a caminho de Kona", "2026-12-31", "14h às 15h",
        "Mais de 10 mm no caminho corta a parada.",
        J("punaluu", "2026-12-31", 14, 15),
        chuva_dia(10, 3, "Chuva forte na travessia.", "Pancadas no caminho.",
                  "Travessia com tempo bom."),
        "260 km, cerca de 9h30 com o parque. Check-in em Kona a partir das 16h.")

    k3, k1 = J("hapuna", "2027-01-03", 10, 16), J("hapuna", "2027-01-01", 10, 16)

    def av_kona(w):
        mm, onda = w["chuva"] or 0, w.get("onda")
        mm1 = (k1 or {}).get("chuva")
        num = (f"chuva {mm:.1f} mm" + (f", onda {onda:.1f} m" if onda is not None else "")
               + (f"; 01/01: chuva {mm1:.1f} mm" if mm1 is not None else ""))
        ruim = mm > 6 or (onda is not None and onda > 2.5)
        if ruim and mm1 is not None and mm1 + 3 < mm:
            return "ruim", "Praia molhada ou mar grande em 03/01, e 01/01 está melhor.", num
        if ruim:
            return "atencao", "Praia com chuva ou mar grande, e 01/01 não está melhor.", num
        return "bom", "Dia de praia em Kona e Kohala.", num

    add("praias_kona", "Praias de Kona e Kohala", "2027-01-03", "10h às 16h",
        "Chuva acima de 6 mm ou mar acima de 2,5 m troca com o dia de resort (01/01).",
        k3, av_kona,
        "Kaunaʻoa e Waialea são baías abrigadas; Hāpuna, entre as duas, pega mais onda.")

    # Praias de areia de Kona (15/12/2026): com sol e mar calmo, a praia do dia entra
    # como sugestao; com mar grande, o plano B. Kua Bay e Makalawena sao a mesma costa.
    def av_praia(nome):
        def f(w):
            mm, onda, nuv = w["chuva"] or 0, w.get("onda"), w["nuv"] or 0
            num = (f"nuvens {nuv:.0f}%, chuva {mm:.1f} mm"
                   + (f", onda {onda:.1f} m" if onda is not None else ""))
            if mm > 6 or (onda is not None and onda > 2.0):
                return "ruim", f"Chuva ou mar grande em {nome}.", num
            if mm > 1 or nuv > 70 or (onda is not None and onda > 1.2):
                return "atencao", f"Céu encoberto, pancadas ou onda em {nome}.", num
            return "bom", f"Sol e mar calmo em {nome}.", num
        return f

    add("praia_mak", "Makalawena", "2027-01-01", "10h às 14h",
        "Onda acima de 2 m ou chuva acima de 6 mm tira a praia do dia.",
        J("kuabay", "2027-01-01", 10, 14), av_praia("Makalawena"),
        "Sem salva-vidas: entrar só na enseada do meio, e só com mar calmo.")
    add("praia_kua", "Kua Bay antes do voo", "2027-01-04", "11h às 13h",
        "Onda acima de 2 m ou chuva acima de 6 mm tira a praia do dia.",
        J("kuabay", "2027-01-04", 11, 13), av_praia("Kua Bay"),
        "O Jeep volta às 14h, a 10 minutos da praia.")

    return out


# ---------------------------------------------------------------- resumo

VER_TXT = {"bom": "OK", "atencao": "ATENCAO", "ruim": "NAO", "espera": "armada"}


def resumo_texto(d):
    """Corpo do aviso de 6 em 6 horas. Texto puro, sem emoji e sem acento nos
    titulos, para o ntfy nao mutilar."""
    L = [f"Atualizado {d['gerado'].replace('T',' ')} na costa (PST).",
         f"Faltam {d['dias_para']} dias para o carro no LAX."]
    e = d.get("enso") or {}
    if e.get("status"):
        L += ["", f"EL NINO: {e['status']}"]
        if e.get("sinopse"):
            L.append(f"  {e['sinopse'][:240]}")
    k = d.get("kilauea") or {}
    if k.get("cor"):
        L += ["", f"KILAUEA: {k['cor']}/{k['nivel']}"
                  + ("  (fonte de lava ativa)" if k["cor"] in ("ORANGE", "RED") else "")]
    L += ["", "AGORA"]
    for pid in ("lax", "pg", "waikiki", "hilo", "kona", "mk_cume"):
        p = d["por_id"].get(pid)
        a = (p or {}).get("agora")
        if a:
            L.append(f"  {p['nome'][:22]:<22} {a['t']:>5.0f}C  {a['mm']:.1f} mm  "
                     f"vento {a['v']:.0f} no  nuvens {a['n']:.0f}%")
    L += ["", "DECISOES"]
    for dec in d["decisoes"]:
        L.append(f"  [{VER_TXT[dec['veredito']]:<8}] {dec['dia'][8:10]}/"
                 f"{dec['dia'][5:7]} {dec['titulo'][:40]}")
        if dec["veredito"] != "espera":
            L.append(f"             {dec['motivo'][:110]}")
    if d["prev_por_dia"]:
        L += ["", "DIAS JA COM PREVISAO"]
        for et in d["etapas"]:
            pv = d["prev_por_dia"].get(et["dia"])
            # na borda dos 16 dias o modelo devolve o dia com campos vazios (None)
            if pv and None not in (pv.get("tmax"), pv.get("tmin"), pv.get("mm")):
                L.append(f"  {et['dia'][8:10]}/{et['dia'][5:7]} {et['titulo'][:32]:<32} "
                         f"{pv['tmax']:.0f}/{pv['tmin']:.0f}C  {pv['mm']:.1f} mm  {pv['prob']}%")
    else:
        L += ["", f"Nenhum dia do roteiro cabe nos 16 dias do modelo ainda. "
                  f"O primeiro entra em {max(0, d['dias_para'] - 16)} dias."]
    L += ["", "ESTRADA (Caltrans, condados da rota)"]
    achou = False
    for v in d["estradas"]:
        for i in v["itens"]:
            if not i["na_rota"]:
                continue
            achou = True
            marca = "FECHADA" if i["fechado"] else ("livre" if i.get("livre") else "restricao")
            L.append(f"  {v['rodovia']}: {marca} - {i['texto'][:140]}")
            if i.get("efeito"):
                L.append(f"    {i['efeito']}")
    if not achou:
        L.append("  sem boletim para os condados da rota")
    if d["alertas"]:
        L += ["", "AVISOS DO NWS"]
        for a in d["alertas"]:
            L.append(f"  {a['evento']} ({a['severidade']}) - {a['onde'][:70]}")
            if a.get("efeito"):
                L.append(f"    {a['efeito']}")
    else:
        L += ["", "AVISOS DO NWS: nenhum ativo na rota."]
    return "\n".join(L)


# ---------------------------------------------------------------- main

def _marca(texto):
    """Identidade estavel de um aviso, para o delta funcionar entre processos.
    hash() embutido nao serve: e aleatorizado a cada execucao do Python."""
    return hashlib.md5(" ".join(texto.split())[:160].encode("utf-8")).hexdigest()[:12]



def resumo_indice(d):
    """O que o cartao do indice precisa saber, e nada alem disso."""
    cont = {"bom": 0, "atencao": 0, "ruim": 0, "espera": 0}
    for dec in d["decisoes"]:
        cont[dec["veredito"]] = cont.get(dec["veredito"], 0) + 1
    vias = sum(1 for v in d["estradas"] for i in v["itens"]
               if i["fechado"] and i["na_rota"])
    return {
        "gerado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "partida": VIAGEM["carro_lax"] + ":00-08:00",
        "fim": "2027-01-06T00:59:00-08:00",
        "pontos": len(d["pontos"]), "regioes": len(d["regioes"]),
        "decisoes": cont,
        "dias_com_previsao": len(d["prev_por_dia"]),
        "vias_fechadas": vias,
        "avisos_rota": len(d["alertas"]),
        "kilauea": (d.get("kilauea") or {}).get("cor", ""),
    }


def _le(p, padrao):
    if not p.exists():
        return padrao
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 - estado corrompido nao pode travar a rodada
        return padrao


def main():
    forca = "--forca" in sys.argv
    so_local = "--sem-publicar" in sys.argv
    estado = _le(STATE, {})
    agora = datetime.now(timezone.utc)

    if not forca and estado.get("rodada_utc"):
        try:
            passou = (agora - datetime.fromisoformat(estado["rodada_utc"])).total_seconds()
            if passou < HORAS_FRESCOR * 3600:
                print(f"guarda de frescor: publicado ha {passou/3600:.1f} h "
                      f"(limite {HORAS_FRESCOR} h). Nada a fazer.")
                return 0
        except Exception:  # noqa: BLE001
            pass

    # 27/12/2026, pedido do Rafael: so Big Island e Los Angeles daqui em diante (Waikiki so
    # ate o voo de 28/12). O resto da viagem ja passou e so gastava GitHub e fontes.
    hoje_hst_ = (datetime.now(timezone.utc) + timedelta(hours=-10)).strftime("%Y-%m-%d")
    ATIVOS = [p for p in PONTOS if p[5] == "bi" or p[0] in ("lax", "venice")
              or (p[0] == "waikiki" and hoje_hst_ <= "2026-12-28")]
    prev = previsoes_lote(ATIVOS)
    mar = mar_lote(ATIVOS)
    # Aviso do NWS vale por horas ou poucos dias: a mais de uma semana da
    # viagem e so ruido, no site e no Telegram. Volta sozinho em 13/12.
    # Silencio revogado pelo Rafael em 15/11/2026: tudo vale desde ja.
    avisos_silenciados = False
    if avisos_silenciados:
        alertas = []
        print("avisos do NWS silenciados ate 13/12/2026")
    else:
        alertas = alertas_por_area()
    vias = []        # Caltrans (Hwy 1 e 101): trecho de estrada da California encerrado em 24/12
    es = enso()
    kil = kilauea_status()
    print(f"kilauea: {(kil or {}).get('cor')}/{(kil or {}).get('nivel')}")

    fusos = {r[0]: r[3] for r in REGIOES}
    dia_ref = {"go": "2026-12-15", "ca": "2026-12-23", "oahu": "2026-12-27", "bi": "2026-12-30"}
    pontos = []
    for (pid, nome, lat, lon, elev, reg, papel, normal, tem_mar) in ATIVOS:
        pr = prev.get(pid)
        if not pr:
            print(f"AVISO: {pid} sem previsao; fica fora da pagina")
            continue
        nasc, poe = sol(lat, lon, dia_ref[reg], fusos[reg])
        h = pr["hourly"]
        # "agora" = a hora cheia mais proxima do relogio local daquele ponto
        local = agora + timedelta(hours=fusos[reg])
        chave = local.strftime("%Y-%m-%dT%H:00")
        i = h["time"].index(chave) if chave in h["time"] else 0
        pontos.append({
            "id": pid, "nome": nome, "regiao": reg, "papel": papel, "normal": normal,
            "nascer": nasc, "por_do_sol": poe, "elev": pr.get("elev"),
            "hourly": h, "daily": pr["daily"], "mar": mar.get(pid),
            "agora": {"t": h["temperature_2m"][i] or 0, "mm": h["precipitation"][i] or 0,
                      "v": h["wind_speed_10m"][i] or 0, "n": h["cloud_cover"][i] or 0,
                      "hora": chave[11:16]},
        })
    por_id = {p["id"]: p for p in pontos}

    etapas = [{"dia": e[0], "regiao": e[1], "titulo": e[2], "resumo": e[3],
               "pontos": e[4], "dirige": e[5]} for e in ETAPAS]

    # previsao do dia de cada etapa, medida no DESTINO daquela etapa
    prev_por_dia = {}
    for et in etapas:
        p = por_id.get(et["pontos"][-1])
        if not p:
            continue
        dl = p["daily"]
        if et["dia"] in dl["time"]:
            j = dl["time"].index(et["dia"])
            # na borda dos 16 dias o modelo lista o dia, mas com a temperatura vazia
            if dl["temperature_2m_max"][j] is None or dl["temperature_2m_min"][j] is None:
                continue
            prev_por_dia[et["dia"]] = {
                "tmax": dl["temperature_2m_max"][j], "tmin": dl["temperature_2m_min"][j],
                "mm": dl["precipitation_sum"][j] or 0,
                "prob": dl["precipitation_probability_max"][j] or 0,
                "rajada": dl["wind_gusts_10m_max"][j] or 0,
                "sol": (dl["sunrise"][j][11:16] + " / " + dl["sunset"][j][11:16]),
            }

    partida = datetime.fromisoformat(VIAGEM["carro_lax"]).replace(tzinfo=PACIFICO)
    dias_para = max(0, (partida - agora).days)

    d = {
        "gerado": (agora + timedelta(hours=-8)).strftime("%d/%m/%YT%H:%M"),
        "gerado_brt": agora.astimezone(BRT).strftime("%d/%m/%YT%H:%M"),
        "dias_para": dias_para, "viagem": VIAGEM, "dias_grade": DIAS_GRADE,
        "dias_viagem": [e["dia"] for e in etapas],
        "regioes": [{"id": r[0], "nome": r[1]} for r in REGIOES],
        "pontos": pontos, "por_id": por_id, "etapas": etapas,
        "prev_por_dia": prev_por_dia, "estradas": vias, "alertas": alertas,
        "avisos_silenciados": avisos_silenciados,
        "enso": es, "kilauea": kil,
        "decisoes": decisoes(prev, mar, kil), "roteiro": ROTEIRO, "refeicoes": REFEICOES, "reservas": RESERVAS,"hoteis": HOTEIS,
        "missas": MISSAS, "igrejas": IGREJAS,
    }

    for dec in d["decisoes"]:
        rid = ROTA_DA_DECISAO.get(dec["id"])
        dec["regiao"] = (ROTAS[rid]["regiao"] if rid in ROTAS else
                         {"praia_waikiki": "oahu", "diamond": "oahu", "parque_vulcao": "bi", "snorkel_hilo": "bi",
                          "punaluu": "bi", "praias_kona": "bi", "praia_mak": "bi",
                          "praia_magic": "bi", "praia_kua": "bi"}.get(dec["id"], "ca"))

    # Cotacao do dolar (e do canadense) para o cartao no cabecalho. Publicada a
    # parte, pelo repositorio precos-zfold8 (LaunchAgent do Mac de hora em hora
    # e o workflow cotacao-wise de 3 em 3h de rede de seguranca), que desde
    # 26/09/2026 escreve aqui em vez de no painel de precos, apagado nessa
    # data. Buscada ao vivo so para a pagina nascer com um valor de reserva; a
    # propria pagina refaz o fetch de mesma origem assim que carrega.
    try:
        d["wise"] = fetch_json(
            "https://rafaelcortopassi.pythonanywhere.com/honeymoon/wise.json",
            timeout=15, tentativas=1)
    except Exception as e:
        print(f"aviso: wise.json indisponivel ({type(e).__name__}); "
              f"cartao do dolar nasce sem valor de reserva")
        d["wise"] = {"pares": {}}

    # Mesmo arranjo para o vulcao: o monitor do Kilauea publica kilauea.json
    # aqui do lado de 5 em 5 min. Embutimos o retrato para a secao nascer
    # preenchida mesmo sem fetch (navegador offline, ou app que bloqueia
    # subrecurso); a propria pagina atualiza depois, de mesma origem.
    try:
        d["kilauea_resumo"] = fetch_json(
            "https://rafaelcortopassi.pythonanywhere.com/honeymoon/kilauea.json",
            timeout=15, tentativas=1)
    except Exception as e:
        print(f"aviso: kilauea.json indisponivel ({type(e).__name__}); "
              f"secao do vulcao nasce so com a cor")
        d["kilauea_resumo"] = {}

    # Replanejamento ao vivo (30/11/2026): o que trocar em cada dia, e por que.
    import _replano
    hoje_hst = (agora + timedelta(hours=-10)).strftime("%Y-%m-%d")
    # Simulacao (teste do replanejamento): SIM_HOJE=AAAA-MM-DD e SIM_KILAUEA='{"fase":...}'
    if os.environ.get("SIM_HOJE"):
        hoje_hst = os.environ["SIM_HOJE"]
    if os.environ.get("SIM_KILAUEA"):
        d["kilauea_resumo"] = {**d["kilauea_resumo"], **json.loads(os.environ["SIM_KILAUEA"])}
    try:
        d["chance_bi"] = _replano.chance_bi(d["kilauea_resumo"], hoje_hst)
        d["chance_noites"] = _replano.chance_noites(d["kilauea_resumo"], hoje_hst)
        d["chance_curva"] = _replano.chance_curva(d["kilauea_resumo"], hoje_hst)
    except Exception as e:
        print(f"aviso: chance de erupcao falhou ({type(e).__name__})")
        d["chance_bi"], d["chance_noites"], d["chance_curva"] = None, {}, []
    d["mudancas"] = _replano.mudancas(d["decisoes"], d["kilauea_resumo"], hoje_hst,
                                      d["chance_noites"])
    # Noite do Mauna Kea trocada: a linha do tempo muda de verdade (15/12/2026).
    import _troca
    _troca.aplica(d, os.environ.get("SIM_MK", ""))

    # ---- mapas: um por dia de estrada e um por aviso que tenha lugar. Falha
    # aqui nao pode calar o aviso: sem mapa, o texto sai do mesmo jeito.
    geo = _le(GEO, {})
    geo_antes = json.dumps(geo, sort_keys=True)
    mapas = {}
    try:
        import _cartografia as carto
        rotas = carto.prepara_rotas(ROTAS, geo)
        lcs = {}
        for dia, rid in ROTA_DO_DIA.items():
            if rid in rotas:
                r = rotas[rid]
                mapas["trajeto_" + rid] = carto.com_hash({
                    "tipo": "trajeto", "regiao": r["regiao"], "spec": carto.spec_trajeto(r),
                    "titulo": r["titulo"], "efeito": "", "toca": True,
                    "link": carto.link_gmaps([p[:2] for p in r["paradas"]])})
        for v in vias:
            for i in v["itens"]:
                if i["na_rota"] and not i.get("livre"):
                    m = carto.mapa_interdicao(v["rodovia"], i, rotas, geo, lcs)
                    if m:
                        i["mapa"] = "via_" + _marca(i["texto"])
                        i["efeito"] = m["efeito"]
                        m["fechado"] = bool(i["fechado"])
                        mapas[i["mapa"]] = carto.com_hash(m)
        for a in alertas:
            m = carto.mapa_aviso(a, rotas, geo)
            if m:
                a["mapa"] = "nws_" + _marca(a["id"])
                a["efeito"] = m["efeito"]
                mapas[a["mapa"]] = carto.com_hash(m)
        for reg in ("ca", "oahu", "bi"):
            itens = [m for m in mapas.values()
                     if m["regiao"] == reg and m["tipo"] in ("interdicao", "aviso")]
            m = carto.mapa_resumo(reg, itens, rotas)
            if m:
                mapas["resumo_" + reg] = carto.com_hash(m)
        for dec in d["decisoes"]:
            rid = ROTA_DA_DECISAO.get(dec["id"])
            if dec["veredito"] == "ruim" and rid in rotas:
                dec["mapa"] = "dec_" + dec["id"]
                mapas[dec["mapa"]] = carto.com_hash(carto.mapa_decisao(dec, rotas[rid]))
    except Exception as e:  # noqa: BLE001
        print(f"AVISO: mapas indisponiveis nesta rodada ({type(e).__name__}: {e})")
    try:
        import _geo
        if _geo.USADAS and "rotas" in geo:
            geo["rotas"] = {k: v for k, v in geo["rotas"].items() if k in _geo.USADAS}
    except Exception:  # noqa: BLE001
        pass
    if json.dumps(geo, sort_keys=True) != geo_antes:
        GEO.parent.mkdir(parents=True, exist_ok=True)
        GEO.write_text(json.dumps(geo, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # ---- alertas urgentes, sempre por DELTA: repetir o mesmo aviso a cada 6 h
    # treina o usuario a ignorar o push.
    vistos = set(estado.get("vistos") or [])
    novos_ids, urgentes = [], []
    # Desde 15/11/2026 TODO aviso novo vai ao Telegram, nao so o grave: aviso
    # do NWS de qualquer severidade e restricao de estrada, alem de fechamento.
    # "grave" so decide se o push toca (urgente) ou chega em silencio.
    for a in alertas:
        if a["id"] not in vistos:
            novos_ids.append(a["id"])
            urgentes.append({"texto": f"NWS {a['evento']}: {a['manchete'][:180]}",
                             "mapa": a.get("mapa"), "extra": "",
                             "grave": a["severidade"] in ("Severe", "Extreme")})
    for v in vias:
        for i in v["itens"]:
            if i["na_rota"] and not i.get("livre"):
                marca = "via:" + _marca(i["texto"])
                if marca not in vistos:
                    novos_ids.append(marca)
                    rotulo = "fechada" if i["fechado"] else "com restrição"
                    urgentes.append({"texto": f"{v['rodovia']} {rotulo}: {i['texto'][:180]}",
                                     "mapa": i.get("mapa"), "extra": i["texto"],
                                     "grave": bool(i["fechado"])})
    cor_kil = (kil or {}).get("cor", "")
    if cor_kil in ("ORANGE", "RED") and estado.get("kilauea_cor") not in ("ORANGE", "RED"):
        urgentes.append({"texto": f"Kilauea subiu para {cor_kil}: fonte de lava ativa. "
                                  f"Detalhe no monitor do vulcao.", "mapa": None, "extra": ""})
    for dec in d["decisoes"]:
        if dec["veredito"] == "ruim":
            marca = "dec:" + dec["id"] + ":" + dec["dia"]
            if marca not in vistos:
                novos_ids.append(marca)
                urgentes.append({"texto": f"{dec['titulo']} ({dec['dia'][8:10]}/"
                                          f"{dec['dia'][5:7]}): {dec['motivo'][:160]}",
                                 "mapa": dec.get("mapa"), "extra": ""})
    # Mudanca de roteiro nova (plano B, noite trocada, vulcao): uma vez cada.
    for m in d.get("mudancas", []):
        marca = f"mud:{m['id']}:{m['dia']}:{m['gravidade']}"
        if marca not in vistos:
            novos_ids.append(marca)
            rot = {"troca": "MUDAR ROTEIRO", "dica": "Sugestao do dia"}.get(m["gravidade"], "Ajuste")
            urgentes.append({"texto": f"{rot} {m['dia'][8:10]}/{m['dia'][5:7]}, {m['titulo']}: "
                                      f"{m['motivo']} {m['plano']}".strip(),
                             "mapa": None, "extra": ""})

    # ---- lembrete de reserva: na vespera e no dia em que a janela abre, uma
    # vez cada. Reserva perdida nao tem conserto, entao vai como urgente.
    hoje_brt = agora.astimezone(BRT).strftime("%Y-%m-%d")
    amanha_brt = (agora.astimezone(BRT) + timedelta(days=1)).strftime("%Y-%m-%d")
    lembretes = []
    for r in RESERVAS:
        if r["abre"]:
            lembretes.append((r["abre"], f"{r['nome']}: {r['quando']}. {r['nota']}", r["url"]))
    for dia_l, texto_l, url_l in lembretes:
        quando_l = "hoje" if dia_l == hoje_brt else "amanhã" if dia_l == amanha_brt else ""
        marca = f"rs:{dia_l}:{quando_l}:{_marca(texto_l)}"
        if quando_l and marca not in vistos:
            novos_ids.append(marca)
            urgentes.append({"texto": f"Reserva, {quando_l}: {texto_l} {url_l}",
                             "mapa": None, "extra": ""})

    # ---- desenha e publica os mapas. Redesenha so o que mudou, mais o que
    # vai ser enviado agora (o Telegram recebe a imagem em bytes, e nao pela
    # URL, porque o PythonAnywhere as vezes serve arquivo pela metade logo
    # depois do upload).
    enviar = {u["mapa"] for u in urgentes if u["mapa"]} if urgentes else \
        {k for k in mapas if k.startswith("resumo_")}
    anterior = estado.get("mapas") or {}
    publicados, imagens = {}, {}
    if mapas and not so_local:
        limpa_mapas_pa(set(mapas))
    try:
        import _mapa
        print(f"mapas: {len(mapas)} (fonte {_mapa.nome_fonte()})")
        for mid, m in mapas.items():
            mudou = anterior.get(mid) != m["hash"]
            if mudou or mid in enviar or so_local:
                try:
                    imagens[mid] = _mapa.renderiza(m["spec"])
                except Exception as e:  # noqa: BLE001
                    print(f"aviso: mapa {mid} nao desenhou ({e})")
                    continue
            if so_local:
                MAPAS_LOCAL.mkdir(exist_ok=True)
                (MAPAS_LOCAL / f"{mid}.jpg").write_bytes(imagens[mid])
                publicados[mid] = m["hash"]
            elif mudou:
                if upload_pa(imagens[mid], f"mapas/{mid}.jpg"):
                    publicados[mid] = m["hash"]
            else:
                publicados[mid] = m["hash"]
    except ImportError as e:
        print(f"AVISO: Pillow ausente, avisos sem mapa ({e})")

    def url_mapa(mid, absoluta=False):
        if mid not in publicados:
            return ""
        return (LINK_SITE if absoluta else "") + f"mapas/{mid}.jpg?v={publicados[mid]}"

    for v in vias:
        for i in v["itens"]:
            if i.get("mapa"):
                i["mapa_url"], i["mapa_link"] = url_mapa(i["mapa"]), mapas[i["mapa"]]["link"]
    for a in alertas:
        if a.get("mapa"):
            a["mapa_url"], a["mapa_link"] = url_mapa(a["mapa"]), mapas[a["mapa"]]["link"]
    for perna in ROTEIRO:
        mid = "trajeto_" + ROTA_DO_DIA.get(perna["dia"], "")
        perna["mapa_url"] = url_mapa(mid)
        perna["mapa_link"] = mapas[mid]["link"] if mid in mapas else ""

    def legenda(mid, extra=""):
        m = mapas[mid]
        partes = [f"<b>{html_mod.escape(m['spec']['titulo'])}</b>"]
        if m["spec"].get("subtitulo"):
            partes.append(html_mod.escape(m["spec"]["subtitulo"]))
        if extra:
            partes.append("<i>" + html_mod.escape(extra[:320]) + "</i>")
        links = []
        if m.get("link"):
            links.append(f'<a href="{m["link"]}">Abrir no Google Maps</a>')
        links.append(f'<a href="{LINK_SITE}">Painel</a>')
        partes.append(" · ".join(links))
        return "\n\n".join(partes)

    corpo = resumo_texto(d)
    print("\n" + corpo + "\n")

    # A rodada agora e de hora em hora, para o aviso chegar cedo; o resumo
    # completo continua saindo a cada HORAS_RESUMO, senao seriam 24 por dia.
    resumo_devido = forca
    try:
        resumo_devido = resumo_devido or (agora - datetime.fromisoformat(
            estado["resumo_utc"])).total_seconds() >= HORAS_RESUMO * 3600
    except Exception:  # noqa: BLE001
        resumo_devido = True
    enviou_resumo = False

    if "--sem-avisar" in sys.argv:
        print("--sem-avisar: nada enviado")
    elif urgentes:
        grave = True        # 15/11/2026: nenhum aviso chega em silencio
        for u in urgentes:
            u["grave"] = True
        titulo = "Honeymoon: " + urgentes[0]["texto"][:60]
        anexo = next((url_mapa(u["mapa"], True) for u in urgentes if u["mapa"] and url_mapa(u["mapa"])), "")
        textos = "\n".join(u["texto"] for u in urgentes)
        inteiro = textos + ("\n\n" + corpo if resumo_devido else "")
        enviou_resumo = resumo_devido
        push_ntfy(titulo, inteiro, prioridade="high" if grave else "default",
                  tags="warning", anexo=anexo)
        # O Telegram recusa (400) mensagem acima de 4096 caracteres: com 13 avisos
        # novos de uma vez, em 14/11/2026, o texto unico nao foi entregue.
        for n, parte in enumerate(_partes_telegram(inteiro)):
            push_telegram(titulo if n == 0 else "Honeymoon, continuação", parte,
                          urgente=(n == 0 and grave))
        for u in urgentes:
            if u["mapa"] in imagens:
                push_telegram_foto(imagens[u["mapa"]], legenda(u["mapa"], u["extra"]),
                                   urgente=u.get("grave", True))
    elif not resumo_devido:
        print("sem aviso novo e resumo ainda fresco: nada enviado")
    else:
        enviou_resumo = True
        for n, parte in enumerate(_partes_telegram(corpo)):
            push_telegram(f"Honeymoon, faltam {dias_para} dias" if n == 0
                          else "Honeymoon, continuação", parte, urgente=False)
        for mid in sorted(enviar):
            if mid in imagens:
                push_telegram_foto(imagens[mid], legenda(mid), urgente=False)

    from _pagina import monta
    html, js = monta(d)
    (AQUI / "index.html").write_text(html, encoding="utf-8")
    print(f"pagina gerada: {len(html)//1024} KB")

    if not so_local:
        # valida o JS antes de publicar: aspas aninhadas dentro de string JS ja
        # derrubaram paginas inteiras sem avisar
        import shutil
        import subprocess
        if shutil.which("node"):
            jf = AQUI / "state" / "_check.js"
            jf.write_text(js, encoding="utf-8")
            r = subprocess.run(["node", "--check", str(jf)], capture_output=True, text=True)
            jf.unlink(missing_ok=True)
            if r.returncode != 0:
                print("ERRO: JS invalido, NAO publiquei:\n" + r.stderr[:800])
                return 2
            print("JS validado pelo node")
        else:
            print("aviso: node ausente, JS nao validado")
        if not upload_pa(html):
            return 3
        # Contrato pequeno para o indice em /home/. O indice roda no Mac e a copia
        # local deste repo NAO recebe os commits do Actions, entao ler o state/
        # local daria numero velho. Estes arquivos sao opcionais: falha aqui nao
        # derruba a rodada.
        from _pagina import FAVICON
        from urllib.parse import unquote
        upload_pa(json.dumps(resumo_indice(d), ensure_ascii=False,
                             separators=(",", ":")), "resumo.json")
        upload_pa(unquote(FAVICON.split(",", 1)[1]), "favicon.svg")
        # o app instalavel (manifesto, icones e o service worker do modo sem internet)
        for arq in ("manifest.json", "sw.js", "icon-192.png", "icon-512.png", "icon-maskable-512.png"):
            try:
                with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", arq), "rb") as f:
                    upload_pa(f.read(), arq)
            except OSError as e:
                print(f"aviso: app/{arq} nao publicado ({e})")
        hist = historico_cambio()
        if hist:
            upload_pa(json.dumps(hist, separators=(",", ":")), "cambio_hist.json")
        estado["mapas"] = publicados

    estado.update({
        "rodada_utc": agora.isoformat(timespec="seconds"),
        "kilauea_cor": cor_kil,
        "vistos": sorted(vistos | set(novos_ids))[-400:],
        "dias_para": dias_para,
    })
    if enviou_resumo:
        estado["resumo_utc"] = agora.isoformat(timespec="seconds")
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding="utf-8")
    hist = _le(HIST, [])
    hist.append({"utc": agora.isoformat(timespec="seconds"), "dias_para": dias_para,
                 "kilauea": cor_kil, "avisos": len(alertas),
                 "urgentes": len(urgentes)})
    HIST.write_text(json.dumps(hist[-500:], ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
