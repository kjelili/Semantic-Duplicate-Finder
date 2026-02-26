# Architecture Overview

## System Architecture

Semantic Duplicate Finder follows a modern microservices-style architecture with clear separation between frontend and backend.

```
┌─────────────────┐         ┌─────────────────┐
│   React UI      │────────▶│   FastAPI       │
│   (Frontend)    │◀────────│   (Backend)     │
└─────────────────┘         └─────────────────┘
                                      │
                    ┌─────────────────┼─────────────────┐
                    │                 │                 │
            ┌───────▼──────┐  ┌───────▼──────┐  ┌───────▼──────┐
            │   SQLite/    │  │   Vector DB   │  │   Services   │
            │  PostgreSQL  │  │  Connectors   │  │ (ML Models)  │
            └──────────────┘  └───────────────┘  └──────────────┘
```

## Backend Architecture

### API Layer (`app/routers/`)
- **health.py**: Health check endpoints
- **connectors.py**: Vector database connector management
- **scans.py**: Scan creation and management
- **clusters.py**: Cluster review and management

### Data Layer (`app/models.py`)
- **Run**: Scan run configuration and results
- **Cluster**: Cluster of duplicate chunks
- **ClusterMember**: Individual chunks in a cluster
- **CanonicalChunk**: Canonical representations
- **ProvenanceEdge**: Mappings between canonical and original chunks
- **Snapshot**: Snapshots for rollback

### Service Layer (`app/services/`)
- **embeddings.py**: Embedding computation and similarity
- **verifier.py**: Cross-encoder verification
- **duplicate_detector.py**: Main duplicate detection logic
- **clustering.py**: Cluster formation and canonical selection

### Connector Layer (`app/connectors/`)
- **base.py**: Base connector interface
- **qdrant_connector.py**: Qdrant implementation
- **pgvector_connector.py**: PostgreSQL with pgvector implementation
- **factory.py**: Connector factory pattern

## Frontend Architecture

### Pages (`src/pages/`)
- **Dashboard.tsx**: Main dashboard with scan listing
- **Connectors.tsx**: Connector configuration
- **ScanConfig.tsx**: Scan configuration form
- **ClusterReview.tsx**: Cluster review interface

### Components (`src/components/`)
- **Layout.tsx**: Main layout with navigation

### API Client (`src/lib/api.ts`)
- Centralized API client using axios
- Type-safe interfaces for all API calls

## Data Flow

### Scan Creation Flow
1. User fills scan configuration form
2. Frontend sends POST request to `/api/scans`
3. Backend creates Run record in database
4. User starts scan from dashboard
5. Backend processes chunks (async)
6. Results stored in database

### Duplicate Detection Flow
1. Load chunks from vector database
2. For each chunk, find nearest neighbors (ANN)
3. Filter by embedding similarity threshold
4. Run cross-encoder verifier
5. Form clusters using Union-Find
6. Select canonical chunks
7. Store results in database

### Cluster Review Flow
1. User views clusters on review page
2. User approves/skips clusters
3. Frontend sends PATCH request
4. Backend updates cluster status
5. Changes reflected in UI

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: ORM for database operations
- **Alembic**: Database migrations
- **Pydantic**: Data validation
- **Sentence Transformers**: Embedding models
- **PyTorch**: ML framework (for models)

### Frontend
- **React 18**: UI library
- **TypeScript**: Type safety
- **Vite**: Build tool
- **Tailwind CSS**: Styling
- **Axios**: HTTP client
- **React Router**: Navigation

## Database Schema

### Runs Table
- Stores scan configurations and results
- Tracks status, statistics, timestamps

### Clusters Table
- Stores cluster metadata
- Links to runs
- Tracks canonical selection

### Cluster Members Table
- Stores individual chunks in clusters
- Contains similarity scores and metadata

### Provenance Edges Table
- Maps canonical chunks to originals
- Tracks merge reasons and confidence

## Security Considerations

- API uses CORS middleware for cross-origin requests
- Environment variables for sensitive configuration
- Input validation via Pydantic schemas
- SQL injection protection via SQLAlchemy ORM

## Scalability

- Connector pattern allows multiple vector DB backends
- Service layer can be scaled independently
- Stateless API design enables horizontal scaling
- Async processing for long-running scans (future)

## Future Enhancements

- Worker queue (Celery/RQ) for async processing
- Real-time updates via WebSockets
- Batch processing optimizations
- Caching layer for embeddings
- Multi-language support
- Advanced canonicalization modes
