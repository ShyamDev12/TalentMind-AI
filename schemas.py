from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class JobDescription(BaseModel):
    id: str
    text: str
    title: Optional[str] = None

class CandidateProfile(BaseModel):
    id: str
    text: str
    name: Optional[str] = None
    
class RankRequest(BaseModel):
    job_id: str
    candidate_ids: List[str]

class RankingResult(BaseModel):
    candidate_id: str
    overall_score: float
    semantic_score: float
    skill_match_score: float
    experience_score: float
    career_score: float
    behavior_score: float
    recommendation: str

class RankResponse(BaseModel):
    job_id: str
    rankings: List[RankingResult]
