from typing import List, Dict, Any
from datetime import datetime


# Dados mockados de tendências de moda masculina 2025
FASHION_TRENDS = {
    "silhuetas": [
        {
            "name": "Oversized",
            "trend_status": "em_alta",
            "description": "Peças com caimento largo e confortável, proporcionando movimento e expressividade.",
            "season": "all",
            "confidence": 0.95
        },
        {
            "name": "Relaxed Tailoring",
            "trend_status": "em_alta",
            "description": "Alfaiataria com cortes mais soltos e drapeados, inspirada no legado Armani.",
            "season": "all",
            "confidence": 0.90
        },
        {
            "name": "Above-knee Shorts",
            "trend_status": "em_alta",
            "description": "Bermudas acima do joelho para um visual mais despojado.",
            "season": "summer",
            "confidence": 0.85
        }
    ],
    "padroes": [
        {
            "name": "Pinstripes",
            "trend_status": "em_alta",
            "description": "Listras finas verticais, trazendo elegância e alongamento visual.",
            "season": "all",
            "confidence": 0.88
        },
        {
            "name": "Plaids & Checks",
            "trend_status": "em_alta",
            "description": "Xadrezes e padrões quadriculados para um toque clássico renovado.",
            "season": "fall",
            "confidence": 0.87
        }
    ],
    "estilos": [
        {
            "name": "Normcore",
            "trend_status": "em_alta",
            "description": "Básicos simples e utilitários. Menos é mais.",
            "season": "all",
            "confidence": 0.92
        },
        {
            "name": "Modern Preppy",
            "trend_status": "em_alta",
            "description": "Estilo colegial renovado com fits relaxados e loafers.",
            "season": "all",
            "confidence": 0.89
        },
        {
            "name": "Tech/Futuristic",
            "trend_status": "estavel",
            "description": "Tecidos performance e elementos tecnológicos.",
            "season": "all",
            "confidence": 0.75
        }
    ],
    "cores": [
        {
            "name": "Pastéis",
            "trend_status": "em_alta",
            "description": "Tons suaves como lavanda, rosa claro, azul bebê.",
            "season": "spring",
            "hex": ["#E6B8D1", "#B8D8E6", "#D1E6B8"]
        },
        {
            "name": "Neutros Terrosos",
            "trend_status": "estavel",
            "description": "Bege, caramelo, marrom, verde musgo.",
            "season": "all",
            "hex": ["#C4A57B", "#8B7355", "#6B7C59"]
        },
        {
            "name": "Preto Total",
            "trend_status": "estavel",
            "description": "All-black nunca sai de moda.",
            "season": "all",
            "hex": ["#000000", "#1A1A1A"]
        }
    ]
}


LOOKBOOK_TEMPLATES = [
    {
        "occasion": "Casual Urbano",
        "season": "all",
        "pieces": [
            "Jaqueta utilitária verde oliva",
            "Camiseta branca oversized",
            "Calça cargo bege relaxed fit",
            "Tênis minimalista branco"
        ],
        "style_notes": "Contraste entre o militar (jaqueta) e o clean (tênis + camiseta). A calça cargo traz funcionalidade sem perder o estilo urbano.",
        "color_palette": ["#6B7C59", "#FFFFFF", "#C4A57B"],
        "budget_level": "intermediaria"
    },
    {
        "occasion": "Trabalho Casual",
        "season": "all",
        "pieces": [
            "Blazer alfaiataria relaxed (bege)",
            "Camisa oxford branca",
            "Calça chino azul marinho",
            "Loafers marrom"
        ],
        "style_notes": "Alfaiataria moderna com fit confortável. Perfeito para ambientes business casual.",
        "color_palette": ["#C4A57B", "#FFFFFF", "#2C3E50", "#8B4513"],
        "budget_level": "premium"
    },
    {
        "occasion": "Fim de Semana Relaxado",
        "season": "summer",
        "pieces": [
            "Regata tank top branca",
            "Bermuda acima do joelho (linho bege)",
            "Sandália minimalista",
            "Óculos de sol aviador"
        ],
        "style_notes": "Normcore em sua essência. Simples, funcional e fresco para dias quentes.",
        "color_palette": ["#FFFFFF", "#F5E6D3"],
        "budget_level": "economica"
    },
    {
        "occasion": "Night Out",
        "season": "all",
        "pieces": [
            "Camisa preta oversized",
            "Calça wide-leg preta",
            "Chelsea boots pretas",
            "Corrente prata minimalista"
        ],
        "style_notes": "All-black com proporções interessantes. O oversized na parte de cima equilibra com a calça larga.",
        "color_palette": ["#000000", "#1A1A1A", "#C0C0C0"],
        "budget_level": "intermediaria"
    }
]


