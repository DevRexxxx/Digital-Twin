from crewai import Crew, Process
from typing import Optional
import logging
from app.agents.perception_agent import PerceptionAgentSetup
from app.agents.persona_engine import PersonaEngineSetup
from app.agents.publisher_agent import PublisherAgentSetup
from app.agents.inbox_agent import InboxAgentSetup

logger = logging.getLogger(__name__)


class DigitalTwinOrchestrator:
    """Main orchestrator for the 4-agent system"""
    
    def __init__(self):
        self.perception_setup = PerceptionAgentSetup()
        self.persona_setup = PersonaEngineSetup()
        self.publisher_setup = PublisherAgentSetup()
        self.inbox_setup = InboxAgentSetup()
        
        self.perception_agent = self.perception_setup.create_agent()
        self.persona_agent = self.persona_setup.create_agent()
        self.publisher_agent = self.publisher_setup.create_agent()
        self.inbox_agent = self.inbox_setup.create_agent()
    
    def run_perception_cycle(self) -> Crew:
        """Run Perception Agent cycle"""
        try:
            tasks = self.perception_setup.create_tasks(self.perception_agent)
            crew = Crew(
                agents=[self.perception_agent],
                tasks=tasks,
                process=Process.sequential,
                verbose=True
            )
            logger.info("Perception Agent cycle started")
            return crew
        except Exception as e:
            logger.error(f"Error setting up perception cycle: {e}")
            raise
    
    def run_persona_engine_cycle(self, content_brief: dict) -> Crew:
        """Run Persona Engine cycle"""
        try:
            tasks = self.persona_setup.create_tasks(self.persona_agent)
            crew = Crew(
                agents=[self.persona_agent],
                tasks=tasks,
                process=Process.sequential,
                verbose=True
            )
            logger.info("Persona Engine cycle started")
            return crew
        except Exception as e:
            logger.error(f"Error setting up persona engine cycle: {e}")
            raise
    
    def run_publisher_cycle(self, approved_content: dict) -> Crew:
        """Run Publisher Agent cycle"""
        try:
            tasks = self.publisher_setup.create_tasks(self.publisher_agent)
            crew = Crew(
                agents=[self.publisher_agent],
                tasks=tasks,
                process=Process.sequential,
                verbose=True
            )
            logger.info("Publisher Agent cycle started")
            return crew
        except Exception as e:
            logger.error(f"Error setting up publisher cycle: {e}")
            raise
    
    def run_inbox_cycle(self, inbox_message: dict) -> Crew:
        """Run Inbox Agent cycle"""
        try:
            tasks = self.inbox_setup.create_tasks(self.inbox_agent)
            crew = Crew(
                agents=[self.inbox_agent],
                tasks=tasks,
                process=Process.sequential,
                verbose=True
            )
            logger.info("Inbox Agent cycle started")
            return crew
        except Exception as e:
            logger.error(f"Error setting up inbox cycle: {e}")
            raise
    
    def run_full_convergence(self):
        """Run all agents in coordinated workflow"""
        try:
            # 1. Perception detects trends
            perception_crew = self.run_perception_cycle()
            perception_result = perception_crew.kickoff()
            logger.info(f"Perception result: {perception_result}")
            
            # 2. Persona Engine processes each brief
            # (In production: iterate through results)
            
            # 3. Publisher distributes approved content
            # (In production: after human approval)
            
            # 4. Inbox Agent handles incoming messages continuously
            # (In production: event-driven)
            
            logger.info("Full convergence cycle completed")
            return {
                "perception": perception_result,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in full convergence: {e}")
            raise
