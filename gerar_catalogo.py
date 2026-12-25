import os
import json
import pandas as pd

# ================= CONFIGURAÇÕES (EDITE AQUI) =================
ARQUIVO_EXCEL = "Base_produtos_Bilaias.xlsx"
PASTA_IMAGENS = "imagens"  # Mude para "" se as fotos estiverem na mesma pasta do script
ARQUIVO_LOGO = "icone.png"
ARQUIVO_SAIDA = "index.html"

# Coloque seus links reais aqui:
LINK_WHATSAPP = "https://wa.me/556792642232"
LINK_INSTAGRAM = "https://www.instagram.com/bilaias_crochet/?hl=pt-br"
# ==============================================================

def formatar_moeda(valor):
    if pd.isna(valor) or str(valor).strip() == "":
        return None
    if isinstance(valor, (int, float)):
        return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    texto = str(valor).replace("R$", "").strip().replace(".", "").replace(",", ".")
    try:
        num = float(texto)
        return f"R$ {num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except ValueError:
        return str(valor)

def buscar_imagens(prod_id):
    fotos = []
    extensoes = [".jpeg", ".jpg", ".png", ".webp"]
    for i in range(1, 5):  # Máximo 4 fotos por produto
        for ext in extensoes:
            nome_arquivo = f"{prod_id}_{i}{ext}"
            caminho_busca = os.path.join(PASTA_IMAGENS, nome_arquivo) if PASTA_IMAGENS else nome_arquivo
            if os.path.exists(caminho_busca):
                caminho_web = f"{PASTA_IMAGENS}/{nome_arquivo}" if PASTA_IMAGENS else nome_arquivo
                fotos.append(caminho_web)
                break
    return fotos

