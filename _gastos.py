"""Gastos da viagem que ainda vao sair do bolso (pedido de 30/11/2026).

So entra o que NAO foi pago pela agencia: hotel, carro, voos e os ingressos
emitidos (Diamond Head, Pearl Harbor, jardim botanico) ja estao pagos.
tipo: 'certo' (valor fechado: taxa, ingresso, reserva), 'estimado' (refeicao,
gasolina, transporte) ou 'opcional' (passeio ainda nao decidido).
As refeicoes vem de monitor.REFEICOES (preco para os dois, com taxa e gorjeta).
Quando o Rafael disser que pagou algo, tirar daqui.
"""

ORDEM_CAT = ["Compras", "Hotéis: taxas no local", "Bagagem", "Estacionamento", "Gasolina", "Ingressos e passeios",
             "Refeições", "Transporte local", "Gorjetas e extras"]

NOTA = ("Valores em dólar para os dois, com imposto e gorjeta. Hotel, carros (com seguro, "
        "taxas e segundo motorista), voos e os ingressos já emitidos foram pagos à agência e "
        "não entram. Gasolina calculada pela distância do roteiro a US$ 5,50 o galão.")


def g(dia, cat, item, usd, tipo="certo", nota=""):
    return {"dia": dia, "cat": cat, "item": item, "usd": usd, "tipo": tipo, "nota": nota}


# O que so se paga em dinheiro vivo (o resto vai no cartao da Wise).
# Sacar uma vez so, no primeiro dia, em notas de 1, 5 e 10: cada saque em caixa
# americano costuma ter tarifa do banco dono do caixa.
DINHEIRO = [
    ("Gorjeta da camareira", "US$ 5 por noite, 16 noites", 80),
    ("Ofertório nas missas", "Cerca de US$ 5 por missa, 17 dias", 85),
    ("Gorjetas de shuttle, carregadores e valet", "US$ 2 a 5 por vez", 40),
    ("Musubi Cafe Iyasume", "Só aceita dinheiro (jantar de 24/12 e café de 26/12)", 35),
    ("Ônibus e trocados", "TheBus US$ 3, máquinas de estacionamento, barracas", 20),
]


