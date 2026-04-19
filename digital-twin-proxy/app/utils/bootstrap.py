import logging
import json
from pathlib import Path
from typing import List, Dict, Any
import yaml
from datetime import datetime
import uuid

from app.services.vector_store import PersonaIndexClient
from app.utils.schemas import PersonaChunk, ContentType, Domain, Confidence, Audience
from config.settings import get_settings

logger = logging.getLogger(__name__)


class PersonaBootstrapper:
    """Bootstrap initial Persona Index from user data"""
    
    def __init__(self):
        self.vector_store = PersonaIndexClient()
        self.settings = get_settings()
        self.user_id = "default"  # In production: from auth
    
    def add_github_content(self, username: str):
        """Aggregate content from user's GitHub repositories"""
        logger.info(f"Bootstrapping GitHub content for {username}...")
        # Implementation would use GitHub API
        # Extract READMEs, commit messages, language stats
        pass
    
    def add_linkedin_content(self):
        """Import content from LinkedIn profile"""
        logger.info("Bootstrapping LinkedIn content...")
        # Would require LinkedIn API auth
        pass
    
    def add_manual_chunks(self, chunks_file: str):
        """Load chunks from JSON/YAML file"""
        try:
            with open(chunks_file, 'r') as f:
                if chunks_file.endswith('.yaml'):
                    data = yaml.safe_load(f)
                else:
                    data = json.load(f)
            
            for chunk_data in data.get('chunks', []):
                chunk = PersonaChunk(
                    content=chunk_data['content'],
                    content_type=ContentType(chunk_data['content_type']),
                    domain=[Domain(d) for d in chunk_data['domain']],
                    recency=chunk_data.get('recency', '2025-06'),
                    confidence=Confidence(chunk_data.get('confidence', 'medium')),
                    audience_suitability=[Audience(a) for a in chunk_data.get('audience_suitability', ['both'])],
                    metadata=chunk_data.get('metadata', {})
                )
                
                chunk_id = self.vector_store.add_chunk(chunk, self.user_id)
                logger.info(f"Added chunk: {chunk_id}")
            
            logger.info("✓ Persona Index bootstrapped")
        except Exception as e:
            logger.error(f"Error bootstrapping: {e}")
            raise
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of current Persona Index"""
        try:
            chunks = self.vector_store.get_all_chunks(self.user_id)
            
            domains_count = {}
            for chunk in chunks:
                for domain in chunk.domain:
                    domains_count[domain.value] = domains_count.get(domain.value, 0) + 1
            
            return {
                "total_chunks": len(chunks),
                "domains": domains_count,
                "content_types": list(set(c.content_type.value for c in chunks)),
                "confidence_distribution": {
                    "high": len([c for c in chunks if c.confidence == Confidence.HIGH]),
                    "medium": len([c for c in chunks if c.confidence == Confidence.MEDIUM]),
                    "low": len([c for c in chunks if c.confidence == Confidence.LOW]),
                },
            }
        except Exception as e:
            logger.error(f"Error getting summary: {e}")
            return {}


class ConfigHelper:
    """Helper utilities for configuration management"""
    
    @staticmethod
    def validate_user_config(config_path: str = "config/user_config.yaml") -> bool:
        """Validate user configuration file"""
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            
            required_sections = ['identity', 'availability', 'projects']
            for section in required_sections:
                if section not in config:
                    logger.error(f"Missing section: {section}")
                    return False
            
            logger.info("✓ Configuration valid")
            return True
        except Exception as e:
            logger.error(f"Configuration validation error: {e}")
            return False
    
    @staticmethod
    def create_example_config(output_path: str = "config/user_config.example.yaml"):
        """Create example configuration file"""
        example = {
            'identity': {
                'name': 'Your Name',
                'current_role': 'Your Role',
                'domains': ['backend_dev', 'ml_ai']
            },
            'availability': {
                'open_to_roles': True,
                'preferred_roles': ['Backend Engineer', 'ML Engineer'],
                'location_preference': ['Remote'],
                'notice_period': '2 weeks',
                'hard_no_roles': ['Sales', 'Non-technical PM']
            },
            'projects': [
                {
                    'name': 'Example Project',
                    'status': 'active',
                    'description': 'Description here',
                    'shareable': True,
                    'github_link': 'https://github.com/user/project'
                }
            ],
            'salary': {
                'share_with_agent': False
            }
        }
        
        with open(output_path, 'w') as f:
            yaml.dump(example, f, default_flow_style=False)
        
        logger.info(f"Created example config: {output_path}")


class LoggerSetup:
    """Configure logging for the application"""
    
    @staticmethod
    def setup(log_level: str = "INFO", log_file: str = "logs/app.log"):
        """Setup logging with both file and console handlers"""
        Path("logs").mkdir(exist_ok=True)
        
        logger_config = {
            'version': 1,
            'disable_existing_loggers': False,
            'formatters': {
                'standard': {
                    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
                },
                'detailed': {
                    'format': '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s'
                }
            },
            'handlers': {
                'console': {
                    'class': 'logging.StreamHandler',
                    'level': log_level,
                    'formatter': 'standard'
                },
                'file': {
                    'class': 'logging.FileHandler',
                    'level': log_level,
                    'formatter': 'detailed',
                    'filename': log_file
                }
            },
            'loggers': {
                '': {
                    'level': log_level,
                    'handlers': ['console', 'file']
                }
            }
        }
        
        import logging.config
        logging.config.dictConfig(logger_config)
        return logging.getLogger(__name__)