def main():
    df = pd.read_excel(ARQUIVO_EXCEL, dtype={"ID": str})
    df.columns = [str(c).strip() for c in df.columns]

    produtos = []
    grupos_unicos = set()

    for _, row in df.iterrows():
        if pd.isna(row.get("ID")):
            continue

        prod_id = str(row["ID"]).strip()
        if prod_id.isdigit() and len(prod_id) < 3:
            prod_id = prod_id.zfill(3)

        grupo = str(row.get("Grupo do produto", "")).strip()
        nome = str(row.get("Produto", "")).strip()
        detalhes = "" if pd.isna(row.get("Detalhes do produto")) else str(row.get("Detalhes do produto")).strip()

        estoque_raw = row.get("Estoque", 0)
        try:
            estoque = int(float(estoque_raw)) if not pd.isna(estoque_raw) else 0
        except ValueError:
            estoque = 0

        preco = formatar_moeda(row.get("Preço"))
        preco_promo = formatar_moeda(row.get("Preço promocional"))
        em_promocao = preco_promo is not None

        if grupo:
            grupos_unicos.add(grupo)

        fotos = buscar_imagens(prod_id)

        produtos.append({
            "id": prod_id,
            "grupo": grupo,
            "nome": nome,
            "preco": preco,
            "preco_promo": preco_promo,
            "detalhes": detalhes,
            "estoque": estoque,
            "em_promocao": em_promocao,
            "fotos": fotos
        })

    grupos_ordenados = sorted(list(grupos_unicos))
    produtos_json = json.dumps(produtos, ensure_ascii=False)
    grupos_json = json.dumps(grupos_ordenados, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bilaia's Crochet Fashion | Catálogo</title>
    <link rel="icon" type="image/png" href="{ARQUIVO_LOGO}">
    <style>
        :root {{
            --preto: #111111;
            --branco: #ffffff;
            --vermelho: #d31919;
            --cinza-claro: #f5f5f5;
            --cinza-texto: #555555;
            --borda: #e5e5e5;
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }}

        body {{
            background-color: var(--branco);
            color: var(--preto);
            display: flex;
            flex-direction: column;
            min-height: 100vh;
        }}

        /* CABEÇALHO COMPACTO COM LOGO INTEIRA */
        header {{
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 8px 16px 8px;
            border-bottom: 1px solid var(--borda);
            background-color: var(--branco);
            text-align: center;
        }}

        header img.logo {{
            width: 165px;
            max-width: 72vw;
            height: auto;
            object-fit: contain;
            display: block;
            margin-bottom: 3px;
        }}

        .slogan {{
            font-size: 0.96rem;
            color: var(--preto);
            font-style: italic;
            font-weight: 500;
            line-height: 1.25;
        }}

        /* LAYOUT PRINCIPAL COM SIDEBAR LATERAL */
        .layout-catalogo {{
            flex: 1;
            display: grid;
            grid-template-columns: 220px 1fr;
            gap: 24px;
            max-width: 1360px;
            width: 100%;
            margin: 0 auto;
            padding: 18px 20px 44px;
            align-items: start;
        }}

        /* BARRA LATERAL DE FILTROS (DESKTOP) */
        aside.filtros {{
            position: sticky;
            top: 18px;
            display: flex;
            flex-direction: column;
            gap: 8px;
            padding: 14px;
            border: 1px solid var(--borda);
            border-radius: 12px;
            background-color: var(--branco);
        }}

        .filtros-titulo {{
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            color: var(--cinza-texto);
            margin-bottom: 4px;
            text-align: left;
        }}

        .btn-filtro {{
            width: 100%;
            padding: 9px 14px;
            border: 1.5px solid var(--preto);
            background-color: var(--branco);
            color: var(--preto);
            border-radius: 22px;
            cursor: pointer;
            font-size: 0.88rem;
            font-weight: 600;
            text-align: center;
            transition: all 0.2s ease;
        }}

        .btn-filtro:hover,
        .btn-filtro.ativo {{
            background-color: var(--preto);
            color: var(--branco);
        }}

        /* Botão Promoções que pisca */
        .btn-promo {{
            border-color: var(--vermelho);
            background-color: var(--vermelho);
            color: var(--branco);
            animation: piscar 1.3s infinite;
        }}

        .btn-promo.ativo {{
            background-color: var(--preto);
            border-color: var(--preto);
            animation: none;
        }}

        @keyframes piscar {{
            0%, 100% {{
                opacity: 1;
                transform: scale(1);
                box-shadow: 0 0 0 0 rgba(211, 25, 25, 0.5);
            }}
            50% {{
                opacity: 0.75;
                transform: scale(1.02);
                box-shadow: 0 0 10px 2px rgba(211, 25, 25, 0.35);
            }}
        }}

        /* GRADE DE PRODUTOS */
        main {{
            width: 100%;
            min-width: 0;
        }}

        .grid-produtos {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
            gap: 20px;
        }}

        .card {{
            border: 1px solid var(--borda);
            border-radius: 10px;
            overflow: hidden;
            background: var(--branco);
            display: flex;
            flex-direction: column;
            transition: box-shadow 0.2s ease;
        }}

        .card:hover {{
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08);
        }}

        /* CARROSSEL DE FOTOS */
        .carrossel {{
            position: relative;
            width: 100%;
            aspect-ratio: 3 / 4;
            background-color: var(--cinza-claro);
            overflow: hidden;
        }}

        .carrossel img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }}

        .sem-foto {{
            width: 100%;
            height: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #999;
            font-size: 0.9rem;
        }}

        .badge-promo {{
            position: absolute;
            top: 10px;
            left: 10px;
            background-color: var(--vermelho);
            color: var(--branco);
            font-size: 0.72rem;
            font-weight: 700;
            padding: 4px 9px;
            border-radius: 4px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        .btn-nav {{
            position: absolute;
            top: 50%;
            transform: translateY(-50%);
            background: rgba(17, 17, 17, 0.65);
            color: var(--branco);
            border: none;
            width: 32px;
            height: 32px;
            border-radius: 50%;
            cursor: pointer;
            font-size: 1rem;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: background 0.2s;
        }}

        .btn-nav:hover {{
            background: var(--preto);
        }}

        .btn-prev {{ left: 8px; }}
        .btn-next {{ right: 8px; }}

        .contador-fotos {{
            position: absolute;
            bottom: 8px;
            right: 8px;
            background: rgba(0, 0, 0, 0.6);
            color: var(--branco);
            font-size: 0.72rem;
            padding: 2px 7px;
            border-radius: 10px;
        }}

        /* INFORMAÇÕES DO PRODUTO */
        .info {{
            padding: 15px;
            display: flex;
            flex-direction: column;
            flex: 1;
        }}

        .prod-id {{
            font-size: 0.75rem;
            color: #888888;
            font-weight: 600;
            margin-bottom: 3px;
            letter-spacing: 0.5px;
            text-align: center;
        }}

        .prod-nome {{
            font-size: 1.05rem;
            font-weight: 700;
            color: var(--preto);
            margin-bottom: 6px;
            text-align: center;
        }}

        .prod-detalhes {{
            font-size: 0.85rem;
            color: var(--cinza-texto);
            line-height: 1.4;
            margin-bottom: 14px;
            flex: 1;
            text-align: left;
        }}

        .preco-box {{
            border-top: 1px solid var(--borda);
            padding-top: 10px;
            display: flex;
            align-items: baseline;
            justify-content: center;
            gap: 8px;
        }}

        .preco-atual {{
            font-size: 1.2rem;
            font-weight: 800;
            color: var(--preto);
        }}

        .preco-promo {{
            font-size: 1.2rem;
            font-weight: 800;
            color: var(--vermelho);
        }}

        .preco-antigo {{
            font-size: 0.9rem;
            color: #888888;
            text-decoration: line-through;
        }}

        .vendido {{
            font-size: 1rem;
            font-weight: 700;
            color: var(--vermelho);
            text-transform: uppercase;
            letter-spacing: 0.8px;
        }}

        .vazio {{
            grid-column: 1 / -1;
            text-align: center;
            padding: 40px 20px;
            color: var(--cinza-texto);
        }}

        /* RODAPÉ (TODAS AS LETRAS EM BRANCO) */
        footer {{
            background-color: var(--preto);
            color: var(--branco);
            text-align: center;
            padding: 28px 20px;
            font-size: 0.9rem;
            line-height: 1.7;
        }}

        .footer-links {{
            margin-bottom: 14px;
            display: flex;
            justify-content: center;
            gap: 16px;
            flex-wrap: wrap;
        }}

        .footer-links a {{
            color: var(--branco);
            text-decoration: none;
            border: 1px solid var(--branco);
            padding: 7px 18px;
            border-radius: 20px;
            font-weight: 600;
            font-size: 0.85rem;
            transition: all 0.2s;
        }}

        .footer-links a:hover {{
            background-color: var(--vermelho);
            border-color: var(--vermelho);
            color: var(--branco);
        }}

        .footer-info,
        .footer-info p,
        .footer-info strong {{
            color: var(--branco);
        }}

        /* MOBILE: FAIXA HORIZONTAL COM ROLAGEM LATERAL */
        @media (max-width: 768px) {{
            header img.logo {{
                width: 145px;
            }}

            .slogan {{
                font-size: 0.9rem;
            }}

            .layout-catalogo {{
                grid-template-columns: 1fr;
                gap: 14px;
                padding: 12px 14px 36px;
            }}

            aside.filtros {{
                position: static;
                flex-direction: row;
                flex-wrap: nowrap;
                overflow-x: auto;
                align-items: center;
                padding: 8px 10px;
                gap: 8px;
                -webkit-overflow-scrolling: touch;
            }}

            .filtros-titulo {{
                display: none;
            }}

            .btn-filtro {{
                width: auto;
                flex-shrink: 0;
                padding: 7px 14px;
                white-space: nowrap;
            }}
        }}
    </style>
</head>
<body>

    <header>
        <img src="{ARQUIVO_LOGO}" alt="Bilaia's Crochet Fashion" class="logo">
        <p class="slogan">Não é roupa de vitrine, é arte vestível feita à mão</p>
    </header>

    <div class="layout-catalogo">
        <aside class="filtros" id="filtros" aria-label="Filtros de produtos"></aside>

        <main>
            <div class="grid-produtos" id="grid-produtos"></div>
        </main>
    </div>

    <footer>
        <div class="footer-links">
            <a href="{LINK_WHATSAPP}" target="_blank" rel="noopener noreferrer">WhatsApp</a>
            <a href="{LINK_INSTAGRAM}" target="_blank" rel="noopener noreferrer">Instagram</a>
        </div>
        <div class="footer-info">
            <p>Centro de distribuição: <strong>Vila Progresso, Campo Grande, MS</strong></p>
            <p>Entrega via app <strong>99 / Uber</strong> &bull; <strong>Formas de pagamento: Pix ou cartão de crédito via link</strong></p>
        </div>
    </footer>

    <script>
        const produtos = {produtos_json};
        const grupos = {grupos_json};
        const indiceFotos = {{}};
        let filtroAtual = "Todos";

        function renderizarFiltros() {{
            const container = document.getElementById("filtros");
            container.innerHTML = '<span class="filtros-titulo">Categorias</span>';

            const btnTodos = document.createElement("button");
            btnTodos.className = "btn-filtro" + (filtroAtual === "Todos" ? " ativo" : "");
            btnTodos.textContent = "Todos";
            btnTodos.onclick = () => {{ filtroAtual = "Todos"; renderizarFiltros(); renderizarProdutos(); }};
            container.appendChild(btnTodos);

            grupos.forEach(grupo => {{
                const btn = document.createElement("button");
                btn.className = "btn-filtro" + (filtroAtual === grupo ? " ativo" : "");
                btn.textContent = grupo;
                btn.onclick = () => {{ filtroAtual = grupo; renderizarFiltros(); renderizarProdutos(); }};
                container.appendChild(btn);
            }});

            const btnPromo = document.createElement("button");
            btnPromo.className = "btn-filtro btn-promo" + (filtroAtual === "Promoções" ? " ativo" : "");
            btnPromo.textContent = "🔥 Promoções";
            btnPromo.onclick = () => {{ filtroAtual = "Promoções"; renderizarFiltros(); renderizarProdutos(); }};
            container.appendChild(btnPromo);
        }}

        function mudarFoto(id, direcao) {{
            const produto = produtos.find(p => p.id === id);
            if (!produto || produto.fotos.length <= 1) return;
            const total = produto.fotos.length;
            indiceFotos[id] = ((indiceFotos[id] || 0) + direcao + total) % total;
            document.getElementById(`img-${{id}}`).src = produto.fotos[indiceFotos[id]];
            document.getElementById(`cnt-${{id}}`).textContent = `${{indiceFotos[id] + 1}}/${{total}}`;
        }}

        function renderizarProdutos() {{
            const grid = document.getElementById("grid-produtos");
            grid.innerHTML = "";

            const filtrados = produtos.filter(p => {{
                if (filtroAtual === "Todos") return true;
                if (filtroAtual === "Promoções") return p.em_promocao && p.estoque > 0;
                return p.grupo === filtroAtual;
            }});

            if (filtrados.length === 0) {{
                grid.innerHTML = '<p class="vazio">Nenhum produto encontrado neste filtro.</p>';
                return;
            }}

            filtrados.forEach(p => {{
                indiceFotos[p.id] = indiceFotos[p.id] || 0;
                const fotoAtual = p.fotos.length > 0 ? p.fotos[indiceFotos[p.id]] : null;

                let carrosselHtml = "";
                if (fotoAtual) {{
                    carrosselHtml = `<img id="img-${{p.id}}" src="${{fotoAtual}}" alt="${{p.nome}}">`;
                    if (p.fotos.length > 1) {{
                        carrosselHtml += `
                            <button class="btn-nav btn-prev" onclick="mudarFoto('${{p.id}}', -1)" aria-label="Foto anterior">&#10094;</button>
                            <button class="btn-nav btn-next" onclick="mudarFoto('${{p.id}}', 1)" aria-label="Próxima foto">&#10095;</button>
                            <span class="contador-fotos" id="cnt-${{p.id}}">${{indiceFotos[p.id] + 1}}/${{p.fotos.length}}</span>
                        `;
                    }}
                }} else {{
                    carrosselHtml = `<div class="sem-foto">Sem foto</div>`;
                }}

                const badgePromo = (p.em_promocao && p.estoque > 0) ? `<span class="badge-promo">Promoção</span>` : "";

                let precoHtml = "";
                if (p.estoque === 0) {{
                    precoHtml = `<span class="vendido">Vendido</span>`;
                }} else if (p.em_promocao) {{
                    precoHtml = `
                        <span class="preco-antigo">${{p.preco || ""}}</span>
                        <span class="preco-promo">${{p.preco_promo}}</span>
                    `;
                }} else {{
                    precoHtml = `<span class="preco-atual">${{p.preco || ""}}</span>`;
                }}

                const card = document.createElement("div");
                card.className = "card";
                card.innerHTML = `
                    <div class="carrossel">
                        ${{badgePromo}}
                        ${{carrosselHtml}}
                    </div>
                    <div class="info">
                        <span class="prod-id">ID: ${{p.id}}</span>
                        <h3 class="prod-nome">${{p.nome}}</h3>
                        <p class="prod-detalhes">${{p.detalhes}}</p>
                        <div class="preco-box">${{precoHtml}}</div>
                    </div>
                `;
                grid.appendChild(card);
            }});
        }}

        renderizarFiltros();
        renderizarProdutos();
    </script>
</body>
</html>
"""

    with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Catálogo gerado com sucesso em '{ARQUIVO_SAIDA}' com {len(produtos)} produto(s)!")

if __name__ == "__main__":
    main()