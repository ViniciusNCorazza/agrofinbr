"""Reviewed PAM categories and sales units shared by the dashboard and the farm guide."""

# Keep the original codes and units of saved plans.
GUIDED = {"soja": "2713", "milho": "2711", "cafe": "31619", "canephora": "31620",
          "trigo": "2716", "arroz": "2692", "feijao": "2702", "sorgo": "2714",
          "mandioca": "2708", "cana": "2696", "aveia": "2693", "cevada": "2699",
          "laranja": "2733", "canola": "83384", "girassol": "109179", "mamona": "2707"}

# No generic coffee total alongside the two species, no superseded series.
# One code per physical product. Labels and annual/perennial flags come from Painel.
KG_CROPS = {
    "abacate": "2717", "abobora": "83374", "acai": "45981", "acerola": "83385",
    "alface": "83375", "algodao_caroco": "2689", "alho": "2690", "amendoim": "2691",
    "azeitona": "2719", "banana": "2720", "batata_doce": "2694", "batata_inglesa": "2695",
    "borracha": "2721", "cacau": "2722", "caqui": "2724", "castanha_caju": "2725",
    "cebola": "2697", "cenoura": "83381", "chuchu": "83379", "cupuacu": "83386",
    "dende": "2728", "erva_mate": "2729", "fava": "2701", "figo": "2730", "fumo": "2703",
    "gergelim": "83383", "goiaba": "2731", "graviola": "83387", "guarana": "2732",
    "inhame": "83382", "limao": "2734", "maca": "2735", "malva": "2706",
    "mamao": "2736", "manga": "2737", "maracuja": "2738", "milho_verde": "83377",
    "melancia": "2709", "melao": "2710",
    "morango": "83378", "noz": "2740", "palmito": "90001", "pera": "2741",
    "pessego": "2742", "pimenta_reino": "2743", "pimentao": "83376", "repolho": "83380",
    "sisal": "2744", "tangerina": "2745", "tomate": "2715", "triticale": "109180",
    "urucum": "2747", "uva": "2748",
}
GUIDED.update(KG_CROPS)
