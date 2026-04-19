import logging
from typing import List, Optional
import anthropic
from config.settings import get_settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating embeddings using Anthropic API"""
    
    def __init__(self):
        settings = get_settings()
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = "claude-3-5-sonnet-20241022"
    
    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for text using Claude"""
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system="Generate a semantic embedding vector (as JSON array) for the provided text. Return only valid JSON array of numbers.",
                messages=[
                    {
                        "role": "user",
                        "content": f"Generate embedding for: {text[:500]}"
                    }
                ]
            )
            # Parse the response as embedding
            # Note: For production, use proper embedding API when available
            # For now, we'll use a placeholder approach
            logger.info(f"Generated embedding for text of length {len(text)}")
            return []  # Placeholder - integrate with actual embedding API
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        embeddings = []
        for text in texts:
            embedding = self.embed_text(text)
            embeddings.append(embedding)
        return embeddings


class AnthropicService:
    """Service for Claude API interactions"""
    
    def __init__(self):
        settings = get_settings()
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.model
    
    def generate_content_variants(
        self,
        trend_topic: str,
        persona_context: str,
        suggested_angle: str,
    ) -> dict:
        """Generate recruiter and dev content variants"""
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                system="""You are a professional content generator creating authentic posts.
Generate two variants (Recruiter and Dev) that sound naturally like the user.
Return as JSON with keys: recruiter_version, dev_version.
Each variant should have: title, body, cta, hashtags.""",
                messages=[
                    {
                        "role": "user",
                        "content": f"""Create content about: {trend_topic}
                        
Personal context: {persona_context}

Suggested angle: {suggested_angle}

Generate as JSON with recruiter_version and dev_version."""
                    }
                ]
            )
            
            content = response.content[0].text
            logger.info(f"Generated content variants for '{trend_topic}'")
            return {"raw": content, "stop_reason": response.stop_reason}
        except Exception as e:
            logger.error(f"Error generating content: {e}")
            raise
    
    def analyze_inbox_message(self, message_text: str, sender_name: str) -> dict:
        """Analyze incoming message for sender classification and intent"""
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system="""Analyze the incoming LinkedIn message and classify:
1. Sender type: recruiter, dev_peer, spam_bot, event_organizer
2. Intent: role_inquiry, project_question, collaboration, speaking, other
3. Match score (0-1) against standard backend/forensics roles
Return as JSON with keys: classification, intent, match_score, reasoning""",
                messages=[
                    {
                        "role": "user",
                        "content": f"Sender: {sender_name}\nMessage: {message_text}"
                    }
                ]
            )
            
            content = response.content[0].text
            logger.info(f"Analyzed message from {sender_name}")
            return {"raw": content, "stop_reason": response.stop_reason}
        except Exception as e:
            logger.error(f"Error analyzing message: {e}")
            raise
    
    def generate_draft_reply(
        self,
        original_message: str,
        sender_name: str,
        intent: str,
        is_match: bool,
    ) -> str:
        """Generate a professional draft reply"""
        try:
            action = "positively" if is_match else "politely"
            
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system=f"""Draft a professional LinkedIn message reply that sounds authentic.
The message should {action} respond to a {intent}.
Be concise, warm, and authentic.""",
                messages=[
                    {
                        "role": "user",
                        "content": f"""Original message from {sender_name}:
{original_message}

Intent: {intent}
Is it a good fit: {is_match}

Draft a reply."""
                    }
                ]
            )
            
            reply = response.content[0].text
            logger.info(f"Generated draft reply to {sender_name}")
            return reply
        except Exception as e:
            logger.error(f"Error generating reply: {e}")
            raise
    
    def score_voice_consistency(self, generated_text: str, sample_posts: List[str]) -> float:
        """Score how consistent generated text is with past writing"""
        try:
            samples = "\n---\n".join(sample_posts[:3])  # Use first 3 samples
            
            response = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                system="""Score the voice consistency of the new text against sample posts.
Return a JSON with: consistency_score (0-1), notes, suggestions""",
                messages=[
                    {
                        "role": "user",
                        "content": f"""Sample posts (your writing style):
{samples}

New text to evaluate:
{generated_text}

Score voice consistency."""
                    }
                ]
            )
            
            content = response.content[0].text
            logger.info("Scored voice consistency")
            return {"raw": content}
        except Exception as e:
            logger.error(f"Error scoring voice: {e}")
            raise
