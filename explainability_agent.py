from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
import json

def generate_explanation(job_intent: dict, candidate_ranking_data: dict) -> dict:
    """
    Generates a recruiter-friendly explanation for a candidate's ranking.
    """
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-pro", temperature=0.2)
    
    prompt = PromptTemplate.from_template(
        """
        You are an AI Recruitment Assistant providing explainability for a candidate ranking.
        Based on the Job Intent and the Candidate's Data/Scores, generate a brief, recruiter-friendly explanation.
        
        Job Intent:
        {job_intent}
        
        Candidate Data & Scores:
        {candidate_data}
        
        Respond in JSON format with the following keys:
        - overall_summary (string)
        - strengths (list of 3-4 strings)
        - weaknesses (list of 1-3 strings)
        - risk_factors (list of 1-2 strings, or empty)
        - recommendation_reason (string)
        
        Respond ONLY with valid JSON.
        """
    )
    
    chain = prompt | llm
    
    try:
        response = chain.invoke({
            "job_intent": json.dumps(job_intent),
            "candidate_data": json.dumps(candidate_ranking_data)
        })
        
        content = response.content
        if content.startswith("```json"):
            content = content.strip("```json").strip("```").strip()
            
        parsed_data = json.loads(content)
        return parsed_data
    except Exception as e:
        print(f"Error generating explanation: {e}")
        return {
            "overall_summary": "Error generating explanation.",
            "strengths": [],
            "weaknesses": [],
            "risk_factors": [],
            "recommendation_reason": ""
        }
