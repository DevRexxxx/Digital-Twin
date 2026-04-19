from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ContentType(str, Enum):
    PROJECT_DESCRIPTION = "project_description"
    BLOG_POST = "blog_post"
    COMMIT_MESSAGE = "commit_message"
    SKILL = "skill"
    EXPERIENCE = "experience"
    ENDORSEMENT = "endorsement"


class Domain(str, Enum):
    BACKEND_DEV = "backend_dev"
    DIGITAL_FORENSICS = "digital_forensics"
    ML_AI = "ml_ai"
    FRONTEND = "frontend"
    DEVOPS = "devops"
    OTHER = "other"


class Confidence(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFERRED = "inferred"


class Audience(str, Enum):
    RECRUITER = "recruiter"
    DEV = "dev"
    BOTH = "both"


# ============= Vector Store Schemas =============

class PersonaChunk(BaseModel):
    """A semantic chunk of personal data stored in vector DB"""
    id: Optional[str] = None
    content: str
    content_type: ContentType
    domain: List[Domain]
    recency: str  # YYYY-MM format
    confidence: Confidence
    audience_suitability: List[Audience]
    embedding: Optional[List[float]] = None
    metadata: dict = Field(default_factory=dict)


class PersonaIndex(BaseModel):
    """Complete persona vectorized representation"""
    user_id: str
    chunks: List[PersonaChunk]
    created_at: datetime
    updated_at: datetime


# ============= Perception Agent Schemas =============

class Trend(BaseModel):
    """Detected trending topic"""
    topic: str
    source: str  # hacker_news, dev_to, linkedin, arxiv
    url: str
    summary: str
    timestamp: datetime


class ContentBrief(BaseModel):
    """Output from Perception Agent for Persona Engine"""
    trend_topic: str
    relevance_score: float
    matched_projects: List[str]
    suggested_angle: str
    urgency: str  # high, medium, low
    target_audiences: List[Audience]
    source_url: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)


# ============= Persona Engine Schemas =============

class ContentVariant(BaseModel):
    """One version of generated content (e.g., recruiter or dev)"""
    audience: Audience
    title: str
    body: str
    cta: str
    hashtags: List[str]
    confidence: float
    voice_consistency_score: float


class GeneratedContent(BaseModel):
    """Output from Persona Engine to review queue"""
    brief_id: str
    variants: List[ContentVariant]  # Usually 2: recruiter + dev
    raw_trend: ContentBrief
    requires_approval: bool = True
    created_at: datetime = Field(default_factory=datetime.now)


# ============= Publisher Agent Schemas =============

class PublishedPost(BaseModel):
    """Record of published content"""
    id: str
    platform: str  # linkedin, github, twitter
    content: str
    published_at: datetime
    scheduled_for: Optional[datetime] = None
    engagement: dict = Field(default_factory=dict)  # views, reactions, etc.
    variant_type: Audience


class PublisherMetrics(BaseModel):
    """Engagement metrics for optimization"""
    platform: str
    post_id: str
    views: int = 0
    reactions: int = 0
    comments: int = 0
    reposts: int = 0
    engagement_rate: float = 0.0


# ============= Inbox Agent Schemas =============

class SenderClassification(str, Enum):
    RECRUITER = "recruiter"
    DEV_PEER = "dev_peer"
    SPAM_BOT = "spam_bot"
    EVENT_ORGANIZER = "event_organizer"
    UNKNOWN = "unknown"


class IntentType(str, Enum):
    ROLE_INQUIRY = "role_inquiry"
    PROJECT_QUESTION = "project_question"
    COLLABORATION = "collaboration"
    SPEAKING = "speaking"
    OTHER = "other"


class InboxMessage(BaseModel):
    """Incoming DM to process"""
    message_id: str
    sender_id: str
    sender_name: str
    sender_profile_url: str
    message_text: str
    platform: str  # linkedin
    received_at: datetime
    processed: bool = False


class SenderProfile(BaseModel):
    """Analyzed sender information"""
    sender_id: str
    classification: SenderClassification
    company: Optional[str] = None
    role: Optional[str] = None
    mutual_connections: int = 0
    profile_depth_score: float = 0.0


class ExtractedIntent(BaseModel):
    """Parsed intent from message"""
    intent_type: IntentType
    role_title: Optional[str] = None
    company: Optional[str] = None
    match_score: float = 0.0
    is_match_with_preferences: bool = False


class DraftReply(BaseModel):
    """Generated response draft"""
    to: str
    subject: Optional[str] = None
    body: str
    requires_escalation: bool = False
    escalation_reason: Optional[str] = None


class EscalationPackage(BaseModel):
    """Package sent to user for decision"""
    message_id: str
    original_message: InboxMessage
    sender_profile: SenderProfile
    extracted_intent: ExtractedIntent
    draft_reply: DraftReply
    confidence: float
    recommended_action: str  # "send_draft", "escalate", "discard"
    created_at: datetime = Field(default_factory=datetime.now)


# ============= User Configuration =============

class ProjectConfig(BaseModel):
    """Project information from source of truth"""
    name: str
    status: str  # active, archived, planned
    description: str
    shareable: bool
    github_link: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class UserIdentity(BaseModel):
    """User identity configuration"""
    name: str
    current_role: str
    domains: List[Domain]
    bio: Optional[str] = None


class UserAvailability(BaseModel):
    """Availability configuration"""
    open_to_roles: bool
    preferred_roles: List[str]
    location_preference: List[str]
    notice_period: str
    hard_no_roles: List[str]


class UserConfig(BaseModel):
    """Complete user source-of-truth configuration"""
    identity: UserIdentity
    availability: UserAvailability
    projects: List[ProjectConfig]
    share_salary: bool = False
    salary_range: Optional[dict] = None
