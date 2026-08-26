# 🚀 IEAP - Intelligent Enterprise Automation Platform

<div align="center">

![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-green.svg)
![Node](https://img.shields.io/badge/node-18+-green.svg)
![React](https://img.shields.io/badge/react-18+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

**Enterprise-grade AI-powered automation platform for intelligent decision making, ML model deployment, and autonomous business operations.**

</div>

---

This repository serves as a monorepo for the IEAP project, housing both the **FastAPI-driven AI backend** and the **Next.js modern web frontend**.

## 📋 Table of Contents

- [✨ Key Capabilities](#-key-capabilities)
- [📂 Architecture & Project Structure](#-architecture--project-structure)
- [🏗️ High-Level Architecture](#️-high-level-architecture)
- [🛠️ Quick Links](#️-quick-links)
- [🚀 Getting Started](#-getting-started)
- [🤝 Contributing](#-contributing)
- [📄 License & Support](#-license--support)

---

## ✨ Key Capabilities

- 🤖 **Machine Learning & AI**: 8+ pre-built models, versioned model registry, A/B testing, and native AI explainability (SHAP & LIME).
- 🔄 **Autonomous Operations**: Multi-agent orchestrator, automated decision-making engine, and real-time data streaming pipelines.
- 🔌 **Extensible Architecture**: Fully featured plugin system, high-throughput batch processing, and event-driven architecture.
- 🔒 **Enterprise-Ready**: Complete RBAC, secure API management, GraphQL + WebSockets, advanced rate limiting, and robust telemetry built-in.

---

## 📂 Architecture & Project Structure

- **[`backend/`](backend/)**: The core engine of IEAP. Built with **FastAPI**, **PostgreSQL**, **Redis**, and **Celery**. This includes our Machine Learning modules, decision engines, CLI, and integration SDKs.
- **[`frontend/`](frontend/)**: The modern user interface built with **Next.js**, **React 18**, and **Tailwind CSS**, designed to smoothly interface with the backend APIs via REST, GraphQL, and WebSockets.

---

## 🏗️ High-Level Architecture

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│                           IEAP Architecture                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │   Web UI    │    │  REST API   │    │   GraphQL   │    │  Webhooks   │  │
│  │ (Next.js)   │    │  (FastAPI)  │    │  (FastAPI)  │    │  (Async)    │  │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘    └──────┬──────┘  │
│         │                  │                  │                  │          │
│  ───────┴──────────────────┴──────────────────┴──────────────────┴───────   │
│                              API Gateway                                     │
│                    (Authentication, Rate Limiting, CORS)                    │
│  ────────────────────────────────────────────────────────────────────────   │
│                                    │                                         │
│         ┌──────────────────────────┼──────────────────────────┐             │
│         │                          │                          │             │
│  ┌──────▼──────┐           ┌───────▼──────┐          ┌───────▼──────┐      │
│  │   ML Model  │           │   Decision   │          │  Orchestrator│      │
│  │   Service   │           │    Engine    │          │   (Agents)   │      │
│  └──────┬──────┘           └───────┬──────┘          └───────┬──────┘      │
│         │                          │                          │             │
│  ───────┴──────────────────────────┴──────────────────────────┴───────      │
│                            Data Pipeline                                     │
│                      (Stream Processing, ETL)                               │
│  ────────────────────────────────────────────────────────────────────────   │
│                                    │                                         │
│    ┌───────────┐     ┌─────────────┼─────────────┐     ┌───────────┐       │
│    │           │     │             │             │     │           │       │
│ ┌──▼───┐  ┌────▼───┐ │  ┌──────────▼──────────┐  │  ┌──▼───┐  ┌────▼───┐  │
│ │Redis │  │Postgres│ │  │    Message Queue    │  │  │Model │  │ Object │  │
│ │Cache │  │   DB   │ │  │      (Celery)       │  │  │Store │  │ Store  │  │
│ └──────┘  └────────┘ │  └─────────────────────┘  │  └──────┘  └────────┘  │
│                      │                           │                          │
└──────────────────────┴───────────────────────────┴──────────────────────────┘
```

---

## 🛠️ Quick Links

- 📖 [Backend Documentation & Setup](backend/README.md)
- 🖥️ [Frontend Documentation & Setup](frontend/README.md)
- 📋 [Comprehensive Production Features](backend/docs/PRODUCTION_FEATURES.md)

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **Docker & Docker Compose** (Recommended for local orchestration)
- **PostgreSQL 15+** & **Redis 7+** (handled by Docker)

### Running via Docker Compose (Recommended)

To run the whole stack (Backend APIs, Database, Redis, Celery Workers, Frontend):

1. Navigate to the `backend` directory (where the unified docker configurations reside):
   ```bash
   cd backend
   ```
2. Start all platform services in the background:
   ```bash
   docker-compose up -d
   ```
3. Visit the API docs at `http://localhost:8000/docs` and the web interface at `http://localhost:3000`.

### Running Locally (Manual Setup)

For granular development, see the specific setup instructions in each directory:

1. **Backend API & Workers**: Follow the local setup guide in [`backend/README.md`](backend/README.md#option-2-local-development).
2. **Frontend App**: Follow the local Next.js setup guide in [`frontend/README.md`](frontend/README.md#getting-started).

---

## 🤝 Contributing

We welcome contributions to the IEAP project! Please read our [Contributing Guidelines](backend/CONTRIBUTING.md) for details on our code of conduct, development workflow, and the process for submitting pull requests.

## 📜 Changelog

To see what has changed in recent versions, please check our [CHANGELOG](backend/CHANGELOG.md).

---

## 📄 License & Support

This project is licensed under the MIT License - see the [LICENSE](backend/LICENSE) file for details.

For enterprise support, bug reports, and feature requests, please [open an issue](../../issues) or contact the core maintainers.