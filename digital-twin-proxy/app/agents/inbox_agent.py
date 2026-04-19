from crewai import Agent, Task
from crewai_tools import tool
from typing import Optional
import logging
from app.services.llm_service import AnthropicService
from app.utils.schemas import (
    SenderClassification, IntentType, InboxMessage, SenderProfile, ExtractedIntent
)

logger = logging.getLogger(__name__)


class InboxAgentSetup:
    """Setup and tools for Inbox Agent (The Gatekeeper)"""
    
    def __init__(self):
        self.llm_service = AnthropicService()
    
    @tool
    def classify_sender(self, sender_profile: dict) -> str:
        """Classify sender: recruiter, dev_peer, spam_bot, event_organizer"""
        # In production: analyze profile depth, company, role, mutual connections
        classification = "recruiter"  # Mock
        confidence = 0.87
        return f"Classification: {classification} (confidence: {confidence})"
    
    @tool
    def parse_intent(self, message_text: str, sender_type: str) -> str:
        """Extract intent: role_inquiry, project_question, collaboration, speaking"""
        try:
            result = self.llm_service.analyze_inbox_message(message_text, sender_type)
            return result.get("raw", "Could not parse intent")
        except Exception as e:
            logger.error(f"Error in parse_intent: {e}")
            return "Error parsing intent"
    
    @tool
    def check_role_preferences(self, role_title: str, company: str, user_preferences: dict) -> str:
        """Check if role matches user's open preferences"""
        is_match = role_title in user_preferences.get("preferred_roles", [])
        match_score = 0.87 if is_match else 0.25
        return f"Match score: {match_score}, is_match: {is_match}"
    
    @tool
    def generate_warm_response(self, message_text: str, sender_name: str) -> str:
        """Generate warm acknowledgment for matching roles"""
        try:
            draft = self.llm_service.generate_draft_reply(
                message_text,
                sender_name,
                "role_inquiry",
                is_match=True
            )
            return draft
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "Error generating response"
    
    @tool
    def generate_polite_decline(self, message_text: str, sender_name: str) -> str:
        """Generate polite decline for non-matching roles"""
        try:
            draft = self.llm_service.generate_draft_reply(
                message_text,
                sender_name,
                "role_inquiry",
                is_match=False
            )
            return draft
        except Exception as e:
            logger.error(f"Error generating decline: {e}")
            return "Error generating decline"
    
    @tool
    def create_escalation_alert(self, message_id: str, details: dict) -> str:
        """Package escalation for user review"""
        alert = f"""
🚨 SOFT LEAD DETECTED
Message ID: {message_id}
Sender: {details.get('sender_name', 'Unknown')}
Intent: {details.get('intent', 'Unknown')}
Match Score: {details.get('match_score', 0.0)}
---
Requires: User review and decision
        """
        return alert
    
    def create_agent(self) -> Agent:
        """Create Inbox Agent"""
        return Agent(
            role="Inbox Agent - The Gatekeeper",
            goal="Intelligently qualify and respond to DMs while protecting user from low-quality leads and maintaining authenticity",
            backstory="""You are the Gatekeeper - the first line of defense for the user's attention.
You handle all incoming LinkedIn DMs with surgical precision:
- Classify senders (recruiter, dev, spam, event organizer)
- Extract what they actually want
- Match against your preferences
- Draft responses for human approval

Most importantly: You NEVER misrepresent the user.
You escalate anything ambiguous, anything high-stakes, and anything outside your scope.
High rules: Always identify your draft nature. Never commit to interviews or timelines.
Any message implying availability must be verified against connected calendar.""",
            tools=[
                self.classify_sender,
                self.parse_intent,
                self.check_role_preferences,
                self.generate_warm_response,
                self.generate_polite_decline,
                self.create_escalation_alert
            ],
            verbose=True,
            allow_delegation=False
        )
    
    def create_tasks(self, agent: Agent) -> list:
        """Create tasks for Inbox Agent"""
        return [
            Task(
                description="""For each incoming LinkedIn DM:

1. SENDER CLASSIFICATION:
   - Analyze profile: company, title, recruiter post history
   - Check: mutual connections, profile depth
   - Classify as: [Recruiter] [Dev/Peer] [Spam/Bot] [Event Organizer] [Unknown]

2. INTENT PARSING:
   - Extract what they actually want
   - Roles: Job inquiry, Project advice, Collaboration, Speaking, Other

3. RESPONSE FLOW (Recruiter):
   IF role matches preferences:
   - Draft warm acknowledgment
   - Share relevant project context
   - "I'll review and follow up shortly"
   - Send escalation alert to user

   IF role does NOT match:
   - Draft polite decline with redirect
   - Log interaction (weekly review)

4. ESCALATION PACKAGE:
   - Message ID, Sender details, Intent, Match score
   - Draft reply (for user to send, edit, or handle themselves)
   - Profile link, Full context
   - Actions: [Send Draft] [Edit] [Handle Self] [Archive]

5. HARD RULES - NEVER BREAK:
   - Identify draft nature to user
   - Never commit to interviews/timelines/salary
   - Any availability claims verified against calendar
   - When ambiguous: ESCALATE (never guess)""",
                expected_output="""JSON object with:
- message_id
- sender_classification (recruiter/dev/spam/event/unknown)
- extracted_intent (role_inquiry/project_question/collab/speaking/other)
- role_title, company (if applicable)
- match_score (0-1)
- is_match_with_preferences (bool)
- recommended_action (send_draft/escalate/discard)
- draft_reply (text)
- confidence (0-1)
- requires_escalation (bool)
- escalation_reason (string)""",
                agent=agent,
            )
        ]
