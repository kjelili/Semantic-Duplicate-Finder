# Getting Started with Semantic Duplicate Finder

## Overview

Semantic Duplicate Finder (SDF) is a vector-database cleaning tool that detects meaning-equivalent chunks and merges them into canonical representations while preserving traceability.

## Prerequisites

- Python 3.8+ (for backend)
- Node.js 18+ and npm (for frontend)
- Optional: Vector database (Qdrant, PostgreSQL with pgvector, etc.)

## Installation

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up the database:
```bash
# The database will be created automatically on first run
# For SQLite (default), no additional setup needed
# For PostgreSQL, update DATABASE_URL in .env file
```

5. Create a `.env` file (optional):
```env
DATABASE_URL=sqlite:///./sdf.db
# Or for PostgreSQL:
# DATABASE_URL=postgresql://user:password@localhost/sdf
```

6. Run database migrations (if using Alembic):
```bash
alembic upgrade head
```

7. Start the backend server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`
API documentation at `http://localhost:8000/docs`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Usage

1. **Configure Connectors**: Go to the Connectors page and set up your vector database connection
2. **Create a Scan**: Go to Scan Config and create a new duplicate detection scan
3. **Start the Scan**: From the Dashboard, start the scan
4. **Review Clusters**: Once completed, review and approve/skip duplicate clusters

## Configuration

### Scan Parameters

- **Embedding Threshold**: Minimum embedding similarity to consider (default: 0.92)
- **Verifier Threshold**: Minimum verifier confidence to confirm duplicate (default: 0.85)
- **Max Neighbors**: Maximum number of neighbors to check per chunk (default: 50)
- **Numeric Conflict Protection**: Prevent merging chunks with conflicting numeric values

### Connector Types

#### Qdrant
- `url`: Qdrant server URL (default: http://localhost:6333)
- `api_key`: API key (optional)
- `collection_name`: Collection name

#### PostgreSQL (pgvector)
- `host`: Database host
- `port`: Database port (default: 5432)
- `database`: Database name
- `user`: Database user
- `password`: Database password
- `table_name`: Table name containing vectors

## Development

### Backend

The backend uses FastAPI with SQLAlchemy for database operations. Key components:

- `app/main.py`: FastAPI application
- `app/models.py`: Database models
- `app/routers/`: API endpoints
- `app/connectors/`: Vector database connectors
- `app/services/`: Business logic (duplicate detection, clustering)

### Frontend

The frontend uses React with TypeScript and Vite. Key components:

- `src/pages/`: Page components
- `src/components/`: Reusable components
- `src/lib/api.ts`: API client

## Troubleshooting

### Backend won't start
- Check if port 8000 is available
- Verify Python version (3.8+)
- Ensure all dependencies are installed

### Frontend won't start
- Check if port 3000 is available
- Run `npm install` to ensure dependencies are installed
- Clear node_modules and reinstall if needed

### Connector connection fails
- Verify vector database is running
- Check connection credentials
- Ensure network connectivity

## Next Steps

- Review the API documentation at `/docs`
- Explore the codebase structure
- Customize scan parameters for your use case
- Integrate with your vector database
