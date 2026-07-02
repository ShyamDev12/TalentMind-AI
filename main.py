from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models.schemas import JobDescription, CandidateProfile, RankRequest, RankResponse, RankingResult
from agents.graph import build_graph
from utils.dummy_data import get_dummy_job, get_dummy_candidates
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="TalentMind AI API",
    description="Agentic AI Recruitment Intelligence & Candidate Ranking Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize LangGraph
agent_graph = build_graph()

# In-memory storage for PoC
db_jobs = {
    "job_001": get_dummy_job()
}
db_candidates = {c.id: c for c in get_dummy_candidates()}
db_rankings = {}

@app.get("/")
def read_root():
    return {"message": "Welcome to TalentMind AI API"}

@app.post("/upload-job")
async def upload_job(job: JobDescription):
    db_jobs[job.id] = job
    return {"status": "success", "job_id": job.id, "message": "Job uploaded successfully"}

@app.post("/upload-candidates")
async def upload_candidates(candidates: list[CandidateProfile]):
    for c in candidates:
        db_candidates[c.id] = c
    return {"status": "success", "count": len(candidates), "message": "Candidates uploaded successfully"}

@app.post("/rank", response_model=RankResponse)
async def rank_candidates(request: RankRequest):
    job = db_jobs.get(request.job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    candidates = [db_candidates[cid] for cid in request.candidate_ids if cid in db_candidates]
    if not candidates:
        raise HTTPException(status_code=400, detail="No valid candidates found")
        
    initial_state = {
        "job": {"raw": job},
        "candidates": [{"raw": c} for c in candidates],
        "rankings": [],
        "messages": []
    }
    
    # Run the agentic workflow
    final_state = agent_graph.invoke(initial_state)
    rankings = final_state["rankings"]
    
    # Store rankings in DB for explainability endpoint
    for r in rankings:
        db_rankings[r["raw"].id] = r
    
    results = []
    for r in rankings:
        results.append(
            RankingResult(
                candidate_id=r["raw"].id,
                overall_score=r["final_score"],
                semantic_score=r["semantic_score"],
                skill_match_score=r["skill_match_score"],
                experience_score=r["experience_score"],
                career_score=r["career_score"],
                behavior_score=r["behavior_score"],
                recommendation=r["recommendation"]
            )
        )
        
    return RankResponse(job_id=request.job_id, rankings=results)

@app.get("/candidate/{candidate_id}")
async def get_candidate(candidate_id: str):
    if candidate_id not in db_candidates:
        raise HTTPException(status_code=404, detail="Candidate not found")
    c_data = db_rankings.get(candidate_id, {})
    return {"candidate_id": candidate_id, "data": c_data}

@app.get("/explanation/{candidate_id}")
async def get_explanation(candidate_id: str):
    if candidate_id not in db_rankings:
        raise HTTPException(status_code=404, detail="Explanation not available. Run ranking first.")
        
    return {"candidate_id": candidate_id, "explanation": db_rankings[candidate_id]["explanation"]}

@app.get("/dashboard")
async def get_dashboard_metrics():
    return {
        "candidates_uploaded": len(db_candidates),
        "jobs_uploaded": len(db_jobs),
        "average_score": sum(r["final_score"] for r in db_rankings.values()) / max(1, len(db_rankings)),
        "skill_distribution": {"Python": 10, "React": 5},
        "industry_distribution": {"FinTech": 3, "Healthcare": 1}
    }
