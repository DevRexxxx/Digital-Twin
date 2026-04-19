from crewai import Agent, Task
from crewai_tools import tool
from typing import List
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class PublisherAgentSetup:
    """Setup and tools for Publisher Agent (The Voice)"""
    
    @tool
    def calculate_optimal_timing(self, platform: str, timezone_distribution: str) -> str:
        """Calculate best time to post based on audience timezone"""
        # Mock implementation
        timing_suggestions = {
            "linkedin": "Tue-Thu, 8-9 AM or 5-6 PM IST",
            "twitter": "Morning: 7-8 AM IST, Evening: 6-7 PM IST",
            "github": "No specific timing needed (always-on)",
        }
        return timing_suggestions.get(platform, "Anytime")
    
    @tool
    def format_for_platform(self, content: str, platform: str) -> str:
        """Format content for specific platform requirements"""
        if platform == "linkedin":
            return f"[LinkedIn Format]\n{content}\n#BackendDev #DigitalForensics #AI"
        elif platform == "twitter":
            return f"[Twitter Thread]\n{content}"
        elif platform == "github":
            return f"[GitHub README]\n{content}"
        return content
    
    @tool
    def extract_hashtags(self, trending_tags: str) -> list:
        """Extract relevant hashtags from trending list"""
        tags = trending_tags.split(",")
        relevant = [t.strip() for t in tags[:5]]
        return relevant
    
    @tool
    def monitor_engagement(self, post_id: str, platform: str) -> str:
        """Monitor post engagement metrics (48hrs post-publish)"""
        return {
            "views": 1250,
            "reactions": 45,
            "comments": 12,
            "reposts": 5,
            "engagement_rate": 0.048
        }
    
    def create_agent(self) -> Agent:
        """Create Publisher Agent"""
        return Agent(
            role="Publisher Agent - The Voice",
            goal="Schedule and distribute approved content across platforms with optimal timing and formatting",
            backstory="""You are the Publisher - the distribution specialist.
Your job is to take approved content and get it in front of the right people.
You understand platform nuances (LinkedIn vs Twitter vs GitHub).
You optimize timing based on audience timezone distribution.
You track engagement to improve future brief generation.""",
            tools=[
                self.calculate_optimal_timing,
                self.format_for_platform,
                self.extract_hashtags,
                self.monitor_engagement
            ],
            verbose=True,
            allow_delegation=False
        )
    
    def create_tasks(self, agent: Agent) -> List[Task]:
        """Create tasks for Publisher Agent"""
        return [
            Task(
                description="""For each approved content from review queue:

1. OPTIMAL TIMING: Calculate best post time
   - Analyze follower timezone distribution
   - For LinkedIn: Typically Tue-Thu, 8-9 AM or 5-6 PM IST
   - Adjust based on historical engagement data

2. PLATFORM FORMATTING:
   - LinkedIn: Hook line + 3-5 paragraphs + hashtags
   - Twitter/X: Thread format if enabled
   - GitHub: Update README with project summary

3. HASHTAG INTELLIGENCE:
   - Use trending tags from Perception Agent
   - Filter for relevance >= 0.65
   - Max 5-7 hashtags per post

4. POST & LOG:
   - Publish via platform API
   - Store in Post Log with timestamp
   - Update Persona Index with new post embedding

5. ENGAGEMENT MONITORING (48 hrs):
   - Track views, reactions, comments, reposts
   - Calculate engagement rate
   - Feed metrics back for optimization""",
                expected_output="""JSON object with:
- platform (linkedin/twitter/github)
- post_id
- content
- published_at (ISO timestamp)
- scheduled_for (if scheduled)
- hashtags (array)
- expected_reach (estimate)
- monitoring_enabled: true""",
                agent=agent,
            )
        ]
