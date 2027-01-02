"""Previsao de mar para os snorkels (26/12/2026).

Atualizado toda noite (cerca de 20h no Havai) pela avaliacao agendada, com a previsao
olhada na vespera: chave = dia do snorkel. nivel: bom | atencao | ruim.
"""
MAR = {
    "2026-12-27": {
        "nivel": "ruim",
        "texto": "Alerta de mar alto na costa norte: arrebentação de 14 a 18 pés à tarde (20 a 25 de "
                 "manhã), com ondulação de norte-noroeste. Kuilima não está boa para snorkel e virou "
                 "passeio pela areia, no mesmo horário. No North Shore, ver as ondas de longe: não "
                 "entrar na água nem ficar na areia molhada ou nas pedras.",
        "avaliado": "26/12, 20h no Havaí"},
    "2026-12-29": {
        "nivel": "atencao",
        "texto": "Ondulação de norte ainda alta em Hilo: 2,2 m no mar aberto e arrebentação de 8 a 12 pés "
                 "nas costas voltadas ao norte, que é o caso das duas praias. Richardson, mais aberta, "
                 "saiu do roteiro; fica só Carlsmith, das 14h às 16h20, com a maré baixa ajudando o recife. "
                 "Entrar só se o salva-vidas liberar e ficar dentro da lagoa, longe das aberturas do recife.",
        "avaliado": "28/12, 20h no Havaí"},
    "2027-01-01": {
        "nivel": "atencao",
        "texto": "Mar pequeno em Kona: arrebentação de 1 a 3 pés na costa oeste, sem alerta, vento fraco e "
                 "ondulação de norte de 0,7 a 1 m no mar aberto, já em queda. Kahaluʻu, abrigada do norte, está boa. "
                 "Mahaiʻula pega um resto dessa ondulação de norte: roteiro mantido, mas olhar o mar antes e só "
                 "entrar se estiver liso, ficando junto às pedras do lado abrigado, sem salva-vidas.",
        "avaliado": "31/12, 20h no Havaí"},
    "2027-01-02": {
        "nivel": "bom",
        "texto": "Mar calmo em Kona: arrebentação de 1 a 3 pés na costa oeste, sem alerta, quase sem vento e "
                 "ondulação de norte de 0,6 m no mar aberto, que não entra em Kahaluʻu. A baía está boa para o "
                 "snorkel das 9h05 e o roteiro não mudou. Maré baixa perto das 8h15, com água rasa: usar sapatilha, "
                 "não pisar no coral e ficar dentro da baía, sem passar da linha do recife.",
        "avaliado": "01/01, 20h no Havaí"},
}
