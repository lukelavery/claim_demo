# Employment Tribunal AI System

An AI-powered case management system for UK Employment Tribunal claims. Built with FastAPI (Python) backend and Next.js (TypeScript) frontend, featuring document analysis, chronology extraction, and automated court bundle generation.

## Demo
[View Demo](https://youtu.be/DkqyzXuYUzA)

## Project Structure

```
my-app/
├── backend/                      # Python FastAPI backend
│   ├── app/
│   │   ├── api/                 # API routes
│   │   │   ├── documents.py     # Document management & generation
│   │   │   ├── claims.py        # Claims CRUD operations
│   │   │   ├── analysis.py      # AI document analysis
│   │   │   ├── chronology.py    # Timeline extraction
│   │   │   └── vectors.py       # Vector search (ChromaDB)
│   │   ├── core/                # Core functionality
│   │   │   ├── config.py        # Application configuration
│   │   │   ├── database.py      # Database configuration
│   │   │   ├── aws.py           # AWS/Firebase storage
│   │   │   └── dependencies.py  # Dependency injection
│   │   ├── models/              # SQLAlchemy models
│   │   │   ├── claim.py         # Claim model
│   │   │   ├── document.py      # Document model
│   │   │   ├── chronology_event.py  # Event model
│   │   │   └── user.py          # User model
│   │   ├── schemas/             # Pydantic schemas
│   │   │   ├── claim.py         # Claim schemas
│   │   │   ├── auth.py          # Auth schemas
│   │   │   └── user.py          # User schemas
│   │   ├── services/            # Business logic
│   │   │   ├── openai_analysis_service.py      # AI document analysis
│   │   │   ├── chronology_service.py           # Event extraction
│   │   │   ├── court_bundle_service.py         # Bundle generation
│   │   │   ├── document_generator_service.py   # ET3/Grounds generation
│   │   │   ├── chroma_service.py               # Vector database
│   │   │   └── document_processing_service.py  # PDF processing
│   │   ├── interfaces/          # Service interfaces
│   │   ├── static/              # Static files (ChromaDB admin)
│   │   └── main.py              # FastAPI application
│   ├── alembic/                 # Database migrations
│   ├── chroma_data/             # ChromaDB vector storage
│   ├── tests/                   # Unit and integration tests
│   ├── requirements.txt         # Python dependencies
│   ├── Dockerfile               # Backend container
│   └── alembic.ini             # Alembic configuration
│
├── frontend/                    # Next.js frontend
│   ├── app/
│   │   ├── page.tsx            # Dashboard/Claims list
│   │   ├── claim/[id]/         # Claim detail pages
│   │   │   ├── page.tsx        # Main claim page
│   │   │   └── components/     # Tab components
│   │   │       ├── DetailsTab.tsx     # Claim details
│   │   │       ├── DocumentsTab.tsx   # Document management
│   │   │       ├── ChronologyTab.tsx  # Event timeline
│   │   │       └── GenerateTab.tsx    # Document generation
│   │   ├── components/         # Shared components
│   │   │   ├── ClaimsTable.tsx
│   │   │   └── CreateClaimModal.tsx
│   │   ├── demo/               # Demo pages
│   │   ├── login/              # Authentication
│   │   └── layout.tsx          # Root layout
│   ├── lib/                    # Utility libraries
│   │   ├── api.ts              # API client
│   │   ├── auth.ts             # Auth utilities
│   │   └── enhanced-document-service.ts
│   ├── types/api.d.ts          # TypeScript definitions
│   ├── package.json            # Node dependencies
│   ├── tsconfig.json           # TypeScript config
│   ├── next.config.js          # Next.js config
│   └── Dockerfile              # Frontend container
│
├── docker-compose.yml           # Multi-container setup
├── Makefile                     # Build commands
├── .env                        # Environment variables
└── COURT_BUNDLE_INTEGRATION.md # Bundle documentation
```

## Key Features

### AI-Powered Document Analysis
- **Automated extraction** of case details from ET1 claim forms
- **Smart categorization** into court documents, contracts, correspondence, etc.
- **Metadata extraction**: dates, parties, case summaries
- **Confidence scoring** for AI-extracted information
- **OpenAI GPT-4** powered analysis

### Chronology Generation
- **Automatic timeline extraction** from uploaded documents
- **Event classification**: incidents, complaints, meetings, dismissals, etc.
- **Importance scoring** (1-5 scale) for event prioritization
- **Participant tracking** and location extraction
- **LLM-based extraction** (no regex patterns) for accuracy
- **Filterable timeline** by importance level

### Document Generation
- **ET3 Response Forms**: Auto-generated tribunal response documents
- **Grounds of Resistance**: Detailed legal defense documents
- **Court Bundles**: Professional PDF bundles with:
  - Automatic document organization by section
  - Chronological ordering within sections
  - Table of contents generation
  - Page numbering and indexing
  - Section dividers

### Document Management
- **Firebase/S3 storage** with signed URL generation
- **AI-suggested naming** for uploaded documents
- **Date extraction** from document content
- **Category-based organization**
- **Drag-and-drop upload** with progress indicators
- **Document viewing** in new tabs
- **Delete functionality** with confirmation

### Vector Search (ChromaDB)
- **Semantic document search** across all case documents
- **RAG (Retrieval Augmented Generation)** ready
- **Embedding-based similarity search**
- **Case-scoped queries**
- **Admin interface** at `/static/chroma_admin.html`

### Technical Stack
- **Backend**: FastAPI 0.104+, Python 3.11+
- **Frontend**: Next.js 14, React 18, TypeScript
- **Database**: PostgreSQL with Alembic migrations
- **Vector DB**: ChromaDB for semantic search
- **AI/ML**: OpenAI GPT-4, text embeddings
- **Storage**: Firebase Storage (primary), AWS S3 (fallback)
- **PDF Processing**: PyPDF2, ReportLab, python-docx
- **DevOps**: Docker, Docker Compose

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)
- **Firebase Project** with Storage enabled
- **OpenAI API Key** for AI features

