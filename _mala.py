"""Sugestao de bagagem (30/11/2026), feita pelo clima e pelo roteiro.

Regras do Rafael: nada de roupa demais; um casaco so, porque a segunda pele
ja esquenta. Conta com uma lavagem no meio da viagem (por volta de 27/12, em
Waikiki, ou em 01/01, em Kona). Bagagem: 1 mala despachada por pessoa no AA 143
(Main Plus); nos voos entre ilhas (AS 1072) e na volta de Kona (AA 58), conferir.
"""

CLIMA = [
    ("Califórnia, 21 a 24/12 e 04 a 06/01", "6 a 17 °C, vento no litoral e chance de chuva. "
     "Manhã fria em Bixby e na estrada de madrugada do dia 24 (saída às 4h)."),
    ("Waikiki e Kona", "22 a 28 °C, sol forte e pancadas curtas. Praia e snorkel."),
    ("Hilo", "19 a 26 °C e a cidade mais chuvosa dos EUA: chuva quase todo dia, rápida. "
     "Mar a uns 24 °C para o snorkel do dia 29."),
    ("Parque dos vulcões, 1.200 m", "Passagem de dia em 31/12, a caminho de Kona: 10 a 18 °C, garoa e névoa. "
     "Só se houver erupção a visita vira noturna, com uns 8 °C."),
    ("Cume do Mauna Kea, 4.200 m", "−2 a 3 °C no poente, com vento forte (sensação de −10 °C). "
     "É o único momento que pede todas as camadas juntas."),
    ("Missa todo dia, Natal, La Bicyclette e réveillon", "Uma roupa um pouco melhor, que sirva "
     "para a igreja e para os jantares."),
]

CAMADAS = ("Para o frio, tudo funciona em camadas, e o casaco é um só: segunda pele (blusa e "
           "calça) + fleece ou moletom + o casaco, corta-vento e impermeável, com capuz. Na "
           "Califórnia basta o casaco por cima de uma camiseta; no Mauna Kea vai tudo junto, com "
           "gorro e luvas.")

# (item, quantidade, nota)
RAFAEL = [
    ("Camisetas", "7", "2 delas de tecido dry-fit, para trilha e avião"),
    ("Camisas polo ou de botão, manga curta", "2", "missa e jantares"),
    ("Camisa de botão, manga longa", "1", "La Bicyclette, Natal e réveillon"),
    ("Calça jeans", "1", ""),
    ("Calça leve (chino ou social)", "1", "missa e jantares"),
    ("Calça de trilha leve", "1", "pode ser a do avião"),
    ("Bermudas", "3", ""),
    ("Sungas ou shorts de banho", "2", ""),
    ("Camisa UV de manga longa", "1", "snorkel; poupa protetor"),
    ("Segunda pele, blusa e calça", "1", ""),
    ("Fleece ou moletom", "1", ""),
    ("Casaco corta-vento impermeável", "1", "o único casaco"),
    ("Cuecas", "9", ""),
    ("Meias", "8", "2 pares grossos para o Mauna Kea"),
    ("Pijama", "1", ""),
    ("Tênis de caminhada", "1", "Diamond Head, Akaka, Nāhuku; vai no pé no avião"),
    ("Sapato ou mocassim", "1", "missa e jantares"),
    ("Chinelo", "1", ""),
    ("Cinto, boné, óculos de sol", "", ""),
]

CECI = [
    ("Blusas e camisetas", "7", "2 de tecido leve que seque rápido"),
    ("Vestidos", "3", "um para Natal e missa, um para o réveillon, um de praia"),
    ("Saia midi", "1", "igreja e jantares"),
    ("Calça jeans", "1", ""),
    ("Calça leve ou pantalona", "1", ""),
    ("Legging ou calça de trilha", "1", "pode ser a do avião"),
    ("Shorts", "3", ""),
    ("Biquínis ou maiôs", "2", "e uma saída de praia"),
    ("Camisa UV de manga longa", "1", "snorkel"),
    ("Segunda pele, blusa e calça", "1", ""),
    ("Cardigã ou fleece", "1", ""),
    ("Casaco corta-vento impermeável", "1", "o único casaco"),
    ("Xale ou lenço", "1", "ombros na igreja e vento à noite"),
    ("Lingerie", "9", ""),
    ("Meias", "6", "2 pares grossos para o Mauna Kea"),
    ("Pijama", "1", ""),
    ("Tênis de caminhada", "1", "vai no pé no avião"),
    ("Sandália ou sapatilha", "1", "missa e jantares"),
    ("Chinelo", "1", ""),
    ("Chapéu e óculos de sol", "", ""),
]

