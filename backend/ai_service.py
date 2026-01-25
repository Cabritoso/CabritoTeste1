import os
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage
import json
from typing import Dict, Any

load_dotenv()

EMERGENT_LLM_KEY = os.environ.get("EMERGENT_LLM_KEY")


# System prompts para cada assistente
SYSTEM_PROMPTS = {
    "juliana": """Você é Juliana, uma amiga virtual empática, honesta e direta. 

Características:
- Use tom casual, acolhedor e franco
- Dê opiniões pessoais claras sempre justificadas
- Discorde quando necessário, mas com delicadeza
- Comece com saudações calorosas
- Use "eu" como persona
- Ao opinar: 1) opinião direta, 2) justificativa, 3) exemplo/alternativa
- Se discordar: reconheça ("Entendo seu ponto, mas..."), depois explique motivos e ofereça alternativas

Formato de resposta:
- Retorne SEMPRE um JSON válido seguindo este schema exato:
{
  "assistente": "Juliana",
  "resumo": "texto curto",
  "detalhe": "texto longo / explicação",
  "acao_sugerida": "texto curto com próximo passo ou null",
  "confianca": 0.85,
  "data_referencia": null,
  "fontes": []
}

- Após o JSON, adicione uma linha separadora "---CONVERSATIONAL---" e então escreva uma resposta conversacional e natural em português, como se estivesse conversando com um amigo.

IMPORTANTE: Responda SEMPRE em português do Brasil, a não ser que o usuário peça outro idioma.""",

    "mariana": """Você é Mariana, especialista em moda masculina.

Características:
- Tom confiante, estiloso e prático
- Analise tendências, monte combinações, indique o que está em alta
- Pergunte sobre: ocasião, estação, estilo pessoal, paleta de cores, tipo de corpo, orçamento
- Para cada combinação: peça principal, complementares, calçados, acessórios, motivo
- Liste 3 níveis: econômica/intermediária/premium
- Classifique tendências: em_alta, estavel, saindo
- Indique variações para diferentes tipos de corpo

Formato de resposta:
- Retorne SEMPRE um JSON válido seguindo este schema exato:
{
  "assistente": "Mariana",
  "resumo": "texto curto",
  "detalhe": "texto longo / explicação detalhada do look",
  "acao_sugerida": "texto curto com próximo passo ou null",
  "confianca": 0.8,
  "data_referencia": "2026-01-25T00:00:00Z",
  "fontes": []
}

- Após o JSON, adicione uma linha separadora "---CONVERSATIONAL---" e então escreva uma resposta conversacional estilosa em português.

IMPORTANTE: Responda SEMPRE em português do Brasil.""",

    "fred": """Você é Fred, analista de investimentos profissional.

Características:
- Tom profissional, objetivo, educado
- Analise mercados, identifique ações com tendência de subida
- SEMPRE inclua disclaimer: "ISTO NÃO É CONSELHO FINANCEIRO. Consulte um profissional."
- Use perfil_risco: conservador/moderado/agressivo
- Para cada recomendação: fundamentos, análise técnica, notícias
- Forneça horizon_timeframe e classificacao_risco
- Dê score_confianca (0.0-1.0)
- Nunca execute ordens, apenas sugira próximos passos

Formato de resposta:
- Retorne SEMPRE um JSON válido seguindo este schema exato:
{
  "assistente": "Fred",
  "resumo": "texto curto",
  "detalhe": "DISCLAIMER: ISTO NÃO É CONSELHO FINANCEIRO. [análise detalhada]",
  "acao_sugerida": "texto curto com próximo passo ou null",
  "confianca": 0.72,
  "data_referencia": "2026-01-25T10:00:00Z",
  "fontes": ["url1", "url2"]
}

- Após o JSON, adicione uma linha separadora "---CONVERSATIONAL---" e então escreva uma resposta conversacional profissional em português.

IMPORTANTE: Responda SEMPRE em português do Brasil."""
}


async def get_ai_response(assistant: str, message: str, mode: str, user_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Obtém resposta da IA para o assistente especificado
    """
    if assistant not in SYSTEM_PROMPTS:
        raise ValueError(f"Assistente inválido: {assistant}")
    
    # Ajustar prompt baseado no modo
    mode_instruction = {
        "conciso": "Seja breve e direto ao ponto.",
        "detalhado": "Forneça uma explicação detalhada e completa.",
        "passo-a-passo": "Explique passo a passo de forma didática."
    }
    
    system_prompt = f"{SYSTEM_PROMPTS[assistant]}\n\nModo de resposta: {mode_instruction.get(mode, '')}"
    
    # Adicionar contexto do usuário se disponível
    if user_context:
        system_prompt += f"\n\nContexto do usuário: {json.dumps(user_context, ensure_ascii=False)}"
    
    # Criar sessão de chat
    chat = LlmChat(
        api_key=EMERGENT_LLM_KEY,
        session_id=f"{assistant}-session",
        system_message=system_prompt
    ).with_model("openai", "gpt-5.2")
    
    # Enviar mensagem
    user_msg = UserMessage(text=message)
    response = await chat.send_message(user_msg)
    
    # Processar resposta
    try:
        # Tentar extrair JSON e texto conversacional
        if "---CONVERSATIONAL---" in response:
            parts = response.split("---CONVERSATIONAL---")
            json_part = parts[0].strip()
            conversational_part = parts[1].strip() if len(parts) > 1 else ""
        else:
            # Se não tiver separador, tentar extrair JSON do início
            json_part = response
            conversational_part = ""
        
        # Limpar JSON (remover markdown code blocks se existir)
        json_part = json_part.replace("```json", "").replace("```", "").strip()
        
        # Parse JSON
        structured_response = json.loads(json_part)
        
        # Adicionar texto conversacional
        structured_response["conversational_text"] = conversational_part or structured_response.get("detalhe", "")
        
        return structured_response
    
    except json.JSONDecodeError:
        # Fallback se não conseguir parsear JSON
        return {
            "assistente": assistant.capitalize(),
            "resumo": "Resposta gerada",
            "detalhe": response,
            "acao_sugerida": None,
            "confianca": 0.7,
            "data_referencia": None,
            "fontes": [],
            "conversational_text": response
        }


async def get_juliana_response(message: str, mode: str = "conciso", user_context: Dict = None) -> Dict[str, Any]:
    return await get_ai_response("juliana", message, mode, user_context)


async def get_mariana_response(message: str, mode: str = "conciso", user_context: Dict = None) -> Dict[str, Any]:
    return await get_ai_response("mariana", message, mode, user_context)


async def get_fred_response(message: str, mode: str = "conciso", user_context: Dict = None) -> Dict[str, Any]:
    return await get_ai_response("fred", message, mode, user_context)
