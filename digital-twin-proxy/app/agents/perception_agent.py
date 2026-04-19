from crewai import Agent, Task, Crew
from crewai_tools import tool
from typing import List
import logging
from app.utils.schemas import ContentBrief, Audience, Trend
from app.services.api_service import TrendAggregatorService
from config.settings import get_settings

logger = logging.getLogger(__name__)


class PerceptionAgentSetup:
    """Setup and tools for Perception Agent"""
    
    def __init__(self):
        self.trend_service = TrendAggregatorService()
        self.settings = get_settings()
    
    @tool
    def fetch_trends(self) -> str:
        """Fetch trending topics from multiple sources"""
        import asyncio
        try:
            trends = asyncio.run(self.trend_service.aggregate_all_trends())
            formatted = "\n".join([
                f"- [{t.source}] {t.topic} ({t.url})"
                for t in trends[:10]
            ])
            return formatted
        except Exception as e:
            logger.error(f"Error in fetch_trends: {e}")
            return "Error fetching trends"
    
    @tool
    def score_relevance(self, trend_topic: str, domains: str) -> str:
        """Score relevance of a trend against user domains"""
        # Placeholder - in production use actual embedding similarity
        score = 0.75  # Mock score
        return f"Relevance score for '{trend_topic}': {score}"
    
    @tool
    def classify_trend(self, trend_text: str, user_projects: str) -> str:
        """Classify if trend aligns with existing projects"""
        # [A] Aligns with existing project
        # [B] Adjacent skill gap
        # [C] Pure noise
        return "[A] Aligns with SachAI project"
    
    def create_agent(self) -> Agent:
        """Create Perception Agent instance"""
        return Agent(
            role="Perception Agent - The Watcher",
            goal="Continuously monitor external signals and identify relevant trends that align with user's professional domains",
            backstory="""You are the eyes and ears of the professional proxy system.
Your job is to scan the internet for trending topics in backend development, digital forensics, and AI/ML.
You evaluate trends against the user's persona and projects.
Your output is a "Content Brief" that guides the Persona Engine.""",
            tools=[self.fetch_trends, self.score_relevance, self.classify_trend],
            verbose=True,
            allow_delegation=False
        )
    
    def create_tasks(self, agent: Agent) -> List[Task]:
        """Create tasks for Perception Agent"""
        return [
            Task(
                description="""Fetch and analyze trending topics from Hacker News, Dev.to, LinkedIn, and ArXiv.
Focus on: backend development, digital forensics, AI/ML.
Score each trend's relevance (threshold > 0.72).
Classify as: [A] aligns with existing projects, [B] adjacent skill gap, [C] noise.
Output top 3 relevant Content Briefs ready for Persona Engine.""",
                expected_output="""JSON array of Content Briefs with fields:
- trend_topic
- relevance_score (0-1)
- matched_projects (list)
- suggested_angle
- urgency (high/medium/low)
- target_audiences (recruiter, dev, both)""",
                agent=agent,
            )
        ]
