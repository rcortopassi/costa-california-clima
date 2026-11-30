"""Fotos de restaurantes e hoteis (30/11/2026): a imagem de capa do proprio site
(og:image), o logo do site, ou uma foto da Wikimedia Commons. Cada uma foi
conferida a olho numa folha de contato antes de entrar aqui; sem foto boa, fica
so o mapa. Carros usam o artigo do modelo na Wikipedia."""

RESTAURANTES = {
    "Chipotle": "https://www.chipotle.com/content/dam/chipotle/pages/farm-to-foil/lifestyle-burrito-with-guac.jpg",
    "Brophy Bros": "https://irp.cdn-website.com/c80c43cd/dms3rep/multi/opt/brophy-bros-share-4e42a02f-1920w.jpg",
    "Passionfish": "https://passionfish.net/wp-content/uploads/2025/03/cropped-@PassionfishPG-2-180x180.png",
    "Monterey's Fish House": "https://montereyfishhouse.com/wp-content/uploads/2016/06/MontereysFishHouseLogo2.png",
    "Mortensen's Danish Bakery": "https://mortensensbakery.com/wp-content/uploads/2020/12/Home-Page-Feature-Image-1.jpeg",
    "Musubi Cafe Iyasume": "https://iyasumehawaii.com/wp-content/uploads/2019/12/a99b6df49d2c72ca8558431212dcf092.png",
    "Liliha Bakery": "https://static.wixstatic.com/media/eac7c2_6af4cda7f7ec42708c713e1dbc551d04%7Emv2.jpg/v1/fill/w_180%2Ch_180%2Clg_1%2Cusm_0.66_1.00_0.01/eac7c2_6af4cda7f7ec42708c713e1dbc551d04%7Emv2.jpg",
    "Leonard's Bakery": "https://leonardshawaii.com/img/malasadaslide04-575x343.jpg",
    "Heavenly Island Lifestyle": "https://irp.cdn-website.com/fa17364f/dms3rep/multi/Heavenly-Island-Lifestyle-Waikiki-Locomoco.jpg",
    "Island Vintage Coffee": "https://cdn.shopify.com/s/files/1/1493/2984/files/NVB0221.jpg?v=1605661020",
    "Kalapawai Market": "https://kalapawaimarket.com/icons/icon-512x512.png?v=7e7e55f8638580886c3308c02885d692",
    "Rainbow Drive-In": "https://static.wixstatic.com/media/a7e8ea_6f575ff628a04762aa41e6508f5bc350~mv2.png/v1/fill/w_112,h_35,al_c,q_85,usm_0.66_1.00_0.01,enc_avif,quality_auto/Rainbows%20Rainbow%20Logo%20No%20Shadow%20No%20background_edited.png",
    "Hilo Bay Cafe": "https://hilobaycafe.com/wp-content/uploads/2020/12/LogoTransparent.png",
    "Ken's House of Pancakes": "https://www.kenshouseofpancakes.com/images/PICTURES_HP/ALOHA_HP.jpg",
    "The Rim, na Volcano House": "https://hawaiivolcanohouse.com/wp-content/uploads/2023/10/volcano-house-home-doorstep-adventures-02-5cfeab057f312.jpg",
    "Big Island Brewhaus": "https://bigislandbrewhaus.com/wp-content/uploads/2020/04/bib-fb.jpg",
    "Café 100": "https://cafe100.com/wp-content/uploads/2016/07/Cafe100_LocoLogo.png",
    "Island Lava Java": "https://static.spotapps.co/website_images/ab_websites/527803_website_v1/shared_image.jpg",
    "Umekes Fish Market Bar & Grill": "https://umekes.com/images/branding/share.jpg",
    "Kona Brewing Hawaii": "https://konabrewinghawaii.com/assets/images/_1200x630_fit_center-center_82_none/kona-social-preview.jpg?mtime=1755544752",
    "République": "https://republiquela.com/wp-content/uploads/2026/06/republique-hamachi-crudo.jpg",
    "Grand Central Market": "https://grandcentralmarket.com/favicon.ico?v=1.01",
    "Versailles": "https://versaillescubanfood.com/wp-content/uploads/2018/12/Complete-Logo.png",
    "La Bicyclette": "https://thumb.wikimedia.org/wikipedia/commons/thumb/6/6e/La_Bicyclette_-_2018_-_Stierch_01.jpg/960px-La_Bicyclette_-_2018_-_Stierch_01.jpg",
    "Giovanni's Shrimp Truck": "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/8a/Giovannis_shrimp_truck_Oahu_Hawaii_Photo_Don_Ramey_Logan.jpg/960px-Giovannis_shrimp_truck_Oahu_Hawaii_Photo_Don_Ramey_Logan.jpg",
    "Aha ʻAina, réveillon no PIKO": "https://www.outrigger.com/globalassets/outrigger/images/resorts--hotels/hawaii/outrigger-kona-resort--spa/ocean-activities/snorkel/outrigger-kona-resort-and-spa-snorkel-5.jpg"
}

HOTEIS = {
    "The Ambassador Hotel Waikiki": "https://symphony.cdn.tambourine.com/_fusion/the-ambassador-waikiki/media/ambassadorwaikiki-gallery-35-689f3e3ed34cb.jpg",
    "Hilo Hawaiian Hotel": "https://www.castleresorts.com/assets/og-image.jpg",
    "Outrigger Kona Resort & Spa": "https://www.outrigger.com/globalassets/outrigger/images/resorts--hotels/hawaii/outrigger-kona-resort--spa/ocean-activities/snorkel/outrigger-kona-resort-and-spa-snorkel-5.jpg",
    "Gosby House Inn": "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/11/Gosby_House_Inn_sign.jpg/960px-Gosby_House_Inn_sign.jpg"
}

# carro do dia: (dia, hora) -> artigo da Wikipedia com a foto do modelo
CARROS = {
    ("2026-12-22", "09:00"): "Nissan Rogue", ("2026-12-24", "13:00"): "Nissan Rogue",
    ("2026-12-27", "10:00"): "Nissan Versa", ("2026-12-28", "10:00"): "Nissan Versa",
    ("2026-12-28", "16:00"): "Jeep Wrangler (JL)", ("2027-01-04", "14:00"): "Jeep Wrangler (JL)",
}
