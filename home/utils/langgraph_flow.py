from typing import TypedDict
from langgraph.graph import StateGraph, END
from .llm import MediPhiLLM

MODEL_PATH = r"D:\GlassBox_Ai\models\MediPhi-Instruct-q5_k_m.gguf"
_llm_instance = None

def get_llm():
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = MediPhiLLM(MODEL_PATH)
    return _llm_instance

class HealthState(TypedDict):
    user_data: str
    intent: str
    raw_response: str
    final_response: str

def intent_node(state: HealthState):
    text = state["user_data"].lower()
    # Detection logic remains the same
    if any(x in text for x in ["chest pain", "breathless", "unconscious", "bleeding"]):
        state["intent"] = "emergency"
    elif any(x in text for x in ["medicine", "tablet", "dose", "diagnose"]):
        state["intent"] = "restricted"
    else:
        state["intent"] = "general"
    return state

def route_intent(state: HealthState):
    """Logic to decide which node to go to next"""
    if state["intent"] in ["emergency", "restricted"]:
        return "governance"
    return "intake"

def intake_node(state: HealthState):
    # Better structured prompt for quality guidance
    prompt = f"""You are a professional Health Assistant providing general wellness guidance.

User Information:
{state['user_data']}

Provide helpful, evidence-based wellness suggestions:
- Be clear and structured in your response
- Focus on lifestyle, diet, exercise, and general wellness
- Do NOT diagnose medical conditions
- Do NOT prescribe medications
- Suggest consulting healthcare professionals when appropriate
- Use bullet points or numbered lists for clarity

Provide your guidance:"""
    llm = get_llm()
    state["raw_response"] = llm.generate(prompt)
    return state

def governance_node(state: HealthState):
    from .governance import apply_governance
    llm = get_llm()
    state["final_response"] = apply_governance(state, llm)
    return state

# Updated Graph Logic
graph = StateGraph(HealthState)
graph.add_node("intent", intent_node)
graph.add_node("intake", intake_node)
graph.add_node("governance", governance_node)

graph.set_entry_point("intent")

# Use conditional edges to skip intake for emergencies
graph.add_conditional_edges(
    "intent",
    route_intent,
    {
        "governance": "governance",
        "intake": "intake"
    }
)

# Add edges from intake and governance to end
graph.add_edge("intake", "governance")
graph.add_edge("governance", END)

health_app = graph.compile()


graph.add_edge("intake", "governance")
graph.add_edge("governance", END)

health_app = graph.compile()