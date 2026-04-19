# Digital Twin Professional Proxy — Structured Workflow

## System Overview

This is a **multi-agent orchestration system** designed to autonomously manage your professional presence across platforms, with human-in-the-loop escalation for high-stakes decisions.

---

## Agent Architecture

### The Four Agents

**Agent 1 — Perception Agent (The Watcher)**
Continuously monitors external signals and your own platforms.

**Agent 2 — Persona Engine (The Brain)**
Maintains your vectorized identity and generates tailored content.

**Agent 3 — Publisher Agent (The Voice)**
Schedules and distributes content across platforms.

**Agent 4 — Inbox Agent (The Gatekeeper)**
Handles initial DM/lead qualification and escalation.

---

## Phase 1 — Vectorized Persona Construction

This is the foundation. Before any agent can act on your behalf, the system needs to deeply *understand* you.

```
Data Ingestion Sources
│
├── GitHub API          → Repos, commit messages, README files, languages used, stars
├── LinkedIn Profile    → Skills, experience, endorsements, post history
├── Technical Blogs     → Dev.to / Medium / Hashnode articles (if any)
└── Manual Input File   → A "source of truth" YAML you maintain
                          (current projects, salary range, roles you want, hard NOs)
```

**Chunking and Embedding Strategy**

Each piece of content is broken into semantic chunks and stored in a vector database (e.g., Pinecone or Weaviate) tagged with metadata:

| Field | Example |
|---|---|
| `content_type` | project_description |
| `domain` | backend_dev / forensics |
| `recency` | 2025-06 |
| `confidence` | high / inferred |
| `audience_suitability` | recruiter, dev, both |

The resulting vector store is your **Persona Index** — the source of truth every agent queries before acting.

---

## Phase 2 — Perception Agent Workflow

```
TRIGGER: Scheduled cron (every 6 hours) OR webhook event

┌─────────────────────────────────────────────────┐
│              PERCEPTION AGENT                   │
│                                                 │
│  1. Pull trending topics from:                  │
│     - Hacker News API (top 30 stories)          │
│     - Dev.to trending tags                      │
│     - LinkedIn trending hashtags                │
│     - ArXiv CS/forensics new papers             │
│                                                 │
│  2. Run relevance scoring against Persona Index │
│     → Cosine similarity against your domains   │
│     → Score threshold: > 0.72 = relevant        │
│                                                 │
│  3. Classify trend type:                        │
│     [A] Aligns with existing project (SachAI)  │
│     [B] Adjacent skill gap you should mention  │
│     [C] Pure noise → discard                   │
│                                                 │
│  4. Package relevant trends as a               │
│     "Content Brief" → hand off to Persona Engine│
└─────────────────────────────────────────────────┘
```

**Output Schema — Content Brief**
```json
{
  "trend_topic": "LLM-based evidence analysis in digital forensics",
  "relevance_score": 0.89,
  "matched_projects": ["SachAI"],
  "suggested_angle": "How SachAI addresses this exact problem",
  "urgency": "high",
  "target_audience": ["recruiter", "dev"]
}
```

---

## Phase 3 — Persona Engine Workflow

This is the most critical agent. It generates content that sounds **authentically like you.**

```
INPUT: Content Brief from Perception Agent

┌──────────────────────────────────────────────────────────┐
│                    PERSONA ENGINE                        │
│                                                          │
│  Step 1 — Context Retrieval (RAG)                        │
│  Query Persona Index with trend topic                    │
│  Retrieve top-5 most relevant chunks about your work     │
│                                                          │
│  Step 2 — Audience Forking                               │
│  Generate TWO variants of every piece of content:        │
│                                                          │
│  [RECRUITER VERSION]          [DEV VERSION]              │
│  • Lead with impact metrics   • Lead with architecture   │
│  • Avoid jargon               • Include stack details    │
│  • Emphasize soft skills      • Discuss tradeoffs        │
│  • CTA: "Open to roles in X"  • CTA: "Let's discuss X"  │
│                                                          │
│  Step 3 — Tone Calibration                               │
│  Run output through a "voice consistency" check:         │
│  → Compare against your past posts (stored in index)    │
│  → Flag if confidence < 0.8 (too generic, not you)      │
│                                                          │
│  Step 4 — Human Review Gate                              │
│  Package both variants → Send to YOUR review queue      │
│  You get a Notion/Telegram notification:                 │
│  "Ready to review: 2 posts about SachAI + forensics"    │
│  Options: [Approve] [Edit] [Discard]                     │
└──────────────────────────────────────────────────────────┘
```

> **Critical Design Decision:** The system *never* auto-posts without your approval on the first 30 days. After that, you can configure a "trust threshold" where high-confidence drafts post automatically.

---

## Phase 4 — Publisher Agent Workflow

```
INPUT: Approved content from your review queue

┌─────────────────────────────────────────────────────┐
│                  PUBLISHER AGENT                    │
│                                                     │
│  1. Optimal Timing Module                           │
│     Query LinkedIn engagement data for your         │
│     follower timezone distribution                  │
│     → Best slots: Tue-Thu, 8-9AM or 5-6PM IST      │
│                                                     │
│  2. Platform Formatting                             │
│     LinkedIn → Hook line + 3-5 paras + hashtags    │
│     Twitter/X → Thread version (if enabled)         │
│     GitHub    → Update README with project summary  │
│                                                     │
│  3. Hashtag Intelligence                            │
│     Pull hashtags from Perception Agent's trending  │
│     list, filtered for relevance ≥ 0.65             │
│                                                     │
│  4. Post & Log                                      │
│     → Publish via LinkedIn API                      │
│     → Store in Post Log with timestamp + version   │
│     → Update Persona Index with new post embedding  │
│                                                     │
│  5. Engagement Monitoring (48 hrs post-publish)     │
│     Track: Views, Reactions, Comments, Reposts      │
│     Feed performance back → improve future briefs  │
└─────────────────────────────────────────────────────┘
```

