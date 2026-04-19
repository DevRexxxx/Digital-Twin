# Agent Workflows & Specifications

## 1. Perception Agent - The Watcher

### Purpose
Continuously monitor external signals and identify trends relevant to the user's professional domains.

### Trigger
- Scheduled: Every 6 hours (cron)
- Event-based: New trending topic detected

### Input Sources
```
1. Hacker News      → Top 30 stories
2. Dev.to           → Trending tags
3. LinkedIn         → Trending hashtags (if API available)
4. ArXiv            → New papers (CS/Forensics categories)
```

### Workflow Steps

```
START
  ↓
1. FETCH TRENDS from all sources
   - Get top N items from each
   - Parse URLs, titles, descriptions
   ↓
2. SCORE RELEVANCE (cosine similarity)
   - Query embedding: trend_topic
   - Search against Persona Index
   - Similarity threshold: 0.72
   ↓
3. CLASSIFY TREND
   [A] Aligns with existing project (SachAI, Forensics Toolkit)
   [B] Adjacent skill gap (should mention)
   [C] Pure noise (discard)
   ↓
4. PACKAGE CONTENT BRIEF
   - trend_topic
   - relevance_score (float 0-1)
   - matched_projects (array)
   - suggested_angle (string)
   - urgency (high/medium/low)
   - target_audiences [recruiter, dev, both]
   ↓
5. OUTPUT → Persona Engine
END
```

### Output Schema
```json
{
  "content_briefs": [
    {
      "trend_topic": "LLM-based evidence analysis in digital forensics",
      "relevance_score": 0.89,
      "matched_projects": ["SachAI", "Digital Forensics Toolkit"],
      "suggested_angle": "How SachAI's vectorized approach solves this exact problem",
      "urgency": "high",
      "target_audiences": ["recruiter", "dev"],
      "source_url": "https://hackernews.com/item/xxx",
      "created_at": "2025-06-15T12:00:00Z"
    }
  ]
}
```

### Metrics to Track
- Trends detected per cycle
- Relevance score distribution
- Classification breakdown [A/B/C]
- User engagement with generated briefs

---

## 2. Persona Engine - The Brain

### Purpose
Generate authentic, audience-targeted content that reflects the user's voice, expertise, and values.

### Trigger
- Manual: User initiates (future: approved Content Brief)
- Scheduled: Process pending Content Briefs

### Context Sources
- Persona Index (vector DB)
- User's past LinkedIn posts
- GitHub commits & README files
- Blog posts (Dev.to, Medium, etc.)

### Workflow Steps

```
INPUT: Content Brief
  ↓
1. CONTEXT RETRIEVAL (RAG)
   - Generate embedding for trend_topic
   - Search Persona Index: top-5 similar chunks
   - Filter: relevant domains + high confidence
   ↓
2. AUDIENCE FORKING - Generate TWO variants
   
   RECRUITER VARIANT:
   - Lead with impact metrics
   - Highlight soft skills
   - Company culture alignment
   - CTA: "Open to roles in X"
   - Tone: Professional, leadership-focused
   
   DEVELOPER VARIANT:
   - Lead with architecture/technical approach
   - Include stack, frameworks, design decisions
   - Discuss tradeoffs & lessons learned
   - CTA: "Let's discuss X"
   - Tone: Technical, deep-dive, collaborative
   ↓
3. VOICE CALIBRATION
   - Extract sample past posts
   - Score both variants against style
   - Confidence threshold: > 0.80
   - Flag < 0.80 for review
   ↓
4. PACKAGE GENERATED CONTENT
   - content_brief_id
   - recruiter_variant {title, body, cta, hashtags}
   - dev_variant {title, body, cta, hashtags}
   - requires_approval: true (first 30 days)
   ↓
OUTPUT → Review Queue (notification to user)
END
```

### Output Schema
```json
{
  "brief_id": "brief_001",
  "variants": [
    {
      "audience": "recruiter",
      "title": "[Professional Title]",
      "body": "[Long-form content...]",
      "cta": "Open to Backend Engineer roles in remote or Delhi NCR",
      "hashtags": ["#BackendDev", "#TechLeadership"],
      "confidence": 0.92,
      "voice_consistency_score": 0.87
    },
    {
      "audience": "dev",
      "title": "[Technical Title]",
      "body": "[Technical deep-dive...]",
      "cta": "Would love to discuss optimization approaches",
      "hashtags": ["#SystemsDesign", "#Python"],
      "confidence": 0.89,
      "voice_consistency_score": 0.91
    }
  ],
  "requires_approval": true,
  "created_at": "2025-06-15T12:30:00Z"
}
```

### Review Queue Actions
```
PENDING CONTENT
├─ [✓] Ready to Review
│       └─ Click to see both variants
├─ [✎] Edit
│       └─ Manually adjust content
├─ [✗] Discard
│       └─ Not interested, log for analysis
└─ [→] Approve & Proceed
        └─ Send to Publisher Agent
```