async def get_fashion_trends(category: str = "all") -> List[Dict[str, Any]]:
    """
    Retorna tendências de moda por categoria
    """
    if category == "all":
        all_trends = []
        for cat, items in FASHION_TRENDS.items():
            all_trends.extend(items)
        return all_trends
    
    return FASHION_TRENDS.get(category, [])


async def get_lookbook(occasion: str = None, season: str = None, budget: str = None) -> List[Dict[str, Any]]:
    """
    Retorna lookbooks filtrados por ocasião, estação e orçamento
    """
    filtered_looks = LOOKBOOK_TEMPLATES.copy()
    
    if occasion:
        filtered_looks = [look for look in filtered_looks if occasion.lower() in look["occasion"].lower()]
    
    if season and season != "all":
        filtered_looks = [look for look in filtered_looks if look["season"] == "all" or look["season"] == season]
    
    if budget:
        filtered_looks = [look for look in filtered_looks if look["budget_level"] == budget]
    
    return filtered_looks


async def generate_outfit_recommendation(
    occasion: str,
    body_type: str,
    budget: str,
    style_preference: str
) -> Dict[str, Any]:
    """
    Gera recomendação de outfit personalizada
    """
    # Encontrar lookbook mais adequado
    lookbooks = await get_lookbook(occasion=occasion, budget=budget)
    
    if not lookbooks:
        lookbooks = LOOKBOOK_TEMPLATES
    
    base_look = lookbooks[0]
    
    # Ajustes por tipo de corpo
    body_adjustments = {
        "magro": "Prefira peças com volume e camadas. Oversized funciona bem.",
        "atletico": "Aproveite o shape com fits mais ajustados em cima, relaxados embaixo.",
        "robusto": "Alfaiataria estruturada e cores escuras alongam a silhueta.",
        "baixo": "Evite peças muito oversized. Prefira fits regulares e cores monocromáticas.",
        "alto": "Você pode usar qualquer proporção! Experimente peças oversized com confiança."
    }
    
    return {
        "occasion": base_look["occasion"],
        "pieces": base_look["pieces"],
        "style_notes": base_look["style_notes"],
        "body_adjustment": body_adjustments.get(body_type.lower(), "Escolha peças que te deixem confortável."),
        "color_palette": base_look["color_palette"],
        "budget_level": base_look["budget_level"],
        "alternatives": {
            "economica": "Busque em: Renner, C&A, Riachuelo",
            "intermediaria": "Busque em: Reserva, Ellus, Forum",
            "premium": "Busque em: Hugo Boss, Armani Exchange, Tommy Hilfiger"
        }
    }


async def get_trending_items() -> List[Dict[str, Any]]:
    """
    Retorna itens em alta no momento
    """
    trending = []
    
    for category, items in FASHION_TRENDS.items():
        for item in items:
            if item.get("trend_status") == "em_alta":
                trending.append({
                    "category": category,
                    "name": item["name"],
                    "description": item["description"],
                    "confidence": item.get("confidence", 0.8)
                })
    
    return trending
