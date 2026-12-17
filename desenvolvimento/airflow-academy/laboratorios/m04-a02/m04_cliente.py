def coletar(buscar_pagina, max_paginas=100, max_registros=10000):
    pagina, vistas, registros = 1, set(), []
    while pagina is not None:
        if type(pagina) is not int or pagina < 1 or pagina in vistas:
            raise ValueError("Cursor invalido ou repetido")
        if len(vistas) >= max_paginas:
            raise ValueError("Limite de paginas excedido")
        vistas.add(pagina)
        payload = buscar_pagina(pagina)
        if not isinstance(payload, dict) or "next_page" not in payload:
            raise ValueError("Contrato de pagina invalido")
        itens = payload.get("items")
        if not isinstance(itens, list):
            raise ValueError("items precisa ser lista")
        if len(registros) + len(itens) > max_registros:
            raise ValueError("Limite de registros excedido")
        registros.extend(itens)
        pagina = payload.get("next_page")
    return registros
