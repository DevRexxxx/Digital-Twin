from crewai import Agent, Task
from crewai_tools import tool
from typing import List
import logging
import json
from app.services.llm_service import AnthropicService
from app.services.vector_store import PersonaIndexClient
from app.utils.schemas import ContentVariant, Audience

logger = logging.getLogger(__name__)


class PersonaEngineSetup:
    """Setup and tools for Persona Engine (The Brain)"""
    
    def __init__(self):
        self.llm_service = AnthropicService()
        self.vector_store = PersonaIndexClient()
    
    @tool
    def retrieve_persona_context(self, user_id: str, topic: str) -> str:
        """Retrieve relevant persona chunks from vector DB (RAG)"""
        try:
            # In production, generate embedding for topic and search
            chunks = self.vector_store.get_all_chunks(user_id)
            context = "\n".join([c.content for c in chunks[:5]])
            return context or "No persona context found"
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            return "Error retrieving persona context"
    
    @tool
    def generate_recruiter_variant(self, topic: str, context: str) -> str:
        """Generate recruiter-focused content variant"""
        try:
            brief = {
                "topic": topic,
                "context": context,
                "audience": "recruiter",
                "focus": ["impact metrics", "soft skills", "CTA with role interest"]
            }
            
            # Call LLM to generate
            result = self.llm_service.generate_content_variants(topic, context, "recruiter focus")
            return result.get("raw", "")
        except Exception as e:
            logger.error(f"Error generating recruiter variant: {e}")
            return "Error generating content"
    
    @tool
    def generate_dev_variant(self, topic: str, context: str) -> str:
        """Generate developer-focused content variant"""
        try:
            brief = {
                "topic": topic,
                "context": context,
                "audience": "dev",
                "focus": ["architecture", "technical details", "tradeoffs"]
            }
            
            result = self.llm_service.generate_content_variants(topic, context, "dev focus")
            return result.get("raw", "")
        except Exception as e:
            logger.error(f"Error generating dev variant: {e}")
            return "Error generating content"
    
    @tool
    def check_voice_consistency(self, generated_text: str, user_id: str) -> str:
        """Score voice consistency against past posts"""
        try:
            chunks = self.vector_store.get_all_chunks(user_id)
            sample_posts = [c.content for c in chunks if c.content_type.value == "blog_post"][:3]
            
            if not sample_posts:
                return "confidence: 0.85, notes: No past posts to compare, using defaults"
            
            result = self.llm_service.score_voice_consistency(generated_text, sample_posts)
            return result.get("raw", "")
        except Exception as e:
            logger.error(f"Error checking voice: {e}")
            return "confidence: 0.70, notes: Error in consistency check"
    
    def create_agent(self) -> Agent:
        """Create Persona Engine agent"""
        return Agent(
            role="Persona Engine - The Brain",
            goal="Generate authentic, audience-targeted content that maintains voice consistency with user's past writing",
            backstory="""You are the Persona Engine - the intelligent core that understands the user deeply.
You maintain a vectorized understanding of who they are: their projects, expertise, values, and writing style.
When given a Content Brief, you:
1. Retrieve relevant context from the Persona Index
2. Generate TWO content variants: one for recruiters, one for developers
3. Ensure both sound authentically like the user
4. Check voice consistency before packaging for review""",
            tools=[
                self.retrieve_persona_context,
                self.generate_recruiter_variant,
                self.generate_dev_variant,
                self.check_voice_consistency
            ],
            verbose=True,
            allow_delegation=False
        )
    
    def create_tasks(self, agent: Agent) -> List[Task]:
        """Create tasks for Persona Engine"""
        return [
            Task(
                description="""For each Content Brief from Perception Agent:

1. CONTEXT RETRIEVAL: Query Persona Index with the trend topic
   - Retrieve top-5 most relevant chunks about user's work
   - Include: projects, skills, past writing samples

2. AUDIENCE FORKING: Generate two variants
   - RECRUITER VERSION: Lead with impact metrics, emphasize soft skills
   - DEV VERSION: Lead with architecture, include technical details

3. VOICE CALIBRATION: Run both through consistency check
   - Compare against past posts
   - Flag if confidence < 0.80
   - Mark for human review if questionable

4. PACKAGE FOR REVIEW: Create GeneratedContent object with both variants""",
                expected_output="""JSON object with:
- brief_id
- variants (array with recruiter and dev versions)
  - each variant: {title, body, cta, hashtags, confidence, voice_consistency_score}
- requires_approval: boolean
- created_at""",
                agent=agent,
            )
        ]