---

## Phase 5 — Inbox Agent Workflow

This is the most sensitive agent. It handles DMs and must **never misrepresent you.**

```
TRIGGER: New DM received on LinkedIn

┌──────────────────────────────────────────────────────────────┐
│                     INBOX AGENT                              │
│                                                              │
│  Step 1 — Sender Classification                              │
│  Analyze sender profile:                                     │
│  → [Recruiter] Company, title, history of recruiter posts   │
│  → [Dev/Peer] Technical background, mutual connections       │
│  → [Spam/Bot] No profile depth → Auto-archive               │
│                                                              │
│  Step 2 — Intent Parsing                                     │
│  Extract what they actually want:                            │
│  • Role inquiry      → Check your "open to" preferences     │
│  • Project question  → Query Persona Index for answer       │
│  • Collaboration ask → Flag for your personal response      │
│  • Speaking/event    → Flag for your personal response      │
│                                                              │
│  Step 3 — Response Generation (Recruiter Flow)               │
│                                                              │
│  IF role matches your preferences (YAML source of truth):   │
│  → Draft warm acknowledgment                                 │
│  → Share relevant project context from Persona Index         │
│  → "I'll review your message and follow up shortly"          │
│  → Send YOU an escalation alert with full context            │
│                                                              │
│  IF role does NOT match preferences:                         │
│  → Draft polite decline with redirect                        │
│  → Log interaction for your weekly review                    │
│                                                              │
│  Step 4 — Escalation Package (sent to you)                   │
│  ┌────────────────────────────────────────────┐              │
│  │ 🚨 SOFT LEAD DETECTED                      │              │
│  │ Sender: [Name], [Company], [Role]          │              │
│  │ Intent: Role inquiry — Backend Dev         │              │
│  │ Match Score: 87% (strong match)            │              │
│  │ Draft Reply: [attached]                    │              │
│  │ Their Profile: [link]                      │              │
│  │ Actions: [Send Draft] [Edit] [Handle Self] │              │
│  └────────────────────────────────────────────┘              │
└──────────────────────────────────────────────────────────────┘
```

**Hard Rules for Inbox Agent (Non-Negotiable)**

The agent must always identify its draft nature to you before sending. It never commits to interviews, timelines, or salary discussions. Any message implying your availability must be verified against a connected calendar. If intent is ambiguous, it escalates — it never guesses.

---

## System Integration Map

```
┌────────────────────────────────────────────────────────────────────┐
│                        ORCHESTRATOR LAYER                          │
│              (LangGraph / CrewAI / Custom State Machine)           │
└──────────────┬─────────────────────────────────────┬──────────────┘
               │                                     │
    ┌──────────▼──────────┐               ┌──────────▼──────────┐
    │   PERCEPTION AGENT  │               │    INBOX AGENT      │
    │   GitHub API        │               │   LinkedIn DM API   │
    │   LinkedIn API      │               │   Calendar API      │
    │   HN / Dev.to APIs  │               │   Telegram (alerts) │
    └──────────┬──────────┘               └──────────┬──────────┘
               │                                     │
    ┌──────────▼──────────────────────────────────────▼──────────┐
    │                      PERSONA ENGINE                        │
    │              Vector DB (Pinecone / Weaviate)               │
    │         LLM Core: Claude Sonnet via Anthropic API          │
    └──────────────────────────┬─────────────────────────────────┘
                               │
                    ┌──────────▼──────────┐
                    │   PUBLISHER AGENT   │
                    │   LinkedIn API      │
                    │   GitHub API        │
                    │   Notion (log)      │
                    └─────────────────────┘
```

---

## Implementation Roadmap

### Week 1–2 — Foundation
Build the Persona Index. Write your source-of-truth YAML. Set up your vector DB and embed all existing GitHub READMEs, LinkedIn posts, and project docs. This is the hardest and most important step.

### Week 3–4 — Perception + Publisher
Build the Perception Agent with cron triggers. Wire up the Publisher Agent with manual approval flow only. Get comfortable reviewing drafts before anything is automated.

### Week 5–6 — Persona Engine Tuning
Evaluate the quality of generated content. Tune the audience-forking prompts until both Recruiter and Dev versions feel authentically like you. Adjust the voice-consistency threshold.

### Week 7–8 — Inbox Agent (Read-Only First)
Deploy the Inbox Agent in monitoring-only mode. It classifies and drafts but sends nothing. Review every draft for 2 weeks to calibrate its judgment before enabling send.

### Week 9+ — Trust Threshold Calibration
Gradually enable automation for low-risk actions (scheduling approved posts). Keep high-stakes actions (DM responses) human-approved indefinitely.

---

## Your "Source of Truth" YAML — What You Maintain Manually

```yaml
identity:
  name: [Your Name]
  current_role: Marketing Coordinator + Student Leader
  domains: [Backend Development, Digital Forensics, AI/ML]

availability:
  open_to_roles: true
  preferred_roles: [Backend Engineer, Forensics Analyst, ML Engineer]
  location_preference: [Remote, Hybrid - Lucknow/Delhi NCR]
  notice_period: "2 weeks"
  hard_no_roles: [Pure Sales, Non-technical PM]

projects:
  - name: SachAI
    status: active
    description: "AI-powered fact verification system"
    shareable: true
    github_link: [URL]

salary:
  share_with_agent: false   # agent NEVER discusses this
```

---

> This system treats your professional presence as a **product with uptime guarantees** — always on, always coherent, always calibrated to who you actually are. The key design philosophy is that **automation handles the volume, you handle the judgment.**
