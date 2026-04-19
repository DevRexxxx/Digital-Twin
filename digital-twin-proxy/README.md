# Digital Twin Professional Proxy

A sophisticated multi-agent orchestration system that autonomously manages your professional presence across platforms, with human-in-the-loop escalation for high-stakes decisions.

## 🏗️ System Architecture

### The Four Agents

1. **Perception Agent (The Watcher)**
   - Continuously monitors external signals: Hacker News, Dev.to, LinkedIn, ArXiv
   - Identifies trends relevant to your domains (Backend Dev, Digital Forensics, AI/ML)
   - Scores trends against your vectorized persona (threshold: 0.72)
   - Outputs: Content Briefs ready for Persona Engine

2. **Persona Engine (The Brain)**
   - Maintains your vectorized identity in Supabase pgvector
   - Retrieves relevant context using semantic search (RAG)
   - Generates TWO content variants: Recruiter-focused and Developer-focused
   - Scores voice consistency against past posts
   - Packages for human review before any posting

3. **Publisher Agent (The Voice)**
   - Calculates optimal posting times based on audience timezone distribution
   - Formats content for each platform (LinkedIn, Twitter, GitHub)
   - Publishes with proper hashtags and platform conventions
   - Monitors engagement metrics (views, reactions, comments, reposts)
   - Feeds metrics back for continuous improvement

4. **Inbox Agent (The Gatekeeper)**
   - Classifies incoming LinkedIn DMs: Recruiter, Dev/Peer, Spam, Event Organizer
   - Extracts intent: Role inquiry, Project question, Collaboration, Speaking
   - Matches against your preferences (roles, location, availability)
   - Drafts warm responses for matches, polite declines for mismatches
   - Escalates ambiguous or high-stakes messages to you
   - Never commits to interviews/timelines without your approval

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Docker & Docker Compose (optional)
- API Keys: Anthropic, Supabase, GitHub, LinkedIn (optional)

### Setup

**Option 1: Local Python**
```bash
# Clone/download the project
cd digital-twin-proxy

# Run setup script
bash setup.sh          # macOS/Linux
# or
setup.bat             # Windows

# Edit configuration
nano .env
nano config/user_config.yaml

# Install dependencies (if setup script didn't)
pip install -r requirements.txt

# Run migrations in Supabase
# Copy schema/migration.sql into your Supabase SQL editor and execute

# Start the system
python -m app.main
```

**Option 2: Docker**
```bash
# Setup
bash setup.sh

# Edit .env with your API keys
nano .env

# Start with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f digital-twin-proxy
```

### Configuration

1. **API Keys (.env)**
```bash
ANTHROPIC_API_KEY=sk-ant-...
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=eyJhbG...
GITHUB_TOKEN=ghp_...
LINKEDIN_TOKEN=...  # Optional
```

2. **Your Profile (config/user_config.yaml)**
```yaml
identity:
  name: Your Name
  current_role: Your Role
  domains: [backend_dev, digital_forensics, ml_ai]

availability:
  open_to_roles: true
  preferred_roles: [Backend Engineer, ML Engineer]
  location_preference: [Remote, Hybrid]

projects:
  - name: SachAI
    status: active
    description: AI-powered fact verification
    shareable: true
    github_link: https://github.com/...
```

---

## 📊 Implementation Phases

### Phase 1: Foundation (Week 1-2)
- Build Persona Index
- Embed GitHub READMEs, LinkedIn posts, project docs
- This is the hardest step but most important

### Phase 2: Perception (Week 3-4)
- Deploy Perception Agent with cron triggers
- Wire Publisher with manual approval only
- Review all draft posts before posting

### Phase 3: Tuning (Week 5-6)
- Evaluate generated content quality
- Tune recruiter/dev content split
- Adjust voice consistency threshold

### Phase 4: Inbox (Week 7-8)
- Deploy Inbox Agent in monitoring-only mode
- Review all drafts for 2 weeks
- Calibrate before enabling auto-send

### Phase 5: Trust Calibration (Week 9+)
- Gradually enable automation for low-risk actions
- Keep high-stakes actions (DMs) human-approved indefinitely

---

## 🔄 Workflow Examples

### Content Generation Workflow

```
Perception Agent (6-hour cycle)
    ↓ (finds trending topics)
Content Brief (e.g., "LLM-based evidence analysis in digital forensics")
    ↓
Persona Engine
    ├→ Recruiter Variant: "How SachAI's forensics analysis helps companies..."
    └→ Dev Variant: "Deep dive: We implemented evidence correlation using..."
    ↓
Human Review Queue (notification sent)
    ├→ Approve → Publisher Agent
    ├→ Edit → Back to Persona Engine
    └→ Discard → Log for analysis
    ↓
Publisher Agent
    ├→ Post to LinkedIn (optimal timing: Tue-Thu 8-9 AM IST)
    ├→ Format hashtags #BackendDev #DigitalForensics
    └→ Monitor engagement for 48 hours
```

