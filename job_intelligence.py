import json
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from models.schemas import JobDescription

def extract_job_intent(job: JobDescription) -> dict:
    """
    Extracts structured data from a raw Job Description using LLM.
    """
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-pro", temperature=0)
    
    prompt = PromptTemplate.from_template(
        """
        You are an expert technical recruiter. Analyze the following job description and extract key information into a structured JSON format.
        
        Extract the following:
        - role (string)
        - experience (string)
        - must_have (list of strings - skills)
        - good_to_have (list of strings - skills)
        - industry (string)
        - leadership (string)
        - traits (list of strings - soft skills)
        
        Job Description:
        {job_text}
        
        Respond ONLY with valid JSON.
        """
    )
    
    chain = prompt | llm
    
    # In a real scenario, this would handle parsing errors and retries
    try:
        response = chain.invoke({"job_text": job.text})
        content = response.content
        
        # Clean markdown codeblocks if any
        if content.startswith("```json"):
            content = content.strip("```json").strip("```").strip()
            
        parsed_data = json.loads(content)
        return parsed_data
    except Exception as e:
        print(f"Error extracting job intent: {e}")
        return {
            "role": "",
            "experience": "",
            "must_have": [],
            "good_to_have": [],
            "industry": "",
            "leadership": "",
            "traits": []
        }
