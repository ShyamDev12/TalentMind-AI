def compute_behavior_scores(candidate_data: dict, metadata: dict = None) -> dict:
    """
    Computes behavior signals such as Intent, Availability, Learning, Growth, Consistency.
    In a full production system, this would analyze raw interaction logs and timestamps.
    For this PoC, we compute heuristics based on extracted data.
    """
    metadata = metadata or {}
    
    # 1. Intent Score (0-100)
    # Heuristic: More recent activity = higher intent
    intent_score = metadata.get("recent_activity_score", 70)
    
    # 2. Availability Score (0-100)
    availability_score = metadata.get("availability_score", 80)
    
    # 3. Learning Score (0-100)
    # Heuristic: Many skills, certifications, and recent projects
    skills_count = len(candidate_data.get("skills", []))
    learning_score = min(100, skills_count * 5)
    
    # 4. Growth Score (0-100)
    # Heuristic: Number of roles / years of experience
    exp_years = candidate_data.get("experience_years", 1)
    roles_count = len(candidate_data.get("roles", ["Role"]))
    growth_score = min(100, int((roles_count / max(1, exp_years)) * 50 + 40))
    
    # 5. Consistency Score (0-100)
    consistency_score = 75  # Placeholder baseline
    
    return {
        "intent_score": intent_score,
        "availability_score": availability_score,
        "learning_score": learning_score,
        "growth_score": growth_score,
        "consistency_score": consistency_score,
        "overall_behavior": (intent_score + availability_score + learning_score + growth_score + consistency_score) / 5
    }
