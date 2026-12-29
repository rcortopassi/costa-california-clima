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
}
