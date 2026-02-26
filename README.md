# Semantic Duplicate Finder (SDF)

A vector-database cleaning + content consolidation tool that detects meaning-equivalent chunks (not exact text matches), then merges them into a canonical representation while preserving traceability to the originals.

## Project Structure

```
.
├── backend/          # FastAPI backend
│   ├── app/
│   ├── requirements.txt
│   └── README.md
├── frontend/         # React + TypeScript frontend
│   ├── src/
│   ├── package.json
│   └── README.md
└── docs/             # Documentation
```

## Build Status

✅ **All core features implemented and ready for use!**

### Completed Features

- ✅ Backend API (FastAPI) with database models
- ✅ Vector DB connectors (Qdrant, pgvector)
- ✅ Semantic duplicate detection (embeddings + cross-encoder)
- ✅ Clustering and canonicalization
- ✅ Modern React frontend with Tailwind CSS
- ✅ Comprehensive documentation

See [BUILD_LOG.md](BUILD_LOG.md) for detailed build process.

## Quick Start

See [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md) for detailed instructions.

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API will be available at `http://localhost:8000`
API docs at `http://localhost:8000/docs`

### Frontend
```bash
cd frontend
npm install
npm run dev
```
UI will be available at `http://localhost:3000`

## Features

- 🔍 **Semantic Duplicate Detection**: Detects meaning-equivalent chunks, not just exact matches
- 🔗 **Multiple Vector DB Support**: Qdrant, PostgreSQL (pgvector), and more
- 📊 **Interactive Dashboard**: Monitor scans, review clusters, manage configurations
- 🎯 **Advanced Clustering**: Union-Find algorithm for efficient cluster formation
- ✅ **Verification Pipeline**: Two-stage verification (embedding + cross-encoder)
- 📝 **Provenance Tracking**: Full traceability from canonical to original chunks
- 🎨 **Modern UI**: Sleek, dark-themed interface with Tailwind CSS

## Documentation

- [Getting Started](docs/GETTING_STARTED.md) - Installation and usage guide
- [Architecture](docs/ARCHITECTURE.md) - System architecture overview
- [Build Log](BUILD_LOG.md) - Step-by-step build process