### Setup Instructions

1. **Clone and navigate to the project:**
   ```bash
   cd my-app
   ```

2. **Configure Firebase Storage:**
   - Create a Firebase project at https://console.firebase.google.com
   - Enable Firebase Storage in your project
   - Generate a service account key (Settings → Service Accounts → Generate New Private Key)
   - Save as `backend/firebase-service-account-key.json`

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   cp backend/.env.example backend/.env
   ```

4. **Configure `.env` and `backend/.env`** with your credentials:
   ```env
   # Firebase Configuration (REQUIRED)
   FIREBASE_CREDENTIALS_PATH=/app/firebase-service-account-key.json
   FIREBASE_STORAGE_BUCKET=your-project-id.appspot.com
   FIREBASE_PROJECT_ID=your-project-id

   # OpenAI API (REQUIRED for AI features)
   OPENAI_API_KEY=sk-your-openai-api-key

   # Database
   DATABASE_URL=postgresql://legal:password@db:5432/legal_claims

   # API URLs
   BACKEND_URL=http://localhost:8000
   FRONTEND_URL=http://localhost:3000
   ```

5. **Start all services using Make:**
   ```bash
   make build    # Build Docker containers
   make up       # Start all services
   make logs     # View logs
   ```

   Or using Docker Compose directly:
   ```bash
   docker-compose up --build
   ```

6. **Access the applications:**
   - **Frontend Dashboard**: http://localhost:3000
   - **Backend API**: http://localhost:8000
   - **API Documentation**: http://localhost:8000/docs
   - **ChromaDB Admin**: http://localhost:8000/static/chroma_admin.html

### Local Development (Without Docker)

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## Using the Makefile

The project includes a Makefile for common operations:

```bash
make build       # Build all Docker containers
make up          # Start all services
make down        # Stop all services
make restart     # Restart all services
make logs        # View container logs
make clean       # Remove containers and volumes
make db-migrate  # Run database migrations
make db-reset    # Reset database
make test        # Run backend tests
```

## API Documentation

The API is fully documented with interactive Swagger UI:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key API Endpoints

**Claims Management:**
- `GET /api/claims/` - List all claims
- `POST /api/claims/` - Create new claim
- `GET /api/claims/{id}` - Get claim details
- `DELETE /api/claims/{id}` - Delete claim

**Document Management:**
- `POST /api/documents/upload` - Upload documents
- `GET /api/documents/case/{case_id}` - List case documents
- `GET /api/documents/download/{storage_path}` - Get download URL
- `DELETE /api/documents/by-id/{id}` - Delete document

**Document Generation:**
- `POST /api/documents/generate/response-form/{claim_id}` - Generate ET3 form
- `POST /api/documents/generate/grounds-of-resistance/{claim_id}` - Generate grounds
- `POST /api/documents/generate/court-bundle/{claim_id}` - Generate bundle

**AI Analysis:**
- `POST /api/analysis/analyze-case/{case_id}` - Analyze case documents
- `POST /api/analysis/analyze-document` - Analyze single document

**Chronology:**
- `GET /api/v1/chronology/case/{case_id}` - Get case timeline
- `GET /api/v1/chronology/case/{case_id}/summary` - Get timeline summary

**Vector Search:**
- `POST /api/vectors/search` - Semantic document search
- `GET /api/vectors/stats` - Vector database statistics

## User Workflow

1. **Create a Claim**
   - Click "New Claim" on the dashboard
   - Upload ET1 claim form and supporting documents
   - AI automatically extracts case details

2. **Review Case Details**
   - View extracted information (parties, case type, dates)
   - Check AI confidence scores
   - Edit any incorrect information

3. **Manage Documents**
   - Upload additional evidence, contracts, correspondence
   - Documents are automatically categorized
   - AI suggests professional filenames
   - View documents directly in browser

4. **Review Timeline**
   - Automatically generated chronology from documents
   - Filter events by importance (1-5 scale)
   - See key dates, incidents, and meetings
   - Identify critical timeline gaps

5. **Generate Legal Documents**
   - ET3 Response Form (tribunal response)
   - Grounds of Resistance (detailed defense)
   - Court Bundle (organized evidence package)
   - All documents open automatically in new tabs

## Project Architecture

### Backend Services

- **DocumentService**: File storage, upload, download management
- **OpenAIAnalysisService**: AI-powered document analysis using GPT-4
- **ChronologyExtractionService**: LLM-based event timeline extraction
- **CourtBundleService**: Professional PDF bundle generation
- **DocumentGeneratorService**: ET3/Grounds document creation
- **ChromaService**: Vector database for semantic search

### Database Schema

- **Claims**: Case information, parties, dates, status
- **Documents**: File metadata, AI analysis results, bundle organization
- **ChronologyEvents**: Timeline events with dates, types, importance
- **Users**: User management and authentication

### Frontend Architecture

- **App Router**: Next.js 14 app directory structure
- **Tab-based UI**: Details, Documents, Chronology, Generate tabs
- **Toast Notifications**: Real-time feedback for operations
- **API Client**: Centralized API communication layer

## Development Guidelines

### Backend (Python)
- Follow PEP 8 style guidelines
- Use type hints for all function signatures
- Implement async/await for I/O operations
- Write unit tests for services
- Use Alembic for database migrations
- Handle errors with proper HTTP status codes

### Frontend (TypeScript)
- Use TypeScript for all components
- Follow React best practices and hooks
- Implement proper error boundaries
- Use inline styles (current approach) or Tailwind CSS
- Create reusable components
- Handle loading and error states

### API Design
- Follow RESTful principles
- Use proper HTTP methods (GET, POST, PUT, DELETE)
- Return consistent error responses
- Include pagination for list endpoints
- Validate input with Pydantic schemas
- Document all endpoints with OpenAPI

### Testing
```bash
# Backend tests
cd backend
pytest

