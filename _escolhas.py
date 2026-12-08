"""Dias com duas versoes para o casal escolher (bloco "opc" do cartao do dia).
Formato igual ao da chave "opcoes" das pernas: paradas = (hora, nome, artigo da
Wikipedia para a foto, texto); comum = (hora, nome, artigo, foto direta ou nome
do restaurante em _fotos, texto)."""

OPCOES = {
  "2027-01-05": {
    "titulo": "Sol ou chuva: as duas versões do último dia",
    "intro": "A opção 1 é o plano do dia, com tempo firme. Se a previsão da véspera der "
             "chuva, vale a opção 2. O café, a missa, o almoço e o jantar são os mesmos.",
    "lista": [
      {"nome": "Opção 1, com tempo firme: Venice e Santa Monica",
       "resumo": "O dia inteiro ao ar livre, a pé e de aplicativo, terminando com o pôr do "
                 "sol no píer.",
       "paradas": [
         ("10:00", "Calçadão e canais de Venice", "Venice Canal Historic District",
          "Do Gjusta, a pé até o calçadão da praia, com os artistas de rua e a pista de "
          "skate, e depois os canais, com as pontes e as casas à beira d'água. 1h45."),
         ("14:30", "Abbot Kinney e Salt & Straw", "Abbot Kinney Boulevard",
          "A rua de lojas, galerias e cafés de Venice, na saída do Gjelina, com o sorvete "
          "do Salt & Straw. 1h15."),
         ("16:00", "Píer de Santa Monica", "Santa Monica Pier",
          "A roda-gigante sobre o mar e o fim da Rota 66, no pôr do sol das 16h58. "
          "15 min de aplicativo desde a Abbot Kinney."),
       ],
       "ganha": "Praia, canais e o poente no píer, que são o motivo do dia.",
       "perde": "Nada. É o plano principal."},
      {"nome": "Opção 2, se chover: Abbot Kinney e Getty Center",
       "resumo": "A manhã fica curta e coberta, e a tarde vai para o museu, no lugar do "
                 "calçadão e do píer.",
       "paradas": [
         ("10:15", "Lojas da Abbot Kinney", "Abbot Kinney Boulevard",
          "As mesmas lojas e cafés, agora de manhã, entrando e saindo entre uma pancada e "
          "outra. Do Gjusta são 10 min a pé ou 5 de aplicativo."),
         ("14:45", "Getty Center", "",
          "Museu gratuito no alto do morro: pintura europeia, com os Lírios de Van Gogh, "
          "os prédios brancos de Richard Meier e a vista da cidade quando a chuva dá "
          "trégua. Terça das 10h às 18h30. Exige reserva gratuita de horário, pelo site. "
          "30 a 40 min de aplicativo desde o Gjelina; ficar até 17h45.",
          "https://upload.wikimedia.org/wikipedia/commons/5/50/Getty_Center_Central_Fountain.jpg"),
       ],
       "ganha": "Um programa inteiro debaixo de teto, sem perder nenhum restaurante.",
       "perde": "O calçadão, os canais e o píer de Santa Monica. O jantar no Versailles "
                "passa para as 18h30 e o aplicativo do dia sobe cerca de US$ 30."},
    ],
    "comum_titulo": "Igual nas duas opções",
    "comum": [
      ("09:00", "Café no Gjusta", "", "",
       "Padaria e delicatéssen num galpão em Venice. Com chuva, pedir mesa na parte coberta."),
      ("12:10", "Missa em St. Monica",
       "St. Monica Catholic Church (Santa Monica, California)", "",
       "Em Santa Monica, a 15 min de aplicativo de Venice."),
      ("13:15", "Almoço no Gjelina", "", "",
       "Pizzas de forno a lenha e pratos para dividir, na Abbot Kinney. Mesa para 2 reservada pela agência."),
      ("18:00", "Jantar no Versailles", "", "",
       "Cubano, por ordem de chegada. Depois, hotel e saída para o aeroporto às 22h."),
    ],
    "avisos": [
      "Como decidir: na véspera, olhar o cartão do clima em Venice. Com 50% ou mais de "
      "chance de chuva entre 10h e 17h, vale a opção 2.",
      "Com chuva só de manhã, dá para manter a opção 1 e apenas inverter: lojas da Abbot "
      "Kinney antes da missa, calçadão e canais depois do almoço.",
      "A reserva do Getty Center é gratuita: vale fazer já, para a tarde de 05/01, e "
      "deixar de usar se o tempo firmar. O site avisa que algumas galerias estão fechadas "
      "por reforma.",
    ]},
}
