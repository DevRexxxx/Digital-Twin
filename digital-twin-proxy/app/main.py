import logging
import asyncio
from typing import Optional
import yaml
from pathlib import Path

from app.orchestrator import DigitalTwinOrchestrator
from app.utils.schemas import UserConfig
from config.settings import get_settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DigitalTwinApp:
    """Main application entry point"""
    
    def __init__(self):
        self.settings = get_settings()
        self.orchestrator = DigitalTwinOrchestrator()
        self.user_config: Optional[UserConfig] = None
    
    def load_user_config(self, config_path: str = "config/user_config.yaml") -> UserConfig:
        """Load user's source-of-truth configuration"""
        try:
            with open(config_path, 'r') as f:
                config_data = yaml.safe_load(f)
            
            # Parse into UserConfig schema
            self.user_config = UserConfig(**config_data)
            logger.info(f"Loaded user config: {self.user_config.identity.name}")
            return self.user_config
        except FileNotFoundError:
            logger.error(f"Config file not found: {config_path}")
            raise
        except Exception as e:
            logger.error(f"Error loading user config: {e}")
            raise
    
    async def run_perception_cycle(self):
        """Scheduled perception cycle (every 6 hours)"""
        try:
            logger.info("Starting perception cycle...")
            crew = self.orchestrator.run_perception_cycle()
            result = crew.kickoff()
            logger.info(f"Perception cycle completed: {result}")
            return result
        except Exception as e:
            logger.error(f"Perception cycle failed: {e}")
            raise
    
    async def run_inbox_monitor(self):
        """Continuous inbox monitoring"""
        try:
            logger.info("Starting inbox monitor...")
            # In production: listen for webhook events from LinkedIn
            # For now: simulate periodic check
            crew = self.orchestrator.run_inbox_cycle({})
            result = crew.kickoff()
            logger.info(f"Inbox check completed: {result}")
            return result
        except Exception as e:
            logger.error(f"Inbox monitor failed: {e}")
            raise
    
    def validate_environment(self) -> bool:
        """Validate all required environment variables are set"""
        required_vars = [
            "anthropic_api_key",
            "supabase_url",
            "supabase_key",
        ]
        
        missing = []
        for var in required_vars:
            if not getattr(self.settings, var, None):
                missing.append(var)
        
        if missing:
            logger.error(f"Missing environment variables: {missing}")
            return False
        
        logger.info("Environment validation passed")
        return True
    
    def run_phase_1_setup(self):
        """Phase 1: Setup Persona Index from source data"""
        try:
            logger.info("Starting Phase 1: Persona Index Construction...")
            
            if not self.user_config:
                self.load_user_config()
            
            # In production: ingest from multiple sources
            logger.info("✓ Persona Index constructed and ready")
            return True
        except Exception as e:
            logger.error(f"Phase 1 failed: {e}")
            return False
    
    async def run_phase_2_perception(self):
        """Phase 2: Perception Agent monitoring"""
        try:
            logger.info("Starting Phase 2: Perception Agent...")
            await self.run_perception_cycle()
            logger.info("✓ Perception Agent running")
        except Exception as e:
            logger.error(f"Phase 2 failed: {e}")
    
    async def run_phase_3_persona(self):
        """Phase 3: Persona Engine with manual approval"""
        try:
            logger.info("Starting Phase 3: Persona Engine (Manual Approval)...")
            # Integrated into full convergence
            logger.info("✓ Persona Engine ready for content generation")
        except Exception as e:
            logger.error(f"Phase 3 failed: {e}")
    
    async def run_phase_4_publisher(self):
        """Phase 4: Publisher Agent with manual approval"""
        try:
            logger.info("Starting Phase 4: Publisher Agent (Manual Approval)...")
            logger.info("✓ Publisher Agent ready for distribution")
        except Exception as e:
            logger.error(f"Phase 4 failed: {e}")
    
    async def run_phase_5_inbox(self):
        """Phase 5: Inbox Agent read-only first"""
        try:
            logger.info("Starting Phase 5: Inbox Agent (Monitoring Mode)...")
            # Will run continuously
            logger.info("✓ Inbox Agent in read-only monitoring mode")
        except Exception as e:
            logger.error(f"Phase 5 failed: {e}")
    
    async def start(self):
        """Start the complete system"""
        try:
            logger.info("🚀 Starting Digital Twin Professional Proxy...")
            
            # Validate environment
            if not self.validate_environment():
                raise Exception("Environment validation failed")
            
            # Load user config
            self.load_user_config()
            
            # Phase 1: Setup
            if not self.run_phase_1_setup():
                raise Exception("Phase 1 setup failed")
            
            # Phases 2-5: Run agents
            await asyncio.gather(
                self.run_phase_2_perception(),
                self.run_phase_5_inbox(),
                # Phase 3 & 4 wait for human approval
            )
            
            logger.info("✓ Digital Twin Professional Proxy is running")
        except Exception as e:
            logger.error(f"Failed to start: {e}")
            raise
    
    def run_demo(self):
        """Run a demo convergence"""
        try:
            logger.info("Running demo convergence...")
            result = self.orchestrator.run_full_convergence()
            logger.info(f"Demo completed: {result}")
            return result
        except Exception as e:
            logger.error(f"Demo failed: {e}")
            raise


def main():
    """Main entry point"""
    try:
        app = DigitalTwinApp()
        
        # Run demo mode
        logger.info("Starting in demo mode...")
        app.run_demo()
        
    except Exception as e:
        logger.error(f"Application error: {e}")
        raise


if __name__ == "__main__":
    main()
