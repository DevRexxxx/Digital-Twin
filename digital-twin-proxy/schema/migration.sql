-- Migration: Create persona_chunks table with pgvector support
-- Run this in your Supabase database

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE persona_chunks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id TEXT NOT NULL,
  content TEXT NOT NULL,
  content_type TEXT NOT NULL,
  domain TEXT[] NOT NULL,
  recency TEXT NOT NULL,
  confidence TEXT NOT NULL,
  audience_suitability TEXT[] NOT NULL,
  embedding vector(1536),
  metadata JSONB DEFAULT '{}',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes
CREATE INDEX idx_persona_chunks_user_id ON persona_chunks(user_id);
CREATE INDEX idx_persona_chunks_embedding ON persona_chunks USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX idx_persona_chunks_domain ON persona_chunks USING GIN (domain);

-- Create function for semantic search
CREATE OR REPLACE FUNCTION search_persona_chunks(
  user_id_param TEXT,
  query_embedding vector,
  similarity_threshold FLOAT DEFAULT 0.5,
  domain_filter TEXT[] DEFAULT NULL,
  audience_filter TEXT[] DEFAULT NULL,
  result_limit INT DEFAULT 5
)
RETURNS TABLE(
  id UUID,
  content TEXT,
  content_type TEXT,
  domain TEXT[],
  recency TEXT,
  confidence TEXT,
  audience_suitability TEXT[],
  embedding vector,
  metadata JSONB,
  similarity FLOAT
) AS $$
BEGIN
  RETURN QUERY
  SELECT
    pc.id,
    pc.content,
    pc.content_type,
    pc.domain,
    pc.recency,
    pc.confidence,
    pc.audience_suitability,
    pc.embedding,
    pc.metadata,
    1 - (pc.embedding <=> query_embedding) as similarity
  FROM persona_chunks pc
  WHERE pc.user_id = user_id_param
    AND (domain_filter IS NULL OR pc.domain && domain_filter)
    AND (audience_filter IS NULL OR pc.audience_suitability && audience_filter)
    AND (pc.embedding IS NOT NULL)
    AND (1 - (pc.embedding <=> query_embedding)) > similarity_threshold
  ORDER BY pc.embedding <=> query_embedding
  LIMIT result_limit;
END;
$$ LANGUAGE plpgsql;

-- Create tables for other agents

-- Publisher logs
CREATE TABLE published_posts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id TEXT NOT NULL,
  platform TEXT NOT NULL,
  content TEXT NOT NULL,
  published_at TIMESTAMP WITH TIME ZONE NOT NULL,
  scheduled_for TIMESTAMP WITH TIME ZONE,
  engagement JSONB DEFAULT '{}',
  variant_type TEXT NOT NULL,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_published_posts_user_id ON published_posts(user_id);
CREATE INDEX idx_published_posts_platform ON published_posts(platform);

-- Inbox logs
CREATE TABLE inbox_messages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id TEXT NOT NULL,
  message_id TEXT NOT NULL,
  sender_id TEXT NOT NULL,
  sender_name TEXT NOT NULL,
  message_text TEXT NOT NULL,
  classification TEXT NOT NULL,
  intent TEXT NOT NULL,
  match_score FLOAT,
  is_match BOOLEAN,
  draft_reply TEXT,
  requires_escalation BOOLEAN,
  escalation_reason TEXT,
  user_action TEXT,
  received_at TIMESTAMP WITH TIME ZONE NOT NULL,
  processed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_inbox_messages_user_id ON inbox_messages(user_id);
CREATE INDEX idx_inbox_messages_processed_at ON inbox_messages(processed_at);

-- Content brief logs
CREATE TABLE content_briefs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id TEXT NOT NULL,
  trend_topic TEXT NOT NULL,
  relevance_score FLOAT NOT NULL,
  matched_projects TEXT[] NOT NULL,
  suggested_angle TEXT NOT NULL,
  urgency TEXT NOT NULL,
  target_audiences TEXT[] NOT NULL,
  source_url TEXT,
  status TEXT DEFAULT 'pending',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_content_briefs_user_id ON content_briefs(user_id);
CREATE INDEX idx_content_briefs_status ON content_briefs(status);
