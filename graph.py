from langgraph.graph import StateGraph, END
from agents.state import AgentState
from agents.job_intelligence import extract_job_intent
from agents.candidate_intelligence import extract_candidate_profile
from agents.behavior_signal import compute_behavior_scores
from agents.career_intelligence import analyze_career_trajectory
from agents.transferable_skill import infer_hidden_skills
from embeddings.semantic_matcher import compute_similarity
from ranking.ranking_engine import rank_candidates
from agents.explainability_agent import generate_explanation

def process_job(state: AgentState):
    job_data = state["job"]
    intent = extract_job_intent(job_data["raw"])
    state["job"]["intent"] = intent
    return state

def process_candidates(state: AgentState):
    candidates = state["candidates"]
    job_text = state["job"]["raw"].text
    candidate_texts = [c["raw"].text for c in candidates]
    
    # 1. Compute Semantic Similarities
    semantic_scores = compute_similarity(job_text, candidate_texts)
    
    for idx, c in enumerate(candidates):
        # 2. Candidate Intelligence
        profile = extract_candidate_profile(c["raw"])
        c.update(profile)
        
        # 3. Transferable Skills
        c["inferred_skills"] = infer_hidden_skills(c.get("skills", []))
        
        # 4. Behavior Signals
        behavior = compute_behavior_scores(c, c.get("metadata", {}))
        c["behavior_score"] = behavior["overall_behavior"]
        c["availability_score"] = behavior["availability_score"]
        
        # 5. Career Intelligence
        career = analyze_career_trajectory(c)
        c["career_score"] = career["overall_career_score"]
        
        # Semantic
        c["semantic_score"] = semantic_scores[idx] if idx < len(semantic_scores) else 0.0
        
    state["candidates"] = candidates
    return state

def rank_and_explain(state: AgentState):
    job_intent = state["job"]["intent"]
    candidates = state["candidates"]
    
    # Ranking Engine
    ranked_candidates = rank_candidates(job_intent, candidates)
    
    # Explainability
    for rank, c in enumerate(ranked_candidates):
        c["rank"] = rank + 1
        c["explanation"] = generate_explanation(job_intent, c)
        
    state["rankings"] = ranked_candidates
    return state

def build_graph():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("process_job", process_job)
    workflow.add_node("process_candidates", process_candidates)
    workflow.add_node("rank_and_explain", rank_and_explain)
    
    workflow.set_entry_point("process_job")
    workflow.add_edge("process_job", "process_candidates")
    workflow.add_edge("process_candidates", "rank_and_explain")
    workflow.add_edge("rank_and_explain", END)
    
    return workflow.compile()
