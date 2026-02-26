"""
PostgreSQL with pgvector connector
"""
from typing import List, Dict, Any, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
import numpy as np
from app.connectors.base import BaseConnector


class PgVectorConnector(BaseConnector):
    """PostgreSQL with pgvector extension connector"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize pgvector connector
        
        Args:
            config: Configuration dictionary with keys:
                - host: Database host
                - port: Database port
                - database: Database name
                - user: Database user
                - password: Database password
                - table_name: Table name containing vectors
                - id_column: ID column name (default: 'id')
                - vector_column: Vector column name (default: 'embedding')
                - text_column: Text column name (default: 'text')
        """
        self.config = config
        self.conn: Optional[psycopg2.extensions.connection] = None
        self.table_name = config.get("table_name", "embeddings")
        self.id_column = config.get("id_column", "id")
        self.vector_column = config.get("vector_column", "embedding")
        self.text_column = config.get("text_column", "text")
    
    def _get_connection_string(self) -> str:
        """Build PostgreSQL connection string"""
        return (
            f"host={self.config['host']} "
            f"port={self.config.get('port', 5432)} "
            f"dbname={self.config['database']} "
            f"user={self.config['user']} "
            f"password={self.config['password']}"
        )
    
    def connect(self) -> bool:
        """Connect to PostgreSQL"""
        try:
            self.conn = psycopg2.connect(self._get_connection_string())
            return True
        except Exception as e:
            print(f"Error connecting to PostgreSQL: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from PostgreSQL"""
        if self.conn:
            self.conn.close()
            self.conn = None
    
    def get_chunk(self, chunk_id: str) -> Optional[Dict[str, Any]]:
        """Get a chunk by ID"""
        if not self.conn:
            return None
        
        try:
            with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    f"""
                    SELECT {self.id_column}, {self.vector_column}, {self.text_column}, *
                    FROM {self.table_name}
                    WHERE {self.id_column} = %s
                    """,
                    (chunk_id,)
                )
                row = cur.fetchone()
                if row:
                    result = dict(row)
                    # Convert vector array to list if needed
                    if self.vector_column in result:
                        vec = result[self.vector_column]
                        if hasattr(vec, 'tolist'):
                            result[self.vector_column] = vec.tolist()
                        elif hasattr(vec, '__iter__') and not isinstance(vec, str):
                            result[self.vector_column] = list(vec)
                    return result
                return None
        except Exception as e:
            print(f"Error getting chunk {chunk_id}: {e}")
            return None
    
    def get_nearest_neighbors(
        self,
        chunk_id: str,
        top_k: int = 50,
        score_threshold: float = 0.0
    ) -> List[Dict[str, Any]]:
        """Get nearest neighbor chunks"""
        if not self.conn:
            return []
        
        try:
            # Get the query chunk vector
            chunk = self.get_chunk(chunk_id)
            if not chunk or self.vector_column not in chunk:
                return []
            
            query_vector = chunk[self.vector_column]
            
            with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
                # Use cosine similarity (1 - cosine_distance)
                cur.execute(
                    f"""
                    SELECT 
                        {self.id_column},
                        1 - ({self.vector_column} <=> %s::vector) as similarity,
                        {self.text_column},
                        *
                    FROM {self.table_name}
                    WHERE {self.id_column} != %s
                        AND 1 - ({self.vector_column} <=> %s::vector) >= %s
                    ORDER BY {self.vector_column} <=> %s::vector
                    LIMIT %s
                    """,
                    (
                        str(query_vector),
                        chunk_id,
                        str(query_vector),
                        score_threshold,
                        str(query_vector),
                        top_k
                    )
                )
                
                neighbors = []
                for row in cur.fetchall():
                    result = dict(row)
                    neighbors.append({
                        "id": result[self.id_column],
                        "score": float(result["similarity"]),
                        "payload": {k: v for k, v in result.items() if k not in [self.id_column, "similarity"]}
                    })
                
                return neighbors
        except Exception as e:
            print(f"Error getting nearest neighbors for {chunk_id}: {e}")
            return []
    
    def list_chunks(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """List chunks from the database"""
        if not self.conn:
            return []
        
        try:
            with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    f"""
                    SELECT {self.id_column}, {self.vector_column}, {self.text_column}, *
                    FROM {self.table_name}
                    ORDER BY {self.id_column}
                    LIMIT %s OFFSET %s
                    """,
                    (limit, offset)
                )
                
                chunks = []
                for row in cur.fetchall():
                    result = dict(row)
                    chunks.append({
                        "id": result[self.id_column],
                        "vector": result[self.vector_column],
                        "payload": {k: v for k, v in result.items() if k not in [self.id_column, self.vector_column]}
                    })
                
                return chunks
        except Exception as e:
            print(f"Error listing chunks: {e}")
            return []
    
    def update_chunk(
        self,
        chunk_id: str,
        updates: Dict[str, Any]
    ) -> bool:
        """Update chunk metadata"""
        if not self.conn:
            return False
        
        try:
            with self.conn.cursor() as cur:
                # Build UPDATE statement dynamically
                set_clauses = []
                values = []
                for key, value in updates.items():
                    set_clauses.append(f"{key} = %s")
                    values.append(value)
                
                if not set_clauses:
                    return False
                
                values.append(chunk_id)
                cur.execute(
                    f"""
                    UPDATE {self.table_name}
                    SET {', '.join(set_clauses)}
                    WHERE {self.id_column} = %s
                    """,
                    values
                )
                self.conn.commit()
                return cur.rowcount > 0
        except Exception as e:
            print(f"Error updating chunk {chunk_id}: {e}")
            self.conn.rollback()
            return False
    
    def test_connection(self) -> Dict[str, Any]:
        """Test connection to PostgreSQL"""
        try:
            if not self.connect():
                return {
                    "success": False,
                    "error": "Failed to connect to PostgreSQL"
                }
            
            with self.conn.cursor() as cur:
                # Check if pgvector extension is installed
                cur.execute("SELECT * FROM pg_extension WHERE extname = 'vector'")
                pgvector_installed = cur.fetchone() is not None
                
                # Check if table exists
                cur.execute(
                    """
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables
                        WHERE table_name = %s
                    )
                    """,
                    (self.table_name,)
                )
                table_exists = cur.fetchone()[0]
            
            return {
                "success": True,
                "pgvector_installed": pgvector_installed,
                "table_exists": table_exists
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