### Content Components

**Title** (50-60 chars)
- Hook + context
- Contains power words
- Searchable keywords

**Body** (LinkedIn post standard)
- Opening hook (2-3 lines)
- 3-5 main points
- Personal insight/lesson
- Clear CTA

**CTAs by Type**
- Recruiter: "Open to X role at Y companies"
- Dev: "Let's discuss..." or "Curious about your approach"

---

## 3. Publisher Agent - The Voice

### Purpose
Distribute approved content across platforms with optimal timing and engagement tracking.

### Trigger
- Manual: User approves from review queue
- Scheduled: Post from content calendar

### Timeline
- **Optimal post time**: Tue-Thu 8-9 AM or 5-6 PM IST
  (Calculated from follower timezone distribution)
- **Monitoring window**: 48 hours post-publish

### Workflow Steps

```
INPUT: Approved Content
  ↓
1. OPTIMAL TIMING MODULE
   - Query follower timezone distribution
   - LinkedIn recommendation: weekday morning/evening
   - Consider: Type of content, target audience
   - Schedule post for calculated optimal time
   ↓
2. PLATFORM FORMATTING
   
   LINKEDIN:
   - Hook + 3-5 paragraphs
   - Line breaks for readability
   - Max 5-7 hashtags
   - CTA clear and visible
   
   TWITTER/X (if enabled):
   - Thread format
   - Character limit adherence
   - Hashtags: 3-5
   
   GITHUB:
   - Update project README
   - Add to "Latest Updates" section
   - Link to published posts
   ↓
3. HASHTAG INTELLIGENCE
   - Pull trending tags from Perception Agent
   - Filter for relevance >= 0.65
   - Mix: popular + niche
   - Max 7 per platform
   ↓
4. POST & LOG
   - Publish via platform API
   - Store in published_posts table
   - Log: platform, post_id, timestamp, version
   - Update Persona Index with new embedding
   ↓
5. ENGAGEMENT MONITORING (48 hrs)
   - Poll: views, reactions, comments, reposts
   - Calculate engagement rate
   - Store metrics in published_posts.engagement
   ↓
6. OPTIMIZATION FEEDBACK
   - High engagement = similar topics/style?
   - Low engagement = adjust angle?
   - Feed metrics → Perception Agent tuning
   
OUTPUT → Logs, Metrics, Updated Persona Index
END
```

### Output Schema
```json
{
  "platform": "linkedin",
  "post_id": "7192837465",
  "content": "[Published text with formatting]",
  "published_at": "2025-06-15T13:00:00Z",
  "scheduled_for": "2025-06-15T13:00:00Z",
  "hashtags": ["#BackendDev", "#AI", "#Forensics"],
  "engagement": {
    "views": 2150,
    "reactions": 87,
    "comments": 12,
    "reposts": 4,
    "engagement_rate": 0.047
  },
  "variant_type": "recruiter"
}
```

### Best Practices
- Post diverse content types (technical + leadership)
- Vary CTAs (discussion vs. role interest)
- Monitor engagement patterns
- Adjust frequency based on response
- Engage with comments within 24 hours

---

## 4. Inbox Agent - The Gatekeeper

### Purpose
Intelligently qualify and respond to incoming messages while protecting authenticity and user time.

### Trigger
- Event: New LinkedIn DM received
- Polling: Check inbox every 30 minutes (fallback)

### Processing Pipeline

```
INCOMING MESSAGE
  ↓
1. SENDER CLASSIFICATION
   ├─ RECRUITER SIGNALS:
   │  ├─ "Company, [Title], Recruiting" in about section
   │  ├─ Frequent recruiter-pattern posts
   │  ├─ Multiple connections in recruiting
   │  └─ Profile suggests professional recruiter
   │
   ├─ DEV/PEER SIGNALS:
   │  ├─ Technical background detectable
   │  ├─ Mutual technical connections
   │  ├─ Contributions to repositories
   │  └─ Technical skill endorsements
   │
   ├─ SPAM/BOT SIGNALS:
   │  ├─ Generic greeting + link
   │  ├─ No real profile depth
   │  ├─ Suspicious URL patterns
   │  └─ Bulk message templates detected
   │
   └─ CONFIDENCE SCORE: 0-1
   ↓
2. INTENT EXTRACTION
   ├─ ROLE_INQUIRY
   │  └─ Keywords: "hiring", "roles", "positions", "team"
   ├─ PROJECT_QUESTION
   │  └─ Keywords: "question", "help", "how did you"
   ├─ COLLABORATION
   │  └─ Keywords: "partner", "collaborate", "joint"
   ├─ SPEAKING
   │  └─ Keywords: "speak", "conference", "talk"
   └─ OTHER
   ↓
3. RELEVANCE MATCHING (for role inquiries)
   - Desired role vs. user's preferred_roles
   - Location vs. user's location_preference
   - Hard NOs vs. user's hard_no_roles
   - Match score: 0-1 (0.75+ = good match)
   ↓
4. RESPONSE GENERATION
   
   IF MATCH (score >= 0.75):
   ├─ Warm acknowledgment
   ├─ Relevant project context
   ├─ "I'll review and respond soon"
   └─ Professional tone
   
   IF NOT MATCH (score < 0.75):
   ├─ Polite thank-you
   ├─ Why it doesn't fit
   ├─ Alternative path (if any)
   └─ Keep door open
   
   IF AMBIGUOUS:
   └─ ESCALATE (user decides)
   ↓
5. ESCALATION PACKAGE
   {
     "message_id": "abc123",
     "sender": {...},
     "classification": "recruiter (0.87)",
     "intent": "role_inquiry",
     "match_score": 0.82,
     "draft_reply": "[generated text]",
     "actions": [
       "🟢 Send Draft",
       "✏️ Edit & Send",
       "👤 Handle Personally",
       "🗑️ Archive"
     ]
   }
   ↓
6. USER DECISION → ACTION TAKEN
   ├─ Send Draft: Post immediately
   ├─ Edit & Send: Modify then post
   ├─ Handle Personally: Log for review
   └─ Archive: No response, learn pattern
END
```