# Frontend tests (if implemented)
cd frontend
npm test
```

## Troubleshooting

### Common Issues

**"Firebase not available" errors:**
- Ensure `firebase-service-account-key.json` exists in `backend/`
- Verify `FIREBASE_CREDENTIALS_PATH` in `.env`
- Check Firebase Storage is enabled in your project

**"OpenAI API error":**
- Verify `OPENAI_API_KEY` is set correctly
- Check API key has sufficient credits
- Ensure you're using a valid model (gpt-4o-mini)

**Database connection errors:**
- Ensure PostgreSQL container is running: `docker-compose ps`
- Check `DATABASE_URL` in environment variables
- Run migrations: `make db-migrate`

**ChromaDB errors:**
- Check `chroma_data/` directory exists with proper permissions
- Clear ChromaDB data: `rm -rf backend/chroma_data/*`
- Restart services: `make restart`

**Document upload fails:**
- Check file size (max 10MB)
- Verify supported formats: PDF, DOC, DOCX, TXT
- Ensure Firebase Storage has proper permissions


## License

This project is licensed under the MIT License.

## Acknowledgments

- **OpenAI**: GPT-4 for document analysis and chronology extraction
- **ChromaDB**: Vector database for semantic search
- **Firebase**: Document storage and management
- **FastAPI**: High-performance Python web framework
- **Next.js**: React framework for production-grade applications