FIXOS = [
    # ---- hoteis: taxas cobradas na saida (vouchers do Meu Agente, 30/11/2026)
    g("2026-12-28", "Hotéis: taxas no local", "Resort fee do Ambassador, 4 noites", 188,
      nota="O voucher diz US$ 180 pela estadia, mais imposto. Cobrado no checkout."),
    g("2027-01-04", "Hotéis: taxas no local", "Resort fee do Outrigger Kona, 4 noites", 174,
      nota="O voucher diz US$ 166,20 não incluídos na diária, mais imposto."),
    # ---- bagagem despachada (30/11/2026). Pelos bilhetes: internacionais (Economy) e
    # AA 143 e AA 58 (Main Plus) ja incluem 1 mala por pessoa. AS 1072 (Main): nao inclui.
    g("2026-12-28", "Bagagem", "Mala despachada no AS 1072, Honolulu a Hilo, 2 malas", 60, "estimado",
      "O bilhete confirma: tarifa Main, sem mala. Cerca de US$ 30 por mala no balcão. Internacionais, "
      "AA 143 e AA 58 já incluem 1 mala por pessoa."),
    # ---- estacionamento
    g("2026-12-27", "Estacionamento", "Valet do Ambassador, 1 noite", 51,
      nota="Só a noite de 27/12, a única com carro em Oʻahu."),
    g("2026-12-27", "Estacionamento", "Hanauma Bay", 3),
    g("2026-12-31", "Estacionamento", "Outrigger Kona, 4 noites", 126,
      nota="US$ 30 por noite mais imposto (site do Outrigger)."),
    g("2026-12-30", "Estacionamento", "Hilo Hawaiian, 3 noites", 45, "estimado",
      "O voucher não traz o valor; conferir no check-in."),
    g("2026-12-30", "Ingressos e passeios", "Akaka Falls", 20,
      nota="US$ 5 por pessoa mais US$ 10 de estacionamento, só no cartão (site do parque estadual)."),
    g("2027-01-02", "Estacionamento", "Kahaluʻu Beach Park", 12, nota="US$ 12 por 4 horas para não residente."),
    g("2027-01-03", "Ingressos e passeios", "Hāpuna ou Kua Bay", 20,
      nota="US$ 5 por pessoa mais US$ 10 de estacionamento, só no cartão."),
    g("2026-12-29", "Ingressos e passeios", "Aluguel de máscara e snorkel em Hilo, 2 pessoas", 30, "opcional",
      "Só no Plano B de Hilo (Carlsmith e Richardson). Cerca de US$ 15 por pessoa por 24 horas."),
    # ---- gasolina (Alamo entrega cheio e cobra se nao voltar cheio)
    g("2026-12-24", "Gasolina", "Nissan Rogue, Los Angeles e costa", 150, "estimado",
      "Cerca de 1.300 km, 28 milhas por galão."),
    g("2026-12-28", "Gasolina", "Nissan Versa em Oʻahu", 30, "estimado",
      "Cerca de 200 km no dia 27/12; devolver cheio no aeroporto."),
    g("2027-01-04", "Gasolina", "Jeep Wrangler na Big Island", 200, "estimado",
      "Cerca de 1.000 km, 18 milhas por galão; Mauna Kea gasta mais."),
    # ---- ingressos e passeios do roteiro, ainda nao pagos
    g("2026-12-22", "Ingressos e passeios", "El Matador State Beach", 10, nota="Por carro."),
    g("2026-12-23", "Ingressos e passeios", "17-Mile Drive", 12.25, nota="Por carro."),
    g("2026-12-23", "Ingressos e passeios", "Point Lobos", 10, nota="Por carro."),
    g("2026-12-27", "Ingressos e passeios", "Hanauma Bay, 2 ingressos", 50,
      nota="Ainda não comprado: a venda para 27/12 abre em 25/12 às 7h do Havaí e é com vocês, no site."),
    g("2026-12-26", "Gorjetas e extras", "Protetor solar mineral, 8 tubos", 60, "estimado",
      "Equate Baby Zinc FPS 50, US$ 6,88 o tubo de 89 ml, mais imposto; um na ABC Store."),
    # ---- transporte sem carro
    g("2026-12-26", "Transporte local", "Aplicativo: Diamond Head e Pearl Harbor", 90, "estimado",
      "Ida e volta ao Diamond Head (US$ 15 cada) e ida e volta a Pearl Harbor com o almoço em Kalihi."),
    g("2026-12-26", "Transporte local", "Aplicativo: desvio até a Best Buy de Iwilei", 20, "estimado",
      "Parada na volta de Pearl Harbor para comprar o iPhone."),
    g("2026-12-21", "Transporte local", "Aplicativo: Chipotle, missa na USC e volta ao hotel", 75, "estimado",
      "Do LAX ao hotel o transfer é gratuito. Três corridas; a da USC tem 20 km para cada lado."),
    g("2026-12-24", "Transporte local", "Aplicativo do aeroporto de Honolulu a Waikiki", 45, "estimado",
      "Cerca de 15 km; o hotel não tem transfer."),
    # Hawaii Volcanoes National Park: entrada ja comprada (Rafael, 17/12/2026).
    g("2026-12-26", "Compras", "iPhone Air 256 GB branco, Best Buy de Iwilei", 1047,
      nota="US$ 999,99 mais 4,712% de imposto de Honolulu (Best Buy, 18/12/2026; na Apple é US$ 1.099). "
           "Desbloqueado; levar o passaporte."),
    g("2026-12-27", "Transporte local", "Aplicativo até a Alamo do centro", 12, "estimado"),
    g("2027-01-05", "Transporte local", "Aplicativo em Los Angeles e até o LAX", 140, "estimado",
      "Venice, Santa Monica, Versailles, hotel e aeroporto: cerca de sete corridas."),
    # ---- gorjetas e extras
    g("2026-12-21", "Gorjetas e extras", "Camareira, 16 noites", 80, "estimado",
      "US$ 5 por noite, deixados no quarto."),
    g("2026-12-21", "Gorjetas e extras", "Shuttle, carregadores e valet", 40, "estimado"),
    g("2026-12-21", "Gorjetas e extras", "Ofertório nas missas, 17 dias", 85, "estimado",
      "Em dinheiro."),
    # ---- opcionais (ainda nao decididos)
]


def itens(refeicoes):
    out = list(FIXOS)
    for r in refeicoes:
        if r.get("preco"):
            out.append(g(r["dia"], "Refeições", r["ref"] + ": " + r["nome"], r["preco"],
                         "certo" if r.get("reserva") else "estimado",
                         "Reservado" if r.get("reserva") else ""))
    return out