### DM Handling Workflow

```
Recruiter DMs: "Hi, we have a Backend Engineer role at TechCorp..."
    ↓
Inbox Agent Classifies: Recruiter, Role Inquiry (match_score: 0.87)
    ↓
Check Preferences: Backend Engineer ✓ remote, notice_period ✓
    ↓
Generate Response: "Thanks for reaching out! I'm interested..."
    ↓
Escalation Package → You
    [Option 1] Send Draft
    [Option 2] Edit & Send
    [Option 3] Handle Personally
    ↓
Your Decision Actions Taken
```

---

## 🛠️ API Integrations

### Supported Platforms

| Platform | Read | Write | Events |
|----------|------|-------|--------|
| LinkedIn | ✓ | ✓ | 🔄 |
| GitHub | ✓ | ✓ | 🔄 |
| Twitter/X | ✓ | ✓ | 🔄 |
| Hacker News | ✓ | - | - |
| Dev.to | ✓ | - | - |
| ArXiv | ✓ | - | - |

---

## 📝 Key Design Decisions

1. **Human-in-the-Loop First 30 Days**
   - No automatic posting without approval initially
   - After 30 days, can configure trust thresholds for high-confidence content

2. **Voice Consistency Over Volume**
   - Threshold: 0.80 confidence
   - Content that feels generic or inauthentic gets flagged

3. **Escalation Default**
   - Inbox Agent escalates when score < 0.75 or intent ambiguous
   - Never guesses on high-stakes decisions

4. **Vectorized User Model**
   - All personal data chunked and embedded
   - Enables semantic search and RAG
   - Single source of truth in Persona Index

---

## 📊 Monitoring & Metrics

### Dashboard Data (via logs)
- **Perception**: Trends detected, relevance distribution
- **Persona Engine**: Content variants generated, voice consistency scores
- **Publisher**: Posts published, engagement metrics, best posting times
- **Inbox**: Messages processed, classifications, response rates

### Performance Tuning
- Track engagement rate by audience type (recruiter vs dev)
- Monitor voice consistency scores over time
- Analyze DM classification accuracy
- Adjust relevance threshold based on content performance

---

## 🔐 Security & Privacy

✅ **Implemented**
- Environment variables for all secrets
- Source-of-truth YAML for preferences (never exposed)
- Salary sharing disabled by default
- Inbox Agent never commits without explicit approval

⚠️ **Best Practices**
- Never share API keys in `.env` file to git
- Review escalated messages before responding
- Keep Persona Index up-to-date with new projects and skills
- Rotate API tokens regularly

---

## 🐛 Troubleshooting

### Logs
```bash
docker-compose logs -f digital-twin-proxy
# or
tail -f logs/app.log
```

### Common Issues

**Issue**: "Missing environment variables"
```bash
# Solution: Add all to .env
cp .env.example .env
nano .env
```

**Issue**: Vector table not found
```sql
-- Solution: Run migration in Supabase
-- Copy contents of schema/migration.sql to Supabase SQL editor and execute
```

**Issue**: Claude API errors
```bash
# Solution: Check API key and rate limits
curl -H "Authorization: Bearer $ANTHROPIC_API_KEY" \
  https://api.anthropic.com/v1/messages
```

---

## 📚 Documentation

- [System Overview](../digital_twin_professional_proxy.md) - Full architecture doc
- [Agent Workflows](./AGENTS.md) - Detailed agent task specifications
- [API Integration Guide](./API_GUIDE.md) - How to connect platforms
- [Deployment Guide](./DEPLOYMENT.md) - Production setup

---

## 🤝 Contributing

This is a personal professional proxy, but improvements welcome:
1. File issues for bugs or feature requests
2. Submit PRs for enhancements
3. Help with platform integrations

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🎯 Roadmap

- [ ] LinkedIn API authentication flow
- [ ] GitHub webhook integration
- [ ] Calendar sync (Google Calendar / Outlook)
- [ ] Slack notifications
- [ ] Discord bot integration
- [ ] Advanced embedding models (custom fine-tuning)
- [ ] Voice consistency with speaker diarization
- [ ] Competitive analysis (track influencers in your domain)
- [ ] Career progression predictor
- [ ] Salary negotiation assistant

---

## 💡 Philosophy

> "This system treats your professional presence as a **product with uptime guarantees** — always on, always coherent, always calibrated to who you actually are. Automation handles the volume, you handle the judgment."

The Digital Twin Professional Proxy is designed to amplify your professional voice without diluting your authenticity. It's your agent, but it speaks in YOUR voice and upholds YOUR values.

---

**Questions?** Check the FAQ section in the documentation or file an issue.
