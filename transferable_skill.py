from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate

def infer_hidden_skills(candidate_skills: list[str]) -> list[str]:
    """
    Uses LLM to infer hidden or transferable skills from a candidate's explicit skills.
    e.g., 'Django' -> 'REST APIs', 'Backend Engineering', 'Python Ecosystem'
    """
    if not candidate_skills:
        return []
        
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-pro", temperature=0)
    
    prompt = PromptTemplate.from_template(
        """
        You are an AI trained in technical ontology and skills mapping.
        Given the following list of explicit skills from a candidate, infer up to 5 highly relevant hidden or transferable skills that the candidate likely possesses but hasn't explicitly listed.
        
        Explicit Skills:
        {skills}
        
        Return ONLY a comma-separated list of the 5 inferred skills. Do not include any other text.
        """
    )
    
    chain = prompt | llm
    
    try:
        response = chain.invoke({"skills": ", ".join(candidate_skills)})
        inferred = [s.strip() for s in response.content.split(",") if s.strip()]
        return inferred[:5]
    except Exception as e:
        print(f"Error inferring skills: {e}")
        return []
