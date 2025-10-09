# Skynet

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)

Skynet is a comprehensive AI services API server that provides modular AI capabilities through specialized microservices. Built with FastAPI and designed for scalability, it offers real-time speech transcription, intelligent document summarization, RAG-powered assistants, and more.

## 🚀 Features

### Core Modules

- **🎤 Live Speech Transcription** - Real-time audio transcription using Faster Whisper via WebSockets
- **📝 Document Summarization** - AI-powered text summarization and action item extraction
- **🤖 RAG Assistant** - Retrieval-Augmented Generation assistant with vector database support
- **🔍 OpenAI API Compatibility** - Drop-in replacement for OpenAI API endpoints
- **📊 Monitoring & Metrics** - Built-in Prometheus metrics and health monitoring
- **🔐 JWT Authentication** - Secure API access with configurable authorization

### Supported AI Models

- **LLM Backends**: vLLM (GPU), Ollama, OpenAI API, Azure OpenAI, Oracle Cloud Infrastructure
- **Speech Models**: Faster Whisper (tiny, small, base, medium, large variants)
- **Embeddings**: BAAI/bge-m3, Sentence Transformers
- **Vector Stores**: FAISS

## 🏗️ Architecture

Skynet is built as a modular microservices architecture where each feature can be enabled/disabled independently:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Client    │    │   Mobile App    │    │   API Client    │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                      │                      │
          └──────────────────────┼──────────────────────┘
                                 │
                    ┌─────────────┴─────────────┐
                    │      Skynet Gateway       │
                    │    (FastAPI + Auth)       │
                    └─────────────┬─────────────┘
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        │                         │                         │
┌───────▼────────┐    ┌───────────▼──────────┐    ┌────────▼────────┐
│ Streaming      │    │    Summaries         │    │   Assistant     │
│ Whisper        │    │    Module            │    │   Module        │
│ Module         │    │                      │    │                 │
│                │    │ ┌─────────────────┐  │    │ ┌─────────────┐ │
│ • WebSocket    │    │ │   Dispatcher    │  │    │ │ RAG Engine  │ │
│ • Real-time    │    │ │   (Job Queue)   │  │    │ │             │ │
│ • Multi-lang   │    │ └─────────────────┘  │    │ └─────────────┘ │
└────────────────┘    │ ┌─────────────────┐  │    └─────────────────┘
                      │ │   Executor      │  │
                      │ │   (Inference)   │  │
                      │ └─────────────────┘  │
                      └──────────────────────┘
```

## 📋 Requirements

### System Requirements
- **Python**: 3.11+
- **Poetry**: For dependency management
- **Redis**: For job queuing and caching
- **Docker**: For containerized deployment (optional)
- **CUDA**: For GPU acceleration (optional)

### Hardware Requirements
- **CPU**: Multi-core processor recommended
- **RAM**: 8GB+ (16GB+ recommended for large models)
- **GPU**: NVIDIA GPU with CUDA support (optional, for vLLM)
- **Storage**: 10GB+ for models and dependencies

## 🚀 Quick Start

### 1. Clone and Setup

```bash
git clone https://github.com/jitsi/skynet.git
cd skynet
poetry install
```

### 2. Start Redis

```bash
docker run -d --rm -p 6379:6379 redis:alpine
```

### 3. Configure Environment

```bash
# Disable auth for development
export BYPASS_AUTHORIZATION=1

# Enable desired modules
export SKYNET_MODULES="assistant,streaming_whisper,summaries:dispatcher,summaries:executor"

# Configure LLM backend
export LLAMA_PATH="llama3.1"  # For Ollama
# OR
export LLAMA_PATH="$HOME/models/Llama-3.1-8B-Instruct"  # For vLLM
```

### 4. Run Skynet

```bash
./run.sh
```

Visit `http://localhost:8000` to access the web interface.

## 🔧 Module Configuration

### Speech Transcription Module

Enable real-time speech-to-text with WebSocket support:

```bash
export SKYNET_MODULES="streaming_whisper"
export WHISPER_MODEL_NAME="tiny.en"
export WHISPER_MODEL_PATH="$HOME/models/streaming-whisper"
export WHISPER_DEVICE="auto"  # auto, cpu, gpu
export WHISPER_COMPUTE_TYPE="int8"
```

**Features:**
- Real-time audio processing
- Multi-language support
- WebSocket-based communication
- Configurable model quantization
- GPU acceleration support

**WebSocket Connection:**
```
ws://localhost:8000/streaming-whisper/ws/{room_id}?auth_token={jwt}
```

### Summaries Module

AI-powered document summarization with job queuing:

```bash
export SKYNET_MODULES="summaries:dispatcher,summaries:executor"
export LLAMA_PATH="llama3.1"
export LLAMA_N_CTX=128000
export ENABLE_BATCHING=true
```

**Features:**
- Asynchronous job processing
- Batch processing support
- Multiple LLM backends
- Redis-based job queuing
- Configurable timeouts

### Assistant Module

RAG-powered conversational AI with document indexing:

```bash
export SKYNET_MODULES="assistant"
export EMBEDDINGS_MODEL_PATH="BAAI/bge-m3"
export VECTOR_STORE_PATH="_vector_store_"
export EMBEDDINGS_CHUNK_SIZE=5000
```

**Features:**
- Document ingestion and indexing
- Vector similarity search
- Context-aware responses
- S3 integration for persistence
- Customer-specific data isolation

## 🐳 Docker Deployment

### Build and Run

```bash
# Build with GPU support
docker build -t skynet:latest .

# Run with GPU
docker run --gpus all -p 8000:8000 \
  -e BYPASS_AUTHORIZATION=1 \
  -e SKYNET_MODULES="assistant,streaming_whisper" \
  -v /path/to/models:/models \
  skynet:latest

# Run with Docker Compose
docker-compose -f compose-dev.yaml up --build
```

