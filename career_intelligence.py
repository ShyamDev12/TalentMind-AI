def analyze_career_trajectory(candidate_data: dict) -> dict:
    """
    Analyzes promotion frequency, career growth, and industry consistency.
    Returns a career score between 0 and 100.
    """
    roles = candidate_data.get("roles", [])
    exp_years = candidate_data.get("experience_years", 1.0)
    
    # Heuristic 1: Promotion frequency (ideal is 1 promotion every 2-3 years)
    num_roles = max(len(roles), 1)
    years_per_role = exp_years / num_roles
    
    # Score penalty if hopping too fast (<1 year) or staying too long without role change (>5 years)
    if years_per_role < 1.0:
        stability_score = 60
    elif 1.0 <= years_per_role <= 3.0:
        stability_score = 90
    else:
        stability_score = 75
        
    # Heuristic 2: Leadership progression
    leadership_score = 100 if candidate_data.get("leadership", False) else 50
    
    overall_career_score = (stability_score * 0.7) + (leadership_score * 0.3)
    
    return {
        "stability_score": stability_score,
        "leadership_score": leadership_score,
        "overall_career_score": min(100, max(0, overall_career_score))
    }