### Hard Rules (Non-Negotiable)

🚨 **THE GATEKEEPER NEVER:**
1. ❌ Commits to interview dates/times without calendar check
2. ❌ Discusses salary without explicit user permission
3. ❌ Implies guaranteed availability
4. ❌ Makes promises on behalf of user
5. ❌ Sends without identifying as AI draft
6. ❌ Guesses when intent is ambiguous

✅ **ALWAYS:**
1. Identify draft nature to user
2. Escalate high-stakes messages
3. Flag confidence < 0.80
4. Reference user's preferences
5. Keep sender profile linked for review

### Output Schema
```json
{
  "message_id": "msg_789",
  "original_message": {
    "from": "john_recruiter",
    "text": "[Full message text]"
  },
  "analysis": {
    "sender_classification": "recruiter",
    "classification_confidence": 0.92,
    "intent": "role_inquiry",
    "role_title": "Backend Engineer",
    "company": "TechCorp",
    "match_score": 0.87,
    "is_match_preferred": true
  },
  "draft_reply": "[Generated response text]",
  "recommended_action": "send_draft",
  "confidence": 0.85,
  "requires_escalation": false,
  "created_at": "2025-06-15T14:30:00Z"
}
```

### Processing Priority
```
1. [HIGH]   Matching roles + high confidence → Warm draft
2. [HIGH]   Ambiguous intent or low confidence → Escalate
3. [MEDIUM] Non-matching roles → Polite decline
4. [LOW]    Spam/suspicious → Archive
5. [IGNORE] Duplicates/bulk messages → Silent filter
```

---

## Agent Communication

### Inter-Agent Handoff Format

```
Perception → Persona Engine
  └─ ContentBrief (JSON with trend info)

Persona Engine → Publisher Agent
  └─ GeneratedContent (JSON with variants)

Publisher Agent → Persona Engine (feedback)
  └─ PublisherMetrics (JSON with engagement)

Inbox Agent → User (escalation)
  └─ EscalationPackage (JSON with full context)
```

### State Machine
```
Perception Cycle Complete
    ↓
Content Brief Available
    ↓
User Notified (optional)
    ↓
Persona Engine Processing
    ↓
Generated Content in Review Queue
    ↓
User Reviews (Approve/Edit/Discard)
    ↓
If Approved → Publisher Agent
    ↓
Post Published + Monitored
    ↓
Metrics Stored + Analyzed
    ↓
Awaiting Next Cycle
```

---

## Tuning Parameters

| Parameter | Default | Range | Impact |
|-----------|---------|-------|--------|
| relevance_threshold | 0.72 | 0.5-0.9 | Trend quality vs quantity |
| voice_consistency_threshold | 0.80 | 0.7-0.95 | Content authenticity |
| trust_threshold | 0.80 | 0.5-0.95 | Auto-post confidence |
| escalation_threshold | 0.75 | 0.5-0.95 | Inbox classification confidence |

---

## Failure Modes & Fallbacks

| Failure | Detection | Action |
|---------|-----------|--------|
| API rate limit | HTTP 429 | Backoff exponential retry |
| Vector DB down | Connection error | Queue messages, resume when up |
| LLM timeout | >60s no response | Log, escalate, try simpler prompt |
| Ambiguous message | confidence < 0.60 | Auto-escalate to user |
| Missing context | <3 Persona chunks | Use defaults + flag for enrichment |

---

## Performance Targets

- **Perception**: <5s per cycle
- **Persona Engine**: <15s per Content Brief
- **Publisher**: <3s to post
- **Inbox**: <2s message classification

---

## Security Considerations

- Never log full message content with PII
- Mask sender names in debug outputs
- Salary info never processed/stored
- Verify calendar access before committing availability
- Audit all messages sent by agent