### Production Deployment

```bash
# Build for production
make build

# Deploy with proper configuration
docker run -d \
  --name skynet \
  -p 8000:8000 \
  -p 8001:8001 \
  -e REDIS_HOST=redis.example.com \
  -e ASAP_PUB_KEYS_REPO_URL=https://keys.example.com \
  -e SKYNET_MODULES="assistant,summaries:dispatcher,summaries:executor" \
  -v /models:/models \
  your-registry/skynet:latest
```

## 🔐 Authentication

Skynet supports JWT-based authentication with ASAP (Atlassian Service Authentication Protocol):

### Development (No Auth)
```bash
export BYPASS_AUTHORIZATION=1
```

### Production (JWT Auth)
```bash
export BYPASS_AUTHORIZATION=0
export ASAP_PUB_KEYS_REPO_URL=https://your-keys-repo.com
export ASAP_PUB_KEYS_FOLDER=keys
export ASAP_PUB_KEYS_AUDS=your-audience
```

### Generate JWT for Testing
```bash
# Use the provided script
./docs/jaas-jwt.sh
```

## 📊 Monitoring

### Prometheus Metrics
- **Endpoint**: `http://localhost:8001/metrics`
- **Health Check**: `http://localhost:8000/health`

### Key Metrics
- Request latency and throughput
- Model inference times
- WebSocket connection counts
- Job queue status
- Memory and GPU utilization

### Health Monitoring
```bash
# Check service health
curl http://localhost:8000/health

# Check specific module health
curl http://localhost:8000/streaming-whisper/health
curl http://localhost:8000/assistant/health
```

## 🛠️ Development

### Setup Development Environment

```bash
# Install development dependencies
poetry install --with dev

# Setup pre-commit hooks
poetry run githooks setup

# Run linting
./lint.sh

# Run tests
poetry run pytest
```

### Code Structure

```
skynet/
├── main.py                 # Main application entry point
├── env.py                  # Environment configuration
├── auth/                   # Authentication modules
├── modules/
│   ├── stt/               # Speech-to-text modules
│   │   ├── streaming_whisper/
│   │   └── vox/
│   └── ttt/               # Text-to-text modules
│       ├── assistant/     # RAG assistant
│       ├── summaries/     # Document summarization
│       ├── rag/           # Vector store and retrieval
│       └── openai_api/    # OpenAI API compatibility
├── demos/                 # Client demos
└── docs/                  # Documentation
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default | Module |
|----------|-------------|---------|---------|
| `SKYNET_MODULES` | Enabled modules (comma-separated) | `assistant,summaries:dispatcher,summaries:executor` | All |
| `BYPASS_AUTHORIZATION` | Disable JWT authentication | `false` | All |
| `LLAMA_PATH` | LLM model path or name | `llama3.1` | Summaries, Assistant |
| `WHISPER_MODEL_NAME` | Whisper model name | `tiny.en` | Streaming Whisper |
| `REDIS_HOST` | Redis server host | `localhost` | Summaries, Assistant |
| `EMBEDDINGS_MODEL_PATH` | Embeddings model | `BAAI/bge-m3` | Assistant |
| `VECTOR_STORE_PATH` | Vector store location | `_vector_store_` | Assistant |

See [docs/env_vars.md](docs/env_vars.md) for complete configuration reference.

## 📚 API Documentation

### Interactive API Docs
- **Main API**: `http://localhost:8000/docs`
- **Assistant API**: `http://localhost:8000/assistant/docs`
- **Summaries API**: `http://localhost:8000/summaries/docs`
- **OpenAI API**: `http://localhost:8000/openai/docs`

### Example API Calls

#### Create RAG Database
```bash
curl -X POST "http://localhost:8000/assistant/v1/rag" \
  -H "Authorization: Bearer YOUR_JWT" \
  -F "url=https://example.com" \
  -F "customer_id=test-customer"
```

#### Get Summaries
```bash
curl -X POST "http://localhost:8000/summaries/v1/summarize" \
  -H "Authorization: Bearer YOUR_JWT" \
  -H "Content-Type: application/json" \
  -d '{"text": "Your document content here..."}'
```

#### Chat with Assistant
```bash
curl -X POST "http://localhost:8000/assistant/v1/assist" \
  -H "Authorization: Bearer YOUR_JWT" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is this document about?", "customer_id": "test-customer"}'
```

## 🎯 Use Cases

### Real-time Meeting Transcription
- Live audio streaming via WebSocket
- Multi-participant support
- Language detection and switching
- Integration with video conferencing platforms

### Document Intelligence
- Automated summarization of meeting notes
- Action item extraction
- Content analysis and insights
- Batch processing of documents

### AI-Powered Search
- Semantic search across documents
- Context-aware question answering
- Knowledge base creation
- Customer-specific data isolation

### API Gateway
- OpenAI API compatibility
- Unified AI service interface
- Load balancing and scaling
- Authentication and authorization

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 style guidelines
- Add tests for new features
- Update documentation
- Ensure all tests pass
- Run linting before committing

## 📄 License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: [docs/](docs/)
- **Issues**: [GitHub Issues](https://github.com/jitsi/skynet/issues)
- **Discussions**: [GitHub Discussions](https://github.com/jitsi/skynet/discussions)

## 🙏 Acknowledgments

- [Faster Whisper](https://github.com/SYSTRAN/faster-whisper) for speech recognition
- [vLLM](https://github.com/vllm-project/vllm) for LLM inference
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
- [LangChain](https://langchain.com/) for AI orchestration
- [Jitsi](https://jitsi.org/) for the project foundation

---

**Made with ❤️ by the Jitsi Team**