import logging
from typing import List, Optional, Dict, Any
from supabase import Client, create_client
from app.utils.schemas import PersonaChunk, Audience, Domain
from config.settings import get_settings

logger = logging.getLogger(__name__)


class PersonaIndexClient:
    """Vector store client for managing persona embeddings in Supabase pgvector"""
    
    def __init__(self):
        settings = get_settings()
        self.client: Client = create_client(settings.supabase_url, settings.supabase_key)
        self.table_name = "persona_chunks"
        self._initialize_table()
    
    def _initialize_table(self):
        """Initialize pgvector table if it doesn't exist"""
        try:
            # Table should already exist from migration
            # Check with a simple query
            response = self.client.table(self.table_name).select("id").limit(1).execute()
            logger.info("Persona chunks table ready")
        except Exception as e:
            logger.error(f"Table initialization error: {e}")
            raise
    
    def add_chunk(self, chunk: PersonaChunk, user_id: str) -> str:
        """Add a semantic chunk to the persona index"""
        try:
            data = {
                "user_id": user_id,
                "content": chunk.content,
                "content_type": chunk.content_type.value,
                "domain": [d.value for d in chunk.domain],
                "recency": chunk.recency,
                "confidence": chunk.confidence.value,
                "audience_suitability": [a.value for a in chunk.audience_suitability],
                "embedding": chunk.embedding,
                "metadata": chunk.metadata,
            }
            
            response = self.client.table(self.table_name).insert(data).execute()
            chunk_id = response.data[0]["id"]
            logger.info(f"Added chunk {chunk_id}")
            return str(chunk_id)
        except Exception as e:
            logger.error(f"Error adding chunk: {e}")
            raise
    
    def semantic_search(
        self,
        user_id: str,
        query_embedding: List[float],
        similarity_threshold: float = 0.5,
        domain_filter: Optional[List[Domain]] = None,
        audience_filter: Optional[List[Audience]] = None,
        limit: int = 5,
    ) -> List[PersonaChunk]:
        """Search persona index by semantic similarity"""
        try:
            # Using Supabase RPC for pgvector similarity search
            rpc_params = {
                "user_id_param": user_id,
                "query_embedding": query_embedding,
                "similarity_threshold": similarity_threshold,
                "result_limit": limit,
            }
            
            if domain_filter:
                rpc_params["domain_filter"] = [d.value for d in domain_filter]
            if audience_filter:
                rpc_params["audience_filter"] = [a.value for a in audience_filter]
            
            response = self.client.rpc("search_persona_chunks", rpc_params).execute()
            
            chunks = []
            for row in response.data:
                chunk = PersonaChunk(
                    id=row["id"],
                    content=row["content"],
                    content_type=row["content_type"],
                    domain=[Domain(d) for d in row["domain"]],
                    recency=row["recency"],
                    confidence=row["confidence"],
                    audience_suitability=[Audience(a) for a in row["audience_suitability"]],
                    embedding=row.get("embedding"),
                    metadata=row.get("metadata", {}),
                )
                chunks.append(chunk)
            
            return chunks
        except Exception as e:
            logger.error(f"Error searching persona index: {e}")
            return []
    
    def get_all_chunks(self, user_id: str) -> List[PersonaChunk]:
        """Get all chunks for a user"""
        try:
            response = (
                self.client.table(self.table_name)
                .select("*")
                .eq("user_id", user_id)
                .execute()
            )
            
            chunks = []
            for row in response.data:
                chunk = PersonaChunk(
                    id=row["id"],
                    content=row["content"],
                    content_type=row["content_type"],
                    domain=[Domain(d) for d in row["domain"]],
                    recency=row["recency"],
                    confidence=row["confidence"],
                    audience_suitability=[Audience(a) for a in row["audience_suitability"]],
                    embedding=row.get("embedding"),
                    metadata=row.get("metadata", {}),
                )
                chunks.append(chunk)
            
            return chunks
        except Exception as e:
            logger.error(f"Error fetching chunks: {e}")
            return []
    
    def update_chunk(self, user_id: str, chunk_id: str, updates: Dict[str, Any]):
        """Update a chunk"""
        try:
            response = (
                self.client.table(self.table_name)
                .update(updates)
                .eq("id", chunk_id)
                .eq("user_id", user_id)
                .execute()
            )
            logger.info(f"Updated chunk {chunk_id}")
            return response.data[0]
        except Exception as e:
            logger.error(f"Error updating chunk: {e}")
            raise
    
    def delete_chunk(self, user_id: str, chunk_id: str):
        """Delete a chunk"""
        try:
            self.client.table(self.table_name).delete().eq("id", chunk_id).eq(
                "user_id", user_id
            ).execute()
            logger.info(f"Deleted chunk {chunk_id}")
        except Exception as e:
            logger.error(f"Error deleting chunk: {e}")
            raise