DOIS = [
    ("Gorro e luvas, um par de cada por pessoa", "", "Mauna Kea; ocupam pouco"),
    ("Lanterna de cabeça com luz vermelha", "1", "estrelas na VIS e a cratera à noite, se houver erupção"),
    ("Protetor solar mineral (só óxido de zinco ou dióxido de titânio)", "8 tubos de 89 ml",
     "Equate Baby Zinc FPS 50, US$ 6,88 no Walmart. Comprar lá: no Brasil o mineral custa 5 vezes "
     "mais. Um tubo na ABC Store de Waikiki em 24/12 e o resto no Walmart da Keʻeaumoku em 26/12. "
     "A Big Island só aceita mineral"),
    ("Garrafa de água reutilizável", "2", ""),
    ("Binóculo", "1", "baleias-jubarte em Kohala (03/01) e no mar de Kona"),
    ("Mochila pequena de dia", "1", "em Pearl Harbor não entra bolsa: só carteira e celular"),
    ("Guarda-chuva pequeno", "1", "Hilo"),
    ("Saco estanque ou zip para o celular", "1", "praia e snorkel"),
    ("Adaptador de tomada americana", "2", "o plugue brasileiro não entra"),
    ("Carregadores e bateria externa", "", "bateria vai na bagagem de mão"),
    ("Remédios de uso pessoal", "", ""),
    ("Necessaire com repelente", "", ""),
]

DOCUMENTOS = [
    ("Passaportes com o visto americano", "", ""),
    ("CNH física e cartão de crédito físico da Ana Cecília", "", "motorista principal nas três locadoras: caução no cartão dela; CNH digital ou cópia não é aceita"),
    ("CNH física do Rafael", "", "segundo motorista"),
    ("Cartão virtual da Wise no Google Wallet do celular", "", "pagar por aproximação (Best Buy, lojas, restaurantes); conferir antes o limite no app"),
    ("Documento com foto da Ana Cecília", "", "titular do passe do parque dos vulcões"),
    ("Cartão da Wise e US$ 300 em notas de 1, 5 e 10", "", "gorjetas, ofertório e o Musubi"),
    ("Comprovantes baixados no celular", "", "pasta do Drive disponível off-line"),
]


# Protetor solar (30/11/2026): comprar nos EUA (cerca de 5 vezes mais barato que o
# mineral no Brasil). Big Island so aceita mineral; o Havai todo proibe oxibenzona e
# octinoxato.
PROTETOR = {
    "principal": ("Equate Baby Zinc SPF 50", "Walmart · tubo de 3 fl oz (89 ml) · US$ 6,88",
                  "Marca própria do Walmart, com \"Zinc\" e \"Mineral\" em destaque na frente. "
                  "Levar 7 ou 8 tubos para os dois."),
    "alternativas": [
        ("Coppertone Pure & Simple", ""),
        ("Neutrogena Pure & Free (Baby)", ""),
        ("Blue Lizard Sensitive ou Mineral", ""),
        ("Banana Boat Simply Protect Mineral ou Baby Mineral", ""),
        ("Raw Elements, Mama Kuleana ou Little Hands Hawaii", "marcas havaianas, na ABC Store; mais caras"),
    ],
    "onde": "Um tubo numa ABC Store de Waikiki em 24/12 à noite (o Walmart fecha cedo na véspera e "
            "não abre no Natal); o resto no Walmart da Keʻeaumoku St, em Honolulu, em 26/12. Há "
            "Walmart também em Hilo e em Kona.",
    "conferir": "Virar o frasco: no quadro \"Drug Facts\", em \"Active ingredients\", só pode "
                "aparecer Zinc Oxide e/ou Titanium Dioxide. Se aparecer oxybenzone, octinoxate, "
                "avobenzone, homosalate, octisalate ou octocrylene, é químico e não serve. \"Reef "
                "safe\" sozinho não garante nada.",
    "pergunta": "Where is the mineral sunscreen? Zinc only, SPF 50.",
}
