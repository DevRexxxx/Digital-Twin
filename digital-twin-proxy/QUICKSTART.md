# Quick Start: Create Your First Digital Twin

## 🎯 Goal
Get your first Content Brief through the complete system in 30 minutes.

---

## Step 1: Setup (5 minutes)

```bash
# 1a. Clone/download project
cd digital-twin-proxy

# 1b. Create .env
cp .env.example .env

# Add your API keys
ANTHROPIC_API_KEY=sk-ant-...
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=eyJhbG...
```

## Step 2: Configure Profile (5 minutes)

Edit `config/user_config.yaml`:

```yaml
identity:
  name: "Your Name"
  current_role: "Your Role"
  domains: [backend_dev, ml_ai]  # Your main domains

availability:
  open_to_roles: true
  preferred_roles: ["Backend Engineer", "ML Engineer"]
  location_preference: ["Remote"]

projects:
  - name: "Your Project Name"
    status: "active"
    description: "What it does"
    shareable: true
    github_link: "https://github.com/you/project"
```

## Step 3: Setup Database (5 minutes)

1. **Create Supabase account** (free tier OK)
   - Go to supabase.com
   - Create new project
   - Get URL from project settings

2. **Run migrations**
   - Open Supabase SQL editor
   - Copy contents of `schema/migration.sql`
   - Paste and execute

## Step 4: Bootstrap Persona Index (10 minutes)

Create initial persona data by embedding your existing content:

```bash
# Option A: Automated (if GitHub token provided)
python -m app.bootstrap --github-user yourname

# Option B: Manual
# Edit `config/initial_persona.json` with your content
python -m app.bootstrap --manual
```

**Example initial_persona.json:**
```json
{
  "chunks": [
    {
      "content": "Built SachAI - AI-powered fact verification system using LLMs and distributed networks",
      "content_type": "project_description",
      "domain": ["ml_ai", "backend_dev"],
      "confidence": "high"
    },
    {
      "content": "5 years backend development with Python, Go, and Rust. Specialized in distributed systems",
      "content_type": "experience",
      "domain": ["backend_dev"],
      "confidence": "high"
    }
  ]
}
```

## Step 5: Run Demo Perception Cycle

```bash
# Start the demo
python -m app.main demo

# Output: 
# 🚀 Starting Perception Agent...
# ✓ Fetched 15 trends
# ✓ Scored relevance
# ✓ Generated 3 Content Briefs
# 
# Content Brief #1:
# Topic: "Building production ML systems with Python"
# Relevance: 0.89
# Matched Projects: SachAI
# Suggested Angle: How SachAI handles ML inference at scale
# Target: [recruiter, dev]
```

Expected output: **3 Content Briefs** ready for Persona Engine

## Step 6: Generate Content Variants

```bash
# Process first Content Brief
python -m app.run_persona --brief-index 0

# Output shows TWO variants:
# 
# ========== RECRUITER VARIANT ==========
# Title: "Leading AI-Powered Fact Verification at Scale"
# Body: [Long-form professional content...]
# CTA: "Open to Backend Engineer and ML roles"
# 
# ========== DEVELOPER VARIANT ==========
# Title: "How We Built SachAI's LLM Backend: Architecture & Lessons"
# Body: [Technical deep-dive...]
# CTA: "Curious about our approach to distributed inference?"
```

**Things to check:**
- ✅ Both variants feel authentic?
- ✅ Recruiter version emphasizes impact?
- ✅ Dev version is technical?
- ✅ Voice consistency score > 0.80?

## Step 7: Review & Publish (Optional)

```bash
# Approve first variant
python -m app.publish --variant recruiter --test

# This will:
# 1. Format for LinkedIn
# 2. Calculate optimal posting time
# 3. Show preview
# 4. Ask for confirmation

# To actually post (requires LinkedIn token):
# python -m app.publish --variant recruiter --confirm
```

---

## ✅ Success Criteria

After completing all steps, you should have:

- [ ] .env configured with API keys
- [ ] user_config.yaml with your profile
- [ ] Supabase database set up with tables
- [ ] Persona Index with initial chunks
- [ ] 3 Content Briefs from Perception Agent
- [ ] 2 Content Variants (recruiter + dev)
- [ ] Preview of LinkedIn post formatted
- [ ] Ready to publish (or modify manually)

---

## 📊 Next Actions

1. **Refine Persona Index**
   ```bash
   # Add more content chunks
   python -m app.add_chunk --file my_blog_posts.md
   python -m app.add_chunk --file project_descriptions.md
   ```

2. **Run Full Cycle**
   ```bash
   python -m app.orchestrator run-convergence
   ```

3. **Schedule Perception Cycle**
   ```bash
   # Every 6 hours
   0 */6 * * * cd /path/to/app && python -m app.main
   ```

4. **Monitor Inbox Agent**
   ```bash
   python -m app.inbox monitor --linkedin-token your_token
   ```

---

## 🐛 Troubleshooting

**Error: "ANTHROPIC_API_KEY not found"**
```bash
# Add to .env
echo "ANTHROPIC_API_KEY=sk-ant-xxxxx" >> .env
```

**Error: "Connection to Supabase failed"**
```bash
# Check credentials
python -c "from config.settings import get_settings; \
  print(get_settings().supabase_url)"
```

**Error: "Persona chunks table not found"**
```bash
# Run migrations
# Open Supabase SQL editor → paste schema/migration.sql → Execute
```

**Output: Low relevance scores (< 0.6)**
```bash
# Your Persona Index might be empty
# Bootstrap with: python -m app.bootstrap --manual
```

---

## 📈 Optimization Tips

### For Better Content Variants
1. Add more diverse chunks to Persona Index
2. Include sample past posts
3. Add project details with specific outcomes
4. Include values/philosophies

### For Higher Engagement
1. Post during Tue-Thu 8-9 AM IST
2. Use relevant hashtags from trending topics
3. Vary recruiter vs dev content ratio (60/40)
4. Engage with comments within 24 hours

### For Smarter Inbox Handling
1. Help agent learn your preferences (test phase)
2. Feedback on yes/no responses
3. Update preferred_roles as they change

---

## 🎓 Understanding the Flow

```
1. Perception identifies "LLM inference optimization" trend
   ↓
2. System flags: Matches your backend_dev domain (0.89 relevance)
   ↓
3. Persona Engine retrieves your SachAI project context
   ↓
4. Generates two posts:
   - Recruiter: "Leading AI systems" (soft skills focus)
   - Dev: "LLM Backend Architecture" (technical focus)
   ↓
5. You review & choose
   ↓
6. Publisher posts at optimal time with tracking
   ↓
7. Monitor engagement (views, reactions, comments)
```

---

## 🚀 After First Success

```bash
# Week 1: Keep using --test mode
python -m app.publish --variant recruiter --test

# Week 2: Try posting one variant
python -m app.publish --variant recruiter --confirm

# Week 3+: Enable more automation
# Update config/settings.py: TRUST_THRESHOLD = 0.75
# Variants with > 0.75 confidence post automatically

# Month 2+: Enable Inbox Agent
python -m app.inbox monitor --auto-draft-low-confidence
```

---

## 📞 Support

- Check `README.md` for full documentation
- See `AGENTS.md` for detailed workflow specs
- Review `DEPLOYMENT.md` for production setup
- Check agent logs: `docker logs digital-twin-proxy`

---

## 🎉 You're Ready!

Your Digital Twin Professional Proxy is now running. 

**Next milestone:** Get first LinkedIn post published and tracking engagement.

Good luck! 🚀
