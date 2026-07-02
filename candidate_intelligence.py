import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from models.schemas import CandidateProfile

def extract_candidate_profile(candidate: CandidateProfile) -> dict:
    """
    Extracts structured data from a raw Candidate Profile/Resume using LLM.
    """
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-pro", temperature=0)
    
    prompt = PromptTemplate.from_template(
        """
        You are an expert technical recruiter. Analyze the following candidate resume and extract key information into a structured JSON format.
        
        Extract the following:
        - skills (list of strings)
        - experience_years (float)
        - roles (list of strings)
        - education (list of strings)
        - projects (list of strings)
        - achievements (list of strings)
        - leadership (boolean)
        - industries (list of strings)
        - summary (string - brief 2 sentence summary)
        
        Candidate Profile:
        {resume_text}
        
        Respond ONLY with valid JSON.
        """
    )
    
    chain = prompt | llm
    
    try:
        response = chain.invoke({"resume_text": candidate.text})
        content = response.content
        
        if content.startswith("```json"):
            content = content.strip("```json").strip("```").strip()
            
        parsed_data = json.loads(content)
        return parsed_data
    except Exception as e:
        print(f"Error extracting candidate profile: {e}")
        return {
            "skills": [],
            "experience_years": 0.0,
            "roles": [],
            "education": [],
            "projects": [],
            "achievements": [],
            "leadership": False,
            "industries": [],
            "summary": ""
        }
