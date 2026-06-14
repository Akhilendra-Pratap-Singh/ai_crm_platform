# Technical Design Document: **Reach** — AI-Native Mini CRM

> Engineering blueprint for implementation. Stack is locked. No code generation — design only.

---

## Table of Contents

1. [Final System Architecture](#1-final-system-architecture)
2. [Final Repository Structure](#2-final-repository-structure)
3. [Database Design](#3-database-design)
4. [SQLAlchemy Model Design](#4-sqlalchemy-model-design)
5. [API Specifications](#5-api-specifications)
6. [AI Architecture](#6-ai-architecture)
7. [Segmentation Engine Design](#7-segmentation-engine-design)
8. [Channel Service Design](#8-channel-service-design)
9. [Frontend Architecture](#9-frontend-architecture)
10. [UI Design System](#10-ui-design-system)
11. [Analytics Design](#11-analytics-design)
12. [Customer Health Score](#12-customer-health-score)
13. [Churn Detection](#13-churn-detection)
14. [AI Campaign Simulator](#14-ai-campaign-simulator)
15. [Seed Data Strategy](#15-seed-data-strategy)
16. [Deployment Architecture](#16-deployment-architecture)
17. [Implementation Plan](#17-implementation-plan)

---

## 1. Final System Architecture

### 1.1 High-Level System Topology

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER (Browser)                                 │
│                                                                             │
│  Dashboard  │  Customers  │  Segments  │  Campaigns  │  Copilot Sidebar    │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
                                   │ HTTPS (fetch / TanStack Query)
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    NEXT.JS 15 FRONTEND (Vercel)                             │
│                                                                             │
│  App Router (SSR + Client Components)                                      │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │  Server Components → initial data fetch (RSC)                       │   │
│  │  Client Components → interactive UI, TanStack Query, Copilot chat   │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│  NEXT_PUBLIC_API_URL = https://reach-api.onrender.com                      │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
                                   │ REST API (JSON)
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    FASTAPI CRM BACKEND (Render)                             │
│                                                                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │Customers │  │ Segments │  │Campaigns │  │ Copilot  │  │ Receipts │    │
│  │  Router  │  │  Router  │  │  Router  │  │  Router  │  │  Router  │    │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘    │
│       │              │              │              │              │         │
│  ┌────▼──────────────▼──────────────▼──────────────▼──────────────▼────┐   │
│  │                     SERVICE LAYER                                   │   │
│  │  customer_service │ segment_service │ campaign_service │ receipt_svc│   │
│  └────────┬────────────────┬────────────────┬────────────────┬────────┘   │
│           │                │                │                │            │
│           ▼                ▼                │                │            │
│  ┌─────────────────────────────────┐       │                │            │
│  │  SQLAlchemy 2.0 (async)         │       │                │            │
│  │  ┌───────────────────────────┐  │       │                │            │
│  │  │    Neon PostgreSQL        │  │       │                │            │
│  │  └───────────────────────────┘  │       │                │            │
│  └─────────────────────────────────┘       │                │            │
│                                            │                │            │
│  ┌─────────────────────────────────┐       │                │            │
│  │  AI LAYER (app/ai/)             │◄──────┘                │            │
│  │  ┌───────────────────────────┐  │                        │            │
│  │  │ Groq Client (httpx)      │  │                        │            │
│  │  │ llama-3.3-70b-versatile  │  │                        │            │
│  │  │ Tool-calling → Services  │  │                        │            │
│  │  └───────────────────────────┘  │                        │            │
│  └─────────────────────────────────┘                        │            │
│                                                             │            │
│  Campaign Send ─── httpx async POST ───┐                   │            │
│                                        │     ◄── callback ──┘            │
└────────────────────────────────────────┼─────────────────────────────────┘
                                         │
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    CHANNEL SERVICE (Render — separate process)              │
│                                                                             │
│  FastAPI (uvicorn)                                                         │
│  POST /api/send → asyncio.create_task(simulate_delivery)                   │
│                         │                                                   │
│                         ├─ Probability engine (per-channel profiles)        │
│                         ├─ Sequential delays (asyncio.sleep)                │
│                         ├─ Status callbacks → httpx POST to CRM /receipts  │
│                         └─ Retry with exponential backoff                   │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 1.2 Sequence Diagram: Campaign Send Flow

```mermaid
sequenceDiagram
    actor M as Marketer
    participant FE as Next.js Frontend
    participant API as FastAPI CRM
    participant DB as Neon PostgreSQL
    participant CH as Channel Service
    participant AI as Groq AI

    M->>FE: Click "Send Campaign"
    FE->>API: POST /api/campaigns {segmentId, channel, message, sendImmediately: true}
    
    API->>DB: Evaluate segment → SELECT customers WHERE rules match
    DB-->>API: List of 489 customer IDs
    
    API->>DB: INSERT 489 communication_logs (status: "pending")
    API->>DB: INSERT campaign (status: "sending", total_sent: 489)
    API-->>FE: 201 Created {id, status: "sending", totalSent: 489}
    
    loop For each batch of 50 recipients
        API->>CH: POST /api/send {communicationLogId, recipient, channel, message, callbackUrl}
        CH-->>API: 202 Accepted
    end
    
    Note over CH: Simulation runs asynchronously
    
    loop For each message (1-30s delays)
        CH->>CH: asyncio.sleep(random 1-5s)
        CH->>CH: Roll dice: delivered vs failed
        
        alt Delivered (87%)
            CH->>API: POST /api/receipts {logId, status: "delivered"}
            API->>DB: UPDATE communication_log SET status="delivered"
            API->>DB: UPDATE campaign SET total_delivered += 1
            
            CH->>CH: asyncio.sleep(random 2-10s)
            CH->>CH: Roll dice: opened? (65%)
            
            opt Opened
                CH->>API: POST /api/receipts {logId, status: "opened"}
                API->>DB: UPDATE communication_log, campaign stats
                
                opt Read → Clicked (cascading probability)
                    CH->>API: POST /api/receipts {logId, status: "read"}
                    CH->>API: POST /api/receipts {logId, status: "clicked"}
                end
            end
        else Failed (13%)
            CH->>API: POST /api/receipts {logId, status: "failed", reason: "..."}
            API->>DB: UPDATE communication_log SET status="failed"
            API->>DB: UPDATE campaign SET total_failed += 1
        end
    end
    
    M->>FE: View campaign detail (polls every 3s)
    FE->>API: GET /api/campaigns/{id}
    API->>DB: SELECT campaign + stats
    DB-->>API: Campaign with updated delivery funnel
    API-->>FE: {campaign, deliveryFunnel, recipients}
```

### 1.3 Sequence Diagram: AI Copilot Flow

```mermaid
sequenceDiagram
    actor M as Marketer
    participant FE as Next.js Frontend
    participant API as FastAPI CRM
    participant COP as Copilot Service
    participant GROQ as Groq API
    participant DB as Neon PostgreSQL

    M->>FE: "Find customers in Mumbai who spent over ₹5000"
    FE->>API: POST /api/copilot/chat {message, conversationHistory}
    
    API->>COP: process_message(message, history)
    COP->>COP: Build system prompt + attach tool definitions
    COP->>GROQ: POST /chat/completions {messages, tools, model: "llama-3.3-70b-versatile"}
    
    GROQ-->>COP: {tool_calls: [{name: "query_customers", args: {rules: [...]}}]}
    
    COP->>DB: Execute segment query (SQLAlchemy)
    DB-->>COP: {count: 187, sample: [...5 customers]}
    
    COP->>GROQ: POST /chat/completions {messages + tool_result}
    GROQ-->>COP: "I found 187 customers in Mumbai who spent over ₹5,000..."
    
    COP-->>API: {reply: "...", actions: [{type: "segment_preview", data: {...}}], suggestedFollowUps: [...]}
    API-->>FE: 200 OK {reply, actions, suggestedFollowUps}
    
    FE->>FE: Render chat message + interactive action card (segment preview with "Save" button)
    
    M->>FE: Clicks "Save as Segment"
    FE->>API: POST /api/segments {name: "Mumbai High Spenders", rules: {...}}
    API->>DB: INSERT segment
    API-->>FE: 201 Created
```

### 1.4 Sequence Diagram: Segment Creation (Manual)

```mermaid
sequenceDiagram
    actor M as Marketer
    participant FE as Next.js Frontend
    participant API as FastAPI CRM
    participant DB as Neon PostgreSQL

    M->>FE: Add filter rule (total_spend >= 5000)
    M->>FE: Add filter rule (city == "Mumbai")
    
    FE->>API: POST /api/segments/preview {rules: {logic: "AND", conditions: [...]}}
    API->>DB: SELECT COUNT(*), sample FROM customers WHERE total_spend >= 5000 AND city = 'Mumbai'
    DB-->>API: {count: 187, sample: [...]}
    API-->>FE: {audienceCount: 187, sample: [...]}
    
    FE->>FE: Update live count badge: "🎯 187 customers match"
    
    M->>FE: Enter name, click "Save Segment"
    FE->>API: POST /api/segments {name: "Mumbai High Spenders", rules: {...}}
    API->>DB: INSERT INTO segments (...) + store audience_count
    API-->>FE: 201 Created {id, name, audienceCount: 187}
    
    FE->>FE: Navigate to /segments, show new segment in list
```

---

## 2. Final Repository Structure

### 2.1 Backend Repository: `xeno-ai-crm-backend`

```
xeno-ai-crm-backend/
│
├── README.md                           # Setup instructions, API docs link
├── requirements.txt                    # Python dependencies
├── Dockerfile                          # For Render deployment
├── render.yaml                         # Render blueprint (optional)
├── .env.example                        # Example environment variables
├── .gitignore
│
├── alembic.ini                         # Alembic config (points to app/database.py)
├── alembic/
│   ├── env.py                          # Migration environment setup
│   ├── script.py.mako                  # Migration template
│   └── versions/                       # Auto-generated migration files
│       └── 001_initial_schema.py
│
├── app/                                # Main application package
│   ├── __init__.py
│   ├── main.py                         # FastAPI app creation, lifespan, router mounting
│   ├── config.py                       # Pydantic BaseSettings (env var loading)
│   ├── database.py                     # Async engine, sessionmaker, get_db dependency
│   │
│   ├── models/                         # SQLAlchemy ORM models
│   │   ├── __init__.py                 # Re-export all models (for Alembic autodiscovery)
│   │   ├── base.py                     # DeclarativeBase with common columns (id, timestamps)
│   │   ├── customer.py                 # Customer model
│   │   ├── order.py                    # Order model
│   │   ├── segment.py                  # Segment model
│   │   ├── campaign.py                 # Campaign model
│   │   └── communication_log.py        # CommunicationLog model
│   │
│   ├── schemas/                        # Pydantic v2 request/response schemas
│   │   ├── __init__.py
│   │   ├── customer.py                 # CustomerCreate, CustomerResponse, CustomerDetail
│   │   ├── order.py                    # OrderCreate, OrderResponse
│   │   ├── segment.py                  # SegmentCreate, SegmentPreview, SegmentResponse
│   │   ├── campaign.py                 # CampaignCreate, CampaignResponse, CampaignDetail
│   │   ├── receipt.py                  # ReceiptCallback
│   │   ├── copilot.py                  # CopilotRequest, CopilotResponse, CopilotAction
│   │   ├── analytics.py               # DashboardStats, CampaignAnalytics
│   │   └── common.py                  # PaginatedResponse, HealthCheck
│   │
│   ├── routers/                        # FastAPI APIRouter modules
│   │   ├── __init__.py
│   │   ├── customers.py               # /api/customers CRUD
│   │   ├── orders.py                   # /api/orders ingest
│   │   ├── segments.py                 # /api/segments CRUD + preview
│   │   ├── campaigns.py               # /api/campaigns CRUD + send
│   │   ├── receipts.py                # /api/receipts callback endpoint
│   │   ├── copilot.py                 # /api/copilot/chat
│   │   ├── analytics.py              # /api/analytics dashboard stats
│   │   └── seed.py                    # /api/seed data seeding endpoint
│   │
│   ├── services/                       # Business logic layer
│   │   ├── __init__.py
│   │   ├── customer_service.py         # Customer CRUD, aggregates, health score
│   │   ├── order_service.py            # Order ingest, aggregate recomputation
│   │   ├── segment_service.py          # Rule engine: JSON → SQLAlchemy filters
│   │   ├── campaign_service.py         # Campaign orchestration, fan-out, stats
│   │   ├── receipt_service.py          # Idempotent callback handler
│   │   ├── analytics_service.py       # Dashboard metrics, campaign analytics
│   │   └── seed_service.py            # Seed data generator
│   │
│   ├── ai/                             # AI layer (Groq integration)
│   │   ├── __init__.py
│   │   ├── groq_client.py             # Groq API client wrapper (httpx)
│   │   ├── prompts.py                 # System prompts, prompt templates
│   │   ├── tools.py                   # Tool/function definitions for LLM
│   │   ├── segmentation_agent.py      # NL → segment rules translation
│   │   ├── campaign_agent.py          # Message drafting, channel recommendation
│   │   ├── analytics_agent.py         # Performance summarization
│   │   ├── recommendation_agent.py    # Proactive suggestions, health insights
│   │   └── copilot_service.py         # Orchestrator: routes intent → agents
│   │
│   └── utils/                          # Shared utilities
│       ├── __init__.py
│       ├── constants.py               # Channels, statuses, operator mappings
│       └── helpers.py                 # Date math, currency formatting, etc.
│
├── channel_service/                    # Channel Simulator (separate FastAPI app)
│   ├── __init__.py
│   ├── main.py                         # FastAPI app for channel simulation
│   ├── config.py                       # Channel service config (callback URL)
│   ├── simulator.py                   # Delivery simulation engine
│   ├── probability.py                 # Per-channel probability profiles
│   └── schemas.py                     # SendRequest, CallbackPayload schemas
│
├── scripts/
│   ├── seed_data.py                   # Standalone seed script (can run via CLI)
│   └── run_channel_service.py         # Start channel service on separate port
│
└── tests/                              # Test directory (structure only)
    ├── __init__.py
    ├── test_customers.py
    ├── test_segments.py
    ├── test_campaigns.py
    └── test_receipts.py
```

### 2.2 Frontend Repository: `xeno-ai-crm-frontend`

```
xeno-ai-crm-frontend/
│
├── README.md
├── package.json
├── package-lock.json
├── next.config.ts                      # Next.js 15 configuration
├── tsconfig.json                       # TypeScript config
├── tailwind.config.ts                  # Tailwind CSS v4 config
├── postcss.config.mjs                 # PostCSS config
├── components.json                     # shadcn/ui configuration
├── .env.example                        # NEXT_PUBLIC_API_URL
├── .env.local                          # Local dev env vars
├── .gitignore
│
├── public/
│   └── favicon.ico
│
├── app/                                # Next.js 15 App Router
│   ├── layout.tsx                      # Root layout: font loading, providers, sidebar, copilot
│   ├── globals.css                     # Tailwind directives + CSS variables (dark theme)
│   ├── page.tsx                        # Dashboard (/)
│   │
│   ├── customers/
│   │   ├── page.tsx                    # Customer list (/customers)
│   │   └── [id]/
│   │       └── page.tsx                # Customer detail (/customers/:id)
│   │
│   ├── segments/
│   │   ├── page.tsx                    # Segment list (/segments)
│   │   └── new/
│   │       └── page.tsx                # Segment builder (/segments/new)
│   │
│   └── campaigns/
│       ├── page.tsx                    # Campaign list (/campaigns)
│       ├── new/
│       │   └── page.tsx                # Campaign wizard (/campaigns/new)
│       └── [id]/
│           └── page.tsx                # Campaign detail (/campaigns/:id)
│
├── components/
│   ├── layout/
│   │   ├── sidebar.tsx                 # App navigation sidebar
│   │   ├── header.tsx                  # Page header + breadcrumbs
│   │   ├── app-shell.tsx               # Main layout: sidebar + content + copilot
│   │   └── nav-item.tsx                # Sidebar nav link component
│   │
│   ├── copilot/
│   │   ├── copilot-provider.tsx        # Context provider for copilot state
│   │   ├── copilot-sidebar.tsx         # Sliding panel (Sheet) for AI chat
│   │   ├── copilot-message.tsx         # Single chat message (user/assistant)
│   │   ├── copilot-action-card.tsx     # Interactive action cards (segment preview, etc.)
│   │   ├── copilot-input.tsx           # Chat text input + suggestion chips
│   │   └── copilot-trigger.tsx         # FAB button to open copilot
│   │
│   ├── dashboard/
│   │   ├── stat-card.tsx               # KPI metric card
│   │   ├── ai-insight-card.tsx         # Proactive AI suggestion card
│   │   ├── recent-campaigns.tsx        # Last 5 campaigns table
│   │   └── quick-actions.tsx           # New Campaign / New Segment buttons
│   │
│   ├── customers/
│   │   ├── customer-table.tsx          # Paginated customer data table
│   │   ├── customer-filters.tsx        # Search + sort controls
│   │   └── customer-profile.tsx        # Customer detail view (orders, comms)
│   │
│   ├── segments/
│   │   ├── segment-list.tsx            # Segment cards/table
│   │   ├── segment-builder.tsx         # Visual rule builder container
│   │   ├── rule-row.tsx                # Single filter rule (field, operator, value)
│   │   ├── ai-segment-input.tsx        # NL text input → AI segment creation
│   │   └── audience-preview.tsx        # Live count + sample customer list
│   │
│   ├── campaigns/
│   │   ├── campaign-list.tsx           # Campaign table with status badges
│   │   ├── campaign-wizard.tsx         # Multi-step campaign creation container
│   │   ├── step-audience.tsx           # Step 1: Select segment
│   │   ├── step-channel.tsx            # Step 2: Select channel
│   │   ├── step-compose.tsx            # Step 3: Write/generate message
│   │   ├── step-preview.tsx            # Step 4: Preview & confirm send
│   │   ├── channel-picker.tsx          # Channel selection cards (WA, SMS, Email, RCS)
│   │   ├── message-composer.tsx        # Message textarea + AI assist buttons
│   │   └── delivery-funnel.tsx         # Horizontal bar funnel chart
│   │
│   └── ui/                             # shadcn/ui primitives (auto-installed via CLI)
│       ├── button.tsx
│       ├── card.tsx
│       ├── badge.tsx
│       ├── dialog.tsx
│       ├── sheet.tsx
│       ├── input.tsx
│       ├── textarea.tsx
│       ├── select.tsx
│       ├── table.tsx
│       ├── separator.tsx
│       ├── skeleton.tsx
│       ├── tooltip.tsx
│       ├── progress.tsx
│       ├── tabs.tsx
│       └── scroll-area.tsx
│
├── hooks/
│   ├── use-customers.ts               # TanStack Query: customer list, detail, search
│   ├── use-segments.ts                # TanStack Query: segment CRUD, preview
│   ├── use-campaigns.ts               # TanStack Query: campaign CRUD, polling analytics
│   ├── use-copilot.ts                 # Copilot chat state, API call, conversation memory
│   ├── use-analytics.ts              # Dashboard stats, campaign performance
│   └── use-debounce.ts               # Debounce hook for search/preview
│
├── lib/
│   ├── api.ts                         # Typed API client (fetch wrapper with base URL)
│   ├── utils.ts                       # cn() helper, date/currency formatters
│   └── constants.ts                   # Channel configs, status colors, nav items
│
├── types/
│   ├── customer.ts                    # Customer, Order, CustomerDetail
│   ├── segment.ts                     # Segment, SegmentRules, SegmentCondition
│   ├── campaign.ts                    # Campaign, CampaignDetail, CommunicationLog, DeliveryFunnel
│   ├── copilot.ts                     # CopilotMessage, CopilotAction, CopilotResponse
│   └── analytics.ts                   # DashboardStats, CampaignMetrics
│
└── providers/
    ├── query-provider.tsx              # TanStack QueryClientProvider
    └── theme-provider.tsx              # Dark mode provider (class-based)
```

---

## 3. Database Design

### 3.1 Table: `customers`

**Purpose:** Stores every shopper's profile and denormalized purchase aggregates for fast segmentation.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK, DEFAULT `gen_random_uuid()` | Unique customer identifier |
| `name` | `VARCHAR(255)` | NOT NULL | Full name |
| `email` | `VARCHAR(255)` | UNIQUE, NOT NULL | Email address |
| `phone` | `VARCHAR(20)` | NULLABLE | Phone number with country code |
| `city` | `VARCHAR(100)` | NULLABLE | City of residence |
| `total_spend` | `DECIMAL(12,2)` | DEFAULT 0 | Sum of all order amounts (denormalized) |
| `order_count` | `INTEGER` | DEFAULT 0 | Total number of orders (denormalized) |
| `last_order_date` | `TIMESTAMPTZ` | NULLABLE | Date of most recent order (denormalized) |
| `avg_order_value` | `DECIMAL(12,2)` | DEFAULT 0 | total_spend / order_count (denormalized) |
| `health_score` | `INTEGER` | DEFAULT 50, CHECK (0-100) | Composite health score (see §12) |
| `churn_risk` | `VARCHAR(10)` | DEFAULT 'medium', CHECK IN ('low','medium','high') | Churn risk label (see §13) |
| `created_at` | `TIMESTAMPTZ` | DEFAULT NOW() | Record creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | DEFAULT NOW() | Last update timestamp |

**Indexes:**
| Index | Columns | Type | Purpose |
|---|---|---|---|
| `idx_customers_email` | `email` | UNIQUE BTREE | Email lookup, uniqueness |
| `idx_customers_city` | `city` | BTREE | City-based segmentation |
| `idx_customers_total_spend` | `total_spend` | BTREE | Spend-based segmentation |
| `idx_customers_last_order` | `last_order_date` | BTREE | Recency-based segmentation |
| `idx_customers_health` | `health_score` | BTREE | Health-based queries |
| `idx_customers_churn` | `churn_risk` | BTREE | Churn-based segmentation |

**Why this table exists:** The customer table is the core entity of the CRM. Denormalized aggregates (`total_spend`, `order_count`, `last_order_date`, `avg_order_value`) are pre-computed on order ingest so that segmentation queries run against flat columns without JOINs. At 2K rows, this isn't strictly needed for performance, but it demonstrates production-grade data modeling where segmentation queries are the hot path.

---

### 3.2 Table: `orders`

**Purpose:** Stores every purchase transaction with line-item detail.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK, DEFAULT `gen_random_uuid()` | Unique order identifier |
| `customer_id` | `UUID` | FK → customers(id) ON DELETE CASCADE, NOT NULL | Owning customer |
| `order_date` | `TIMESTAMPTZ` | NOT NULL | When the order was placed |
| `total_amount` | `DECIMAL(12,2)` | NOT NULL, CHECK > 0 | Order total |
| `items` | `JSONB` | NOT NULL, DEFAULT `'[]'` | Line items: `[{"name": "Serum", "qty": 1, "price": 1400}]` |
| `created_at` | `TIMESTAMPTZ` | DEFAULT NOW() | Record creation timestamp |

**Indexes:**
| Index | Columns | Type | Purpose |
|---|---|---|---|
| `idx_orders_customer_id` | `customer_id` | BTREE | Customer order lookup |
| `idx_orders_date` | `order_date` | BTREE | Date-range queries |

**Why this table exists:** Orders are the raw behavioral data. They feed the denormalized customer aggregates on ingest, and the `items` JSONB column preserves line-item detail for the customer profile view without needing a separate `order_items` table (scope optimization — a full product catalog isn't needed for this demo).

---

### 3.3 Table: `segments`

**Purpose:** Stores saved audience segments as declarative JSON rules.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK, DEFAULT `gen_random_uuid()` | Unique segment identifier |
| `name` | `VARCHAR(255)` | NOT NULL | Human-readable segment name |
| `description` | `TEXT` | NULLABLE | Optional description or AI-generated summary |
| `rules` | `JSONB` | NOT NULL | Filter rules: `{"logic": "AND", "conditions": [...]}` |
| `audience_count` | `INTEGER` | DEFAULT 0 | Cached count of matching customers |
| `created_by` | `VARCHAR(20)` | DEFAULT 'manual', CHECK IN ('manual','ai') | Whether created manually or by copilot |
| `created_at` | `TIMESTAMPTZ` | DEFAULT NOW() | Record creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | DEFAULT NOW() | Last update timestamp |

**Indexes:**
| Index | Columns | Type | Purpose |
|---|---|---|---|
| `idx_segments_created_at` | `created_at` | BTREE | Chronological listing |

**Why this table exists:** Segments are the bridge between customer data and campaigns. Storing rules as JSONB means the segment definition is portable — it can be evaluated at any time against current data, and the rule structure is the same whether created manually via the filter builder or by the AI copilot.

---

### 3.4 Table: `campaigns`

**Purpose:** Stores every campaign with its targeting, message, channel, and aggregated delivery stats.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK, DEFAULT `gen_random_uuid()` | Unique campaign identifier |
| `name` | `VARCHAR(255)` | NOT NULL | Campaign name |
| `segment_id` | `UUID` | FK → segments(id), NOT NULL | Target segment |
| `channel` | `VARCHAR(20)` | NOT NULL, CHECK IN ('whatsapp','sms','email','rcs') | Delivery channel |
| `message_body` | `TEXT` | NOT NULL | Message template (with `{{name}}` variables) |
| `subject` | `VARCHAR(255)` | NULLABLE | Email subject line (email channel only) |
| `status` | `VARCHAR(20)` | NOT NULL, DEFAULT 'draft', CHECK IN ('draft','sending','sent','completed','failed') | Campaign lifecycle status |
| `total_sent` | `INTEGER` | DEFAULT 0 | Messages dispatched to channel service |
| `total_delivered` | `INTEGER` | DEFAULT 0 | Successfully delivered |
| `total_failed` | `INTEGER` | DEFAULT 0 | Delivery failures |
| `total_opened` | `INTEGER` | DEFAULT 0 | Opened by recipient |
| `total_read` | `INTEGER` | DEFAULT 0 | Read by recipient |
| `total_clicked` | `INTEGER` | DEFAULT 0 | Link clicked by recipient |
| `ai_summary` | `TEXT` | NULLABLE | AI-generated performance summary |
| `predicted_delivery_rate` | `DECIMAL(5,2)` | NULLABLE | Pre-send AI prediction (see §14) |
| `predicted_open_rate` | `DECIMAL(5,2)` | NULLABLE | Pre-send AI prediction |
| `predicted_click_rate` | `DECIMAL(5,2)` | NULLABLE | Pre-send AI prediction |
| `sent_at` | `TIMESTAMPTZ` | NULLABLE | When the campaign was dispatched |
| `completed_at` | `TIMESTAMPTZ` | NULLABLE | When all callbacks resolved |
| `created_at` | `TIMESTAMPTZ` | DEFAULT NOW() | Record creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | DEFAULT NOW() | Last update timestamp |

**Indexes:**
| Index | Columns | Type | Purpose |
|---|---|---|---|
| `idx_campaigns_segment` | `segment_id` | BTREE | Segment → campaigns lookup |
| `idx_campaigns_status` | `status` | BTREE | Filter by campaign status |
| `idx_campaigns_sent_at` | `sent_at` | BTREE | Chronological campaign listing |

**Why this table exists:** The campaign table is the operational core — it connects a segment to a channel and message, tracks lifecycle status, and stores denormalized delivery stats. Stats are denormalized counters that increment on each receipt callback, avoiding expensive COUNT queries on `communication_logs` for every dashboard view.

---

### 3.5 Table: `communication_logs`

**Purpose:** Per-recipient delivery tracking — one row per (campaign, customer) combination.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | PK, DEFAULT `gen_random_uuid()` | Unique log entry |
| `campaign_id` | `UUID` | FK → campaigns(id) ON DELETE CASCADE, NOT NULL | Parent campaign |
| `customer_id` | `UUID` | FK → customers(id), NOT NULL | Recipient customer |
| `channel` | `VARCHAR(20)` | NOT NULL | Delivery channel |
| `status` | `VARCHAR(20)` | NOT NULL, DEFAULT 'pending', CHECK IN ('pending','sent','delivered','failed','opened','read','clicked') | Current lifecycle status |
| `personalized_message` | `TEXT` | NULLABLE | Message with `{{name}}` replaced |
| `sent_at` | `TIMESTAMPTZ` | NULLABLE | When sent to channel service |
| `delivered_at` | `TIMESTAMPTZ` | NULLABLE | When delivered |
| `failed_at` | `TIMESTAMPTZ` | NULLABLE | When failed |
| `opened_at` | `TIMESTAMPTZ` | NULLABLE | When opened |
| `read_at` | `TIMESTAMPTZ` | NULLABLE | When read |
| `clicked_at` | `TIMESTAMPTZ` | NULLABLE | When clicked |
| `failure_reason` | `VARCHAR(255)` | NULLABLE | Channel-specific failure reason |
| `created_at` | `TIMESTAMPTZ` | DEFAULT NOW() | Record creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | DEFAULT NOW() | Last update timestamp |

**Indexes:**
| Index | Columns | Type | Purpose |
|---|---|---|---|
| `idx_commlogs_campaign` | `campaign_id` | BTREE | Campaign → logs lookup |
| `idx_commlogs_customer` | `customer_id` | BTREE | Customer → communication history |
| `idx_commlogs_status` | `status` | BTREE | Status-based filtering |
| `uq_commlogs_campaign_customer` | `(campaign_id, customer_id)` | UNIQUE | One log per customer per campaign |

**Why this table exists:** This table models the full delivery lifecycle per recipient. Each row tracks a single message's journey from `pending` → `sent` → `delivered` → `opened` → `read` → `clicked` (or `failed`). The unique constraint on `(campaign_id, customer_id)` prevents duplicate sends and enables idempotent receipt handling.

---

### 3.6 Entity Relationship Diagram

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : "places"
    CUSTOMER ||--o{ COMMUNICATION_LOG : "receives"
    SEGMENT ||--o{ CAMPAIGN : "targets"
    CAMPAIGN ||--o{ COMMUNICATION_LOG : "generates"

    CUSTOMER {
        uuid id PK
        varchar name
        varchar email UK
        varchar phone
        varchar city
        decimal total_spend
        int order_count
        timestamptz last_order_date
        decimal avg_order_value
        int health_score
        varchar churn_risk
    }

    ORDER {
        uuid id PK
        uuid customer_id FK
        timestamptz order_date
        decimal total_amount
        jsonb items
    }

    SEGMENT {
        uuid id PK
        varchar name
        text description
        jsonb rules
        int audience_count
        varchar created_by
    }

    CAMPAIGN {
        uuid id PK
        varchar name
        uuid segment_id FK
        varchar channel
        text message_body
        varchar status
        int total_sent
        int total_delivered
        int total_failed
        int total_opened
        int total_read
        int total_clicked
        text ai_summary
    }

    COMMUNICATION_LOG {
        uuid id PK
        uuid campaign_id FK
        uuid customer_id FK
        varchar channel
        varchar status
        timestamptz sent_at
        timestamptz delivered_at
        timestamptz opened_at
        timestamptz read_at
        timestamptz clicked_at
        timestamptz failed_at
        varchar failure_reason
    }
```

---

## 4. SQLAlchemy Model Design

### 4.1 Base Model

All models inherit from a common `Base` class that provides shared columns:

| Field | Type | Behavior |
|---|---|---|
| `id` | `UUID` | Primary key, auto-generated via `server_default=func.gen_random_uuid()` |
| `created_at` | `DateTime(timezone=True)` | Auto-set on insert via `server_default=func.now()` |
| `updated_at` | `DateTime(timezone=True)` | Auto-set on insert and update via `onupdate=func.now()` |

### 4.2 Model Inventory

| Model | File | Table | Key Relationships |
|---|---|---|---|
| `Customer` | `models/customer.py` | `customers` | Has many `Order`, has many `CommunicationLog` |
| `Order` | `models/order.py` | `orders` | Belongs to `Customer` |
| `Segment` | `models/segment.py` | `segments` | Has many `Campaign` |
| `Campaign` | `models/campaign.py` | `campaigns` | Belongs to `Segment`, has many `CommunicationLog` |
| `CommunicationLog` | `models/communication_log.py` | `communication_logs` | Belongs to `Campaign`, belongs to `Customer` |

### 4.3 Relationship Definitions

| Parent | Child | Relationship Type | Cascade | Lazy Loading |
|---|---|---|---|---|
| `Customer` → `Order` | One-to-Many | `cascade="all, delete-orphan"` | `selectin` |
| `Customer` → `CommunicationLog` | One-to-Many | `cascade="all, delete-orphan"` | `selectin` |
| `Segment` → `Campaign` | One-to-Many | None (don't delete campaigns if segment deleted) | `selectin` |
| `Campaign` → `CommunicationLog` | One-to-Many | `cascade="all, delete-orphan"` | `selectin` |

### 4.4 Model Responsibilities

| Model | Responsibilities |
|---|---|
| **Customer** | Stores profile + denormalized aggregates. Provides computed properties (`is_churning`, `days_since_last_order`). Aggregates are updated via `order_service` on order ingest. |
| **Order** | Raw transaction data. On create, triggers recomputation of parent customer's `total_spend`, `order_count`, `last_order_date`, `avg_order_value`. |
| **Segment** | Stores declarative rules as JSONB. `audience_count` is refreshed on create/update by running the rules through the segment engine. |
| **Campaign** | Orchestration entity. On send, evaluates segment → creates `CommunicationLog` entries → fans out to channel service. Denormalized stat counters are incremented by `receipt_service`. |
| **CommunicationLog** | Per-recipient state machine. Status can only advance forward. Timestamps are set per status transition. `uq_commlogs_campaign_customer` prevents duplicate entries. |

### 4.5 JSONB Column Structures

**`orders.items`:**
```json
[
  {"name": "Vitamin C Serum", "qty": 1, "price": 1400.00},
  {"name": "Hydrating Toner", "qty": 2, "price": 700.00}
]
```

**`segments.rules`:**
```json
{
  "logic": "AND",
  "conditions": [
    {"field": "total_spend", "operator": "gte", "value": 5000},
    {"field": "city", "operator": "eq", "value": "Mumbai"},
    {"field": "last_order_date", "operator": "within_days", "value": 90}
  ]
}
```

---

## 5. API Specifications

### 5.1 Customers

#### `GET /api/customers`

| Attribute | Value |
|---|---|
| **Description** | List customers with pagination, search, sorting |
| **Auth** | None (demo) |

**Query Parameters:**

| Param | Type | Required | Default | Validation |
|---|---|---|---|---|
| `page` | `int` | No | `1` | `>= 1` |
| `limit` | `int` | No | `20` | `1-100` |
| `search` | `str` | No | `None` | Max 255 chars |
| `sort_by` | `str` | No | `created_at` | Must be in: `name, email, city, total_spend, order_count, last_order_date, health_score, created_at` |
| `sort_order` | `str` | No | `desc` | Must be: `asc` or `desc` |
| `city` | `str` | No | `None` | Filter by city |
| `churn_risk` | `str` | No | `None` | Filter: `low`, `medium`, `high` |

**Response Schema (200):**
```json
{
  "data": [
    {
      "id": "uuid",
      "name": "string",
      "email": "string",
      "phone": "string | null",
      "city": "string | null",
      "totalSpend": "number",
      "orderCount": "number",
      "lastOrderDate": "string (ISO8601) | null",
      "avgOrderValue": "number",
      "healthScore": "number (0-100)",
      "churnRisk": "string (low|medium|high)",
      "createdAt": "string (ISO8601)"
    }
  ],
  "pagination": {
    "page": "number",
    "limit": "number",
    "total": "number",
    "totalPages": "number"
  }
}
```

---

#### `GET /api/customers/{customer_id}`

**Response Schema (200):**
```json
{
  "customer": { "...same as list item..." },
  "orders": [
    {
      "id": "uuid",
      "orderDate": "string (ISO8601)",
      "totalAmount": "number",
      "items": [{"name": "string", "qty": "number", "price": "number"}]
    }
  ],
  "communications": [
    {
      "id": "uuid",
      "campaignId": "uuid",
      "campaignName": "string",
      "channel": "string",
      "status": "string",
      "sentAt": "string | null",
      "deliveredAt": "string | null",
      "openedAt": "string | null"
    }
  ]
}
```

**Validation:** `customer_id` must be a valid UUID. Returns 404 if not found.

---

### 5.2 Orders

#### `POST /api/orders`

| Attribute | Value |
|---|---|
| **Description** | Ingest a new order. Triggers customer aggregate recomputation and health score update. |

**Request Schema:**
```json
{
  "customerId": "uuid (required)",
  "orderDate": "string ISO8601 (required)",
  "totalAmount": "number > 0 (required)",
  "items": [
    {"name": "string (required)", "qty": "int >= 1 (required)", "price": "number > 0 (required)"}
  ]
}
```

**Response Schema (201):**
```json
{
  "id": "uuid",
  "customerId": "uuid",
  "orderDate": "string",
  "totalAmount": "number",
  "items": [...]
}
```

**Side Effects:**
1. Recompute customer `total_spend`, `order_count`, `last_order_date`, `avg_order_value`
2. Recompute customer `health_score` and `churn_risk`

---

### 5.3 Segments

#### `POST /api/segments/preview`

| Attribute | Value |
|---|---|
| **Description** | Preview a segment without saving. Returns audience count + sample. |

**Request Schema:**
```json
{
  "rules": {
    "logic": "AND | OR (required)",
    "conditions": [
      {
        "field": "string (required, must be valid customer field)",
        "operator": "string (required, must be valid operator)",
        "value": "any (required)"
      }
    ]
  }
}
```

**Validation Rules:**
- `field` must be one of: `name`, `email`, `city`, `total_spend`, `order_count`, `last_order_date`, `avg_order_value`, `health_score`, `churn_risk`, `created_at`
- `operator` must be one of: `eq`, `neq`, `gt`, `gte`, `lt`, `lte`, `contains`, `within_days`, `not_within_days`
- `conditions` must have at least 1 element

**Response Schema (200):**
```json
{
  "audienceCount": "number",
  "sample": [
    {"id": "uuid", "name": "string", "totalSpend": "number", "lastOrderDate": "string | null", "city": "string | null"}
  ]
}
```

---

#### `POST /api/segments`

**Request Schema:**
```json
{
  "name": "string (required, 1-255 chars)",
  "description": "string (optional)",
  "rules": { "...same as preview..." },
  "createdBy": "string (optional, default: 'manual')"
}
```

**Response Schema (201):**
```json
{
  "id": "uuid",
  "name": "string",
  "description": "string | null",
  "rules": {...},
  "audienceCount": "number",
  "createdBy": "string",
  "createdAt": "string"
}
```

---

#### `GET /api/segments`

**Response Schema (200):**
```json
{
  "data": [
    {
      "id": "uuid",
      "name": "string",
      "description": "string | null",
      "audienceCount": "number",
      "createdBy": "string",
      "createdAt": "string"
    }
  ]
}
```

---

#### `GET /api/segments/{segment_id}`

Returns full segment detail including rules. 404 if not found.

---

### 5.4 Campaigns

#### `POST /api/campaigns`

**Request Schema:**
```json
{
  "name": "string (required, 1-255 chars)",
  "segmentId": "uuid (required, must exist)",
  "channel": "string (required, must be: whatsapp|sms|email|rcs)",
  "messageBody": "string (required, 1-2000 chars)",
  "subject": "string (optional, for email only, 1-255 chars)",
  "sendImmediately": "boolean (required)"
}
```

**Validation Rules:**
- `segmentId` must reference an existing segment
- `subject` is required if `channel` is `email`
- `messageBody` max length varies by channel: SMS=160, WhatsApp=4096, Email=unlimited, RCS=1000

**Response Schema (201):**
```json
{
  "id": "uuid",
  "name": "string",
  "segmentId": "uuid",
  "channel": "string",
  "status": "string (draft|sending)",
  "totalSent": "number",
  "sentAt": "string | null",
  "predictedDeliveryRate": "number | null",
  "predictedOpenRate": "number | null",
  "predictedClickRate": "number | null"
}
```

---

#### `GET /api/campaigns`

**Query Parameters:** `page`, `limit`, `status` (optional filter)

**Response Schema (200):**
```json
{
  "data": [
    {
      "id": "uuid",
      "name": "string",
      "segmentName": "string",
      "channel": "string",
      "status": "string",
      "totalSent": "number",
      "totalDelivered": "number",
      "totalFailed": "number",
      "totalOpened": "number",
      "sentAt": "string | null",
      "createdAt": "string"
    }
  ],
  "pagination": {...}
}
```

---

#### `GET /api/campaigns/{campaign_id}`

**Response Schema (200):**
```json
{
  "campaign": {
    "id": "uuid",
    "name": "string",
    "segmentId": "uuid",
    "segmentName": "string",
    "channel": "string",
    "messageBody": "string",
    "subject": "string | null",
    "status": "string",
    "totalSent": "number",
    "totalDelivered": "number",
    "totalFailed": "number",
    "totalOpened": "number",
    "totalRead": "number",
    "totalClicked": "number",
    "aiSummary": "string | null",
    "predictedDeliveryRate": "number | null",
    "predictedOpenRate": "number | null",
    "predictedClickRate": "number | null",
    "sentAt": "string | null",
    "completedAt": "string | null"
  },
  "deliveryFunnel": [
    {"stage": "string", "count": "number", "percentage": "number"}
  ],
  "recipients": [
    {
      "customerId": "uuid",
      "customerName": "string",
      "customerEmail": "string",
      "status": "string",
      "sentAt": "string | null",
      "deliveredAt": "string | null",
      "openedAt": "string | null",
      "readAt": "string | null",
      "clickedAt": "string | null",
      "failureReason": "string | null"
    }
  ]
}
```

---

### 5.5 Receipts (Callback)

#### `POST /api/receipts`

| Attribute | Value |
|---|---|
| **Description** | Channel Service calls this to report delivery status. Must be idempotent. |

**Request Schema:**
```json
{
  "communicationLogId": "uuid (required)",
  "campaignId": "uuid (required)",
  "status": "string (required, must be: delivered|failed|opened|read|clicked)",
  "timestamp": "string ISO8601 (required)",
  "metadata": {
    "failureReason": "string | null"
  }
}
```

**Validation Rules:**
- Status can only advance forward (pending → sent → delivered → opened → read → clicked)
- Duplicate (same logId + status) is a no-op, returns 200
- `failureReason` is required if `status` is `failed`

**Response Schema (200):**
```json
{
  "acknowledged": true,
  "logId": "uuid",
  "previousStatus": "string",
  "newStatus": "string"
}
```

---

### 5.6 Analytics

#### `GET /api/analytics/dashboard`

**Response Schema (200):**
```json
{
  "totalCustomers": "number",
  "totalOrders": "number",
  "averageOrderValue": "number",
  "totalCampaigns": "number",
  "totalRevenue": "number",
  "churnDistribution": {
    "low": "number",
    "medium": "number",
    "high": "number"
  },
  "recentCampaigns": [
    {"id": "uuid", "name": "string", "channel": "string", "status": "string", "sentAt": "string | null"}
  ],
  "aiInsight": "string (AI-generated proactive suggestion)"
}
```

---

### 5.7 Copilot

#### `POST /api/copilot/chat`

**Request Schema:**
```json
{
  "message": "string (required, 1-2000 chars)",
  "conversationHistory": [
    {"role": "user | assistant", "content": "string"}
  ]
}
```

**Response Schema (200):**
```json
{
  "reply": "string (markdown formatted)",
  "actions": [
    {
      "type": "string (segment_preview | campaign_draft | analytics_summary | segment_created | campaign_created)",
      "data": "object (varies by action type)"
    }
  ],
  "suggestedFollowUps": ["string", "string", "string"]
}
```

**Action Data Schemas:**

| Action Type | Data Shape |
|---|---|
| `segment_preview` | `{rules: {...}, audienceCount: number, sample: [...]}` |
| `segment_created` | `{segmentId: uuid, name: string, audienceCount: number}` |
| `campaign_draft` | `{segmentId: uuid, channel: string, messageBody: string, subject?: string}` |
| `campaign_created` | `{campaignId: uuid, name: string, totalSent: number}` |
| `analytics_summary` | `{campaignId: uuid, summary: string, stats: {...}}` |

---

### 5.8 Seed

#### `POST /api/seed`

**Query Parameters:** `customers` (default: 2000), `orders` (default: 8000)

**Response Schema (200):**
```json
{
  "message": "Seed completed",
  "customersCreated": "number",
  "ordersCreated": "number",
  "segmentsCreated": "number",
  "timeElapsed": "string (e.g. '4.2s')"
}
```

---

## 6. AI Architecture

### 6.1 Module Directory: `app/ai/`

```
app/ai/
├── __init__.py
├── groq_client.py              # Groq API wrapper
├── prompts.py                  # All system prompts and templates
├── tools.py                    # Tool/function definitions
├── segmentation_agent.py       # NL → segment rules
├── campaign_agent.py           # Message drafting + channel recommendation
├── analytics_agent.py          # Campaign performance analysis
├── recommendation_agent.py     # Proactive insights + suggestions
└── copilot_service.py          # Master orchestrator
```

### 6.2 Module Responsibilities

#### `groq_client.py`

| Responsibility | Detail |
|---|---|
| **Connection management** | Initialize async httpx client with Groq base URL (`https://api.groq.com/openai/v1`) and API key |
| **Chat completion** | Wrapper for `POST /chat/completions` with model set to `llama-3.3-70b-versatile` |
| **Tool calling** | Send tools array, parse `tool_calls` from response, handle multi-turn tool execution |
| **Error handling** | Retry on 429 (rate limit) with exponential backoff (1s, 2s, 4s), timeout after 30s |
| **Response parsing** | Extract text content, tool calls, and finish reason from Groq response |

**Interface:**

| Method | Signature | Returns |
|---|---|---|
| `chat` | `(messages: list[dict], tools: list[dict] | None, temperature: float = 0.7, max_tokens: int = 1000) → GroqResponse` | Parsed response with `content`, `tool_calls`, `finish_reason` |
| `chat_with_tools` | `(messages: list[dict], tools: list[dict], tool_executor: Callable) → str` | Final text response after all tool calls are resolved |

---

#### `prompts.py`

| Prompt | Purpose |
|---|---|
| `COPILOT_SYSTEM_PROMPT` | Main system prompt defining Reach Copilot's role, brand context (GlowUp Beauty), available customer fields, channels, behavioral instructions, and response format |
| `SEGMENTATION_PROMPT` | Instructions for translating natural language audience descriptions into structured JSON rules |
| `MESSAGE_DRAFT_PROMPT` | Instructions for drafting channel-appropriate marketing messages given segment context and campaign goal |
| `ANALYTICS_SUMMARY_PROMPT` | Instructions for analyzing campaign stats and generating plain-English performance insights |
| `RECOMMENDATION_PROMPT` | Instructions for generating proactive suggestions based on customer data summary |
| `CAMPAIGN_PREDICTION_PROMPT` | Instructions for predicting delivery/open/click rates given segment and channel context |

---

#### `tools.py`

Defines the tool array in Groq-compatible format (OpenAI-compatible). Each tool has:

| Tool Name | Description | Parameters | Returns |
|---|---|---|---|
| `query_customers` | Query customers matching filter rules | `rules: SegmentRules` | `{count: int, sample: list[Customer]}` |
| `create_segment` | Save a segment with given rules and name | `name: str, rules: SegmentRules, description: str` | `{segmentId: uuid, audienceCount: int}` |
| `draft_message` | Generate a marketing message | `channel: str, goal: str, segmentContext: str` | `{messageBody: str, subject?: str}` |
| `create_campaign` | Create and optionally send a campaign | `segmentId: uuid, channel: str, messageBody: str, name: str, sendImmediately: bool` | `{campaignId: uuid, totalSent: int}` |
| `get_campaign_stats` | Get delivery stats for a campaign | `campaignId: uuid` | `{stats: CampaignStats}` |
| `get_customer_insights` | Get summary of customer base | None | `{totalCustomers, avgSpend, churnRate, topCities}` |

---

#### `segmentation_agent.py`

| Responsibility | Detail |
|---|---|
| **Input** | Natural language string (e.g., "Customers in Mumbai who spent over ₹5000") |
| **Process** | Call Groq with `SEGMENTATION_PROMPT` + user input → LLM returns structured JSON rules |
| **Output** | Validated `SegmentRules` Pydantic model |
| **Validation** | Verifies each `field` and `operator` against the allowed set before returning |
| **Fallback** | If LLM returns malformed rules, return error message to user instead of crashing |

---

#### `campaign_agent.py`

| Responsibility | Detail |
|---|---|
| **Message drafting** | Given channel + goal + segment context, generate channel-appropriate copy. SMS: ≤160 chars. WhatsApp: casual, emoji-rich. Email: subject + body. RCS: structured card. |
| **Channel recommendation** | Given segment characteristics (size, demographics), recommend the best channel with reasoning |
| **Message variants** | Generate rewrite, shorter, more-casual variants on request |

---

#### `analytics_agent.py`

| Responsibility | Detail |
|---|---|
| **Campaign summarization** | Given campaign stats (sent, delivered, opened, read, clicked, failed), generate a 2-3 sentence performance summary |
| **Benchmarking** | Compare rates against hardcoded channel-specific benchmarks |
| **Recommendations** | Suggest next actions (e.g., "Try A/B testing", "Clean phone numbers") |

---

#### `recommendation_agent.py`

| Responsibility | Detail |
|---|---|
| **Proactive insights** | Called on dashboard load. Receives customer base summary → generates one actionable insight |
| **Churn alerts** | "X% of customers haven't ordered in 60+ days — create a win-back campaign?" |
| **High-value alerts** | "Your top 10% of customers account for Y% of revenue — reward them" |

---

#### `copilot_service.py` (Master Orchestrator)

| Responsibility | Detail |
|---|---|
| **Intent routing** | Receives user message + conversation history → calls Groq with full tool set → dispatches tool calls to appropriate agents/services |
| **Multi-turn management** | Handles conversation loop: user → LLM → tool_call → execute → feed result → LLM → final response |
| **Action extraction** | Parses tool call results into structured `CopilotAction` objects for the frontend to render as interactive cards |
| **Follow-up generation** | Generates 2-3 suggested follow-up messages based on conversation context |
| **Error isolation** | If a tool call fails, returns a graceful error message instead of crashing the whole conversation |

### 6.3 Tool-Calling Workflow

```
1. User sends message → copilot_service receives it
2. copilot_service builds messages array:
   [system_prompt, ...conversation_history, user_message]
3. Call groq_client.chat(messages, tools=ALL_TOOLS)
4. Groq returns response with optional tool_calls
5. If tool_calls present:
   a. For each tool_call:
      - Parse function name and arguments
      - Validate arguments via Pydantic
      - Execute the corresponding service function (DB queries, etc.)
      - Collect result
   b. Append tool results to messages
   c. Call Groq again with updated messages (tool results included)
   d. Repeat if Groq returns more tool_calls (max 3 iterations)
6. Extract final text response
7. Package response with:
   - reply (text)
   - actions (structured data from tool executions)
   - suggestedFollowUps (3 contextual suggestions)
8. Return CopilotResponse to router
```

### 6.4 Structured JSON Outputs

The LLM is instructed to return structured JSON in its tool call arguments. Pydantic validates everything:

```
User says: "Show me churning customers in Delhi"
                    ↓
LLM generates tool_call:
  name: "query_customers"
  arguments: {
    "rules": {
      "logic": "AND",
      "conditions": [
        {"field": "last_order_date", "operator": "not_within_days", "value": 60},
        {"field": "city", "operator": "eq", "value": "Delhi"}
      ]
    }
  }
                    ↓
Pydantic validates: SegmentRules(**arguments["rules"])
                    ↓
segment_service.preview(rules) → {count: 89, sample: [...]}
                    ↓
Feed result back to LLM → generates conversational response
```

---

## 7. Segmentation Engine Design

### 7.1 Three-Stage Pipeline

```
┌─────────────────────┐     ┌──────────────────────┐     ┌───────────────────────┐
│  STAGE 1: INPUT      │     │  STAGE 2: RULES       │     │  STAGE 3: QUERY        │
│                     │     │                      │     │                       │
│  Natural Language   │────►│  Structured JSON     │────►│  SQLAlchemy Filters   │
│  OR                 │     │  (Pydantic-validated) │     │  → DB Query → Results │
│  Manual Filter UI   │     │                      │     │                       │
└─────────────────────┘     └──────────────────────┘     └───────────────────────┘
```

### 7.2 Stage 1 → Stage 2: NL → Rules

**AI path (via `segmentation_agent.py`):**

| Input | Output |
|---|---|
| `"Customers in Mumbai who spent over ₹5000"` | `{"logic": "AND", "conditions": [{"field": "city", "operator": "eq", "value": "Mumbai"}, {"field": "total_spend", "operator": "gte", "value": 5000}]}` |
| `"New customers from last month"` | `{"logic": "AND", "conditions": [{"field": "created_at", "operator": "within_days", "value": 30}]}` |
| `"People who haven't ordered in 60 days and spent less than ₹2000"` | `{"logic": "AND", "conditions": [{"field": "last_order_date", "operator": "not_within_days", "value": 60}, {"field": "total_spend", "operator": "lt", "value": 2000}]}` |
| `"Either high spenders or frequent buyers"` | `{"logic": "OR", "conditions": [{"field": "total_spend", "operator": "gte", "value": 10000}, {"field": "order_count", "operator": "gte", "value": 8}]}` |

**Manual path (via frontend filter builder):**
The frontend sends the same JSON structure directly — no AI involved.

### 7.3 Stage 2 → Stage 3: Rules → SQLAlchemy

The `segment_service.py` contains a **rule engine** that maps each condition to a SQLAlchemy filter clause:

**Operator Mapping Table:**

| Operator | SQLAlchemy Expression | Field Types | Example |
|---|---|---|---|
| `eq` | `column == value` | All | `Customer.city == "Mumbai"` |
| `neq` | `column != value` | All | `Customer.city != "Delhi"` |
| `gt` | `column > value` | Numeric, Date | `Customer.total_spend > 5000` |
| `gte` | `column >= value` | Numeric, Date | `Customer.order_count >= 3` |
| `lt` | `column < value` | Numeric, Date | `Customer.health_score < 30` |
| `lte` | `column <= value` | Numeric, Date | `Customer.avg_order_value <= 1000` |
| `contains` | `column.ilike(f"%{value}%")` | String | `Customer.name.ilike("%sharma%")` |
| `within_days` | `column >= func.now() - interval` | Date | `Customer.last_order_date >= now() - 90 days` |
| `not_within_days` | `column < func.now() - interval` | Date | `Customer.last_order_date < now() - 60 days` |

**Logic combiner:**
- `"AND"` → `sqlalchemy.and_(*filters)`
- `"OR"` → `sqlalchemy.or_(*filters)`

**Field validation whitelist:**

| Allowed Field | Column Type | Notes |
|---|---|---|
| `name` | String | Contains search only |
| `email` | String | Contains search only |
| `city` | String | Eq/neq only |
| `total_spend` | Numeric | All numeric operators |
| `order_count` | Numeric | All numeric operators |
| `last_order_date` | Date | within_days, not_within_days, gt, lt, etc. |
| `avg_order_value` | Numeric | All numeric operators |
| `health_score` | Numeric | All numeric operators |
| `churn_risk` | String | Eq/neq only (`low`, `medium`, `high`) |
| `created_at` | Date | within_days, not_within_days |

### 7.4 Full Example

```
INPUT (Natural Language):
"Find me high-value customers in Bangalore who are at risk of churning"

STAGE 1 → STAGE 2 (AI translates):
{
  "logic": "AND",
  "conditions": [
    {"field": "total_spend", "operator": "gte", "value": 8000},
    {"field": "city", "operator": "eq", "value": "Bangalore"},
    {"field": "churn_risk", "operator": "eq", "value": "high"}
  ]
}

STAGE 2 → STAGE 3 (Engine builds):
query = select(Customer).where(
    and_(
        Customer.total_spend >= 8000,
        Customer.city == "Bangalore",
        Customer.churn_risk == "high"
    )
)

count_query = select(func.count()).select_from(query.subquery())
sample_query = query.limit(5)

OUTPUT:
{
  "audienceCount": 47,
  "sample": [
    {"id": "...", "name": "Vikram Singh", "totalSpend": 12400, ...},
    ...
  ]
}
```

---

## 8. Channel Service Design

### 8.1 Architecture

The Channel Service is a **separate FastAPI application** living in `channel_service/` within the backend repo. It runs on a different port (e.g., `:8001`) and communicates with the CRM backend via HTTP.

### 8.2 POST /api/send

**Request Schema (from CRM):**
```json
{
  "communicationLogId": "uuid",
  "campaignId": "uuid",
  "recipientPhone": "string | null",
  "recipientEmail": "string | null",
  "recipientName": "string",
  "channel": "whatsapp | sms | email | rcs",
  "messageBody": "string (personalized, {{name}} already replaced)",
  "callbackUrl": "string (https://reach-api.onrender.com/api/receipts)"
}
```

**Response:** `202 Accepted` immediately. Simulation runs asynchronously.

### 8.3 Simulation Engine (`simulator.py`)

Upon receiving a send request:

1. **Immediately** return 202
2. **Create an async task:** `asyncio.create_task(simulate_delivery(request))`
3. The task follows the probability cascade:

```
┌──────────────────────────────────────────────────────────────┐
│  simulate_delivery(request)                                   │
│                                                              │
│  1. await asyncio.sleep(uniform(1.0, 5.0))                   │
│  2. Roll delivered? → probability[channel]["delivered"]       │
│     ├── NO → callback(status="failed", reason=random_reason) │
│     │        STOP                                            │
│     └── YES → callback(status="delivered")                   │
│                                                              │
│  3. await asyncio.sleep(uniform(2.0, 10.0))                  │
│  4. Roll opened? → probability[channel]["opened"]            │
│     ├── NO → STOP                                            │
│     └── YES → callback(status="opened")                      │
│                                                              │
│  5. await asyncio.sleep(uniform(1.0, 5.0))                   │
│  6. Roll read? → probability[channel]["read"]                │
│     ├── NO → STOP                                            │
│     └── YES → callback(status="read")                        │
│                                                              │
│  7. await asyncio.sleep(uniform(3.0, 15.0))                  │
│  8. Roll clicked? → probability[channel]["clicked"]          │
│     ├── NO → STOP                                            │
│     └── YES → callback(status="clicked")                     │
│              STOP                                            │
└──────────────────────────────────────────────────────────────┘
```

### 8.4 Probability Profiles (`probability.py`)

| Stage | WhatsApp | SMS | Email | RCS |
|---|---|---|---|---|
| Delivered (of sent) | 92% | 88% | 85% | 80% |
| Opened (of delivered) | 72% | 55% | 35% | 60% |
| Read (of opened) | 80% | 65% | 50% | 70% |
| Clicked (of read) | 35% | 20% | 25% | 30% |

**Failure reasons per channel:**

| Channel | Reasons |
|---|---|
| WhatsApp | `phone_not_registered`, `rate_limited`, `template_rejected` |
| SMS | `invalid_number`, `carrier_blocked`, `rate_limited` |
| Email | `bounced`, `spam_filtered`, `invalid_address` |
| RCS | `device_not_supported`, `carrier_not_supported`, `timeout` |

### 8.5 Callback Flow

Each callback is an HTTP POST to the CRM's `/api/receipts` endpoint:

```json
{
  "communicationLogId": "uuid (from original send request)",
  "campaignId": "uuid",
  "status": "delivered | failed | opened | read | clicked",
  "timestamp": "ISO8601 (current time)",
  "metadata": {
    "failureReason": "string | null"
  }
}
```

### 8.6 Retry Logic

If the callback POST fails (non-2xx response or connection error):

| Attempt | Delay | Max Attempts |
|---|---|---|
| 1st retry | 1 second | — |
| 2nd retry | 2 seconds | — |
| 3rd retry | 4 seconds | 3 retries total |

After 3 failures, log the dead letter in-memory (print to stderr) and move on.

### 8.7 Concurrency Control

Use `asyncio.Semaphore(50)` to limit concurrent simulations. This prevents memory exhaustion if a campaign sends to 500+ recipients simultaneously.

---

## 9. Frontend Architecture

### 9.1 Page Hierarchy

```
/ (Dashboard)
├── /customers (Customer List)
│   └── /customers/[id] (Customer Detail)
├── /segments (Segment List)
│   └── /segments/new (Segment Builder)
└── /campaigns (Campaign List)
    ├── /campaigns/new (Campaign Wizard)
    └── /campaigns/[id] (Campaign Detail + Analytics)
```

### 9.2 Component Hierarchy

```
RootLayout
├── QueryProvider (TanStack)
├── ThemeProvider (dark mode)
├── AppShell
│   ├── Sidebar
│   │   ├── Logo
│   │   ├── NavItem (Dashboard)
│   │   ├── NavItem (Customers)
│   │   ├── NavItem (Segments)
│   │   └── NavItem (Campaigns)
│   │
│   ├── Main Content Area
│   │   ├── Header (page title + breadcrumbs)
│   │   └── {Page Content} ← varies by route
│   │
│   └── CopilotProvider
│       ├── CopilotTrigger (floating button)
│       └── CopilotSidebar (Sheet)
│           ├── CopilotMessage[] (chat bubbles)
│           │   └── CopilotActionCard (interactive cards)
│           └── CopilotInput (text + suggestions)
```

### 9.3 State Management Strategy

| State Type | Solution | Reasoning |
|---|---|---|
| **Server state** (customers, segments, campaigns) | TanStack Query v5 | Caching, automatic refetching, stale-while-revalidate, background updates |
| **Campaign polling** | TanStack Query `refetchInterval: 3000` (conditional) | Poll every 3s while `status === "sending"`, stop when `"completed"` |
| **Copilot conversation** | React `useState` in `CopilotProvider` context | Session-only, not persisted — simple state for chat messages array |
| **Segment builder rules** | React `useState` (local) | Rules array is component-local, submitted to API on save |
| **Campaign wizard steps** | React `useState` (local) | Step index + form data is component-local |
| **UI state** (sidebar open, copilot visible) | React `useState` in context | Global UI toggles |

### 9.4 API Layer (`lib/api.ts`)

A typed fetch wrapper that:

- Reads `NEXT_PUBLIC_API_URL` from environment
- Sets `Content-Type: application/json`
- Handles error responses (throws typed errors)
- Provides typed methods: `api.get<T>(path)`, `api.post<T>(path, body)`, `api.put<T>(path, body)`, `api.delete(path)`
- Converts snake_case API responses to camelCase for frontend consumption

### 9.5 Hooks Structure

| Hook | Query Key | Endpoints Used | Features |
|---|---|---|---|
| `useCustomers` | `["customers", page, search, sort]` | `GET /api/customers` | Pagination, search debounce, sort |
| `useCustomer` | `["customer", id]` | `GET /api/customers/:id` | Detail view with orders + comms |
| `useSegments` | `["segments"]` | `GET /api/segments` | List all segments |
| `useSegmentPreview` | `["segment-preview", rules]` | `POST /api/segments/preview` | Live audience count, debounced |
| `useCreateSegment` | mutation | `POST /api/segments` | Invalidates `["segments"]` on success |
| `useCampaigns` | `["campaigns", page]` | `GET /api/campaigns` | Paginated list |
| `useCampaign` | `["campaign", id]` | `GET /api/campaigns/:id` | Detail + analytics, conditional polling |
| `useCreateCampaign` | mutation | `POST /api/campaigns` | Invalidates `["campaigns"]` |
| `useDashboard` | `["dashboard"]` | `GET /api/analytics/dashboard` | Dashboard stats + AI insight |
| `useCopilot` | N/A (local state) | `POST /api/copilot/chat` | Chat messages, loading state, actions |

### 9.6 Types Structure

| File | Types Exported |
|---|---|
| `types/customer.ts` | `Customer`, `CustomerDetail`, `Order`, `OrderItem`, `CustomerCommunication` |
| `types/segment.ts` | `Segment`, `SegmentRules`, `SegmentCondition`, `SegmentPreview`, `Operator`, `SegmentField` |
| `types/campaign.ts` | `Campaign`, `CampaignDetail`, `CommunicationLog`, `DeliveryFunnel`, `CampaignStatus`, `Channel` |
| `types/copilot.ts` | `CopilotMessage`, `CopilotResponse`, `CopilotAction`, `ActionType` |
| `types/analytics.ts` | `DashboardStats`, `ChurnDistribution`, `CampaignMetrics` |

---

## 10. UI Design System

### 10.1 Design Inspiration

| Source | What We Borrow |
|---|---|
| **Linear** | Dark-first palette, glass card borders, subtle glow effects, sharp typography, crisp sidebar |
| **Vercel** | Clean data tables, stat cards with trends, monochromatic with accent pops, smooth transitions |
| **Notion** | Content-first layout, generous whitespace, sidebar navigation hierarchy |
| **HubSpot** | CRM-specific patterns: contact cards, pipeline views, campaign wizards, delivery funnels |

### 10.2 Color System

**Foundation (Dark Mode — default and only mode):**

| Token | HSL | Hex | Usage |
|---|---|---|---|
| `--background` | `240 10% 4%` | `#0a0a0f` | Page background |
| `--foreground` | `240 10% 96%` | `#f0f0f5` | Primary text |
| `--card` | `240 10% 7%` | `#12121a` | Card backgrounds |
| `--card-foreground` | `240 10% 96%` | `#f0f0f5` | Card text |
| `--muted` | `240 10% 15%` | `#1a1a2e` | Muted backgrounds, borders |
| `--muted-foreground` | `240 10% 55%` | `#7a7a9a` | Secondary text |
| `--border` | `240 10% 15%` | `#1e1e36` | Borders, dividers |
| `--primary` | `255 72% 64%` | `#6c5ce7` | Primary actions, active states |
| `--primary-foreground` | `0 0% 100%` | `#ffffff` | Text on primary |
| `--accent` | `175 100% 40%` | `#00cec9` | Secondary accent (teal) |

**Semantic Colors:**

| Token | Hex | Usage |
|---|---|---|
| `brand-success` | `#00b894` | Delivered, completed, healthy |
| `brand-warning` | `#fdcb6e` | Pending, medium risk |
| `brand-danger` | `#ff7675` | Failed, high churn risk |
| `brand-purple` | `#6c5ce7` | Primary brand, active nav |
| `brand-teal` | `#00cec9` | AI features, copilot accent |

**Channel Colors:**

| Channel | Color | Usage |
|---|---|---|
| WhatsApp | `#25D366` | Channel badge, picker |
| SMS | `#3B82F6` | Channel badge, picker |
| Email | `#F59E0B` | Channel badge, picker |
| RCS | `#8B5CF6` | Channel badge, picker |

### 10.3 Typography

| Element | Font | Weight | Size | Line Height |
|---|---|---|---|---|
| **Page title** | Inter | 700 (Bold) | `2rem` (32px) | 1.2 |
| **Section heading** | Inter | 600 (Semibold) | `1.25rem` (20px) | 1.3 |
| **Card title** | Inter | 600 (Semibold) | `1rem` (16px) | 1.4 |
| **Body text** | Inter | 400 (Regular) | `0.875rem` (14px) | 1.5 |
| **Small / caption** | Inter | 400 (Regular) | `0.75rem` (12px) | 1.5 |
| **Stat number** | Inter | 700 (Bold) | `1.5rem` (24px) | 1.2 |
| **Code / mono** | JetBrains Mono | 400 | `0.8125rem` (13px) | 1.5 |

### 10.4 Spacing Scale

Follow a 4px base grid: `4, 8, 12, 16, 20, 24, 32, 40, 48, 64`

| Token | Value | Usage |
|---|---|---|
| `space-1` | `0.25rem` (4px) | Tight gaps between inline elements |
| `space-2` | `0.5rem` (8px) | Inside badges, between icon and text |
| `space-3` | `0.75rem` (12px) | Card padding (compact) |
| `space-4` | `1rem` (16px) | Standard card padding, form field gap |
| `space-6` | `1.5rem` (24px) | Section gaps, card margins |
| `space-8` | `2rem` (32px) | Page section separation |

### 10.5 Card Design

All cards use the shadcn `<Card>` primitive with these overrides:

| Property | Value |
|---|---|
| Background | `hsl(var(--card))` with `backdrop-filter: blur(12px)` |
| Border | `1px solid hsl(var(--border))` |
| Border Radius | `0.625rem` (10px) |
| Shadow | `0 1px 3px rgba(0,0,0,0.3)` |
| Hover (interactive) | Border brightens to `hsl(var(--border) / 0.3)`, subtle `box-shadow: 0 0 20px rgba(108,92,231,0.1)` |
| Transition | `all 200ms ease` |

### 10.6 Table Design

Data tables use shadcn `<Table>` with:

| Property | Value |
|---|---|
| Header bg | `hsl(var(--muted))` |
| Header text | `hsl(var(--muted-foreground))`, font-weight 500, uppercase, letter-spacing 0.05em, font-size 0.75rem |
| Row bg | Transparent |
| Row hover | `hsl(var(--muted) / 0.5)` |
| Row border | `1px solid hsl(var(--border))` bottom |
| Cell padding | `0.75rem 1rem` |

### 10.7 Chart Design (Recharts)

| Property | Value |
|---|---|
| Funnel bars | Gradient from `brand-purple` to `brand-teal` |
| Grid lines | `hsl(var(--border))` |
| Axis text | `hsl(var(--muted-foreground))`, 12px |
| Tooltip | Dark glass card, no border radius, white text |
| Bar corner radius | `4px` |

### 10.8 Copilot Interface

| Element | Design |
|---|---|
| **Container** | shadcn `<Sheet>` sliding from right, width `400px`, glass background |
| **Header** | `🤖 Reach Copilot` + close button, border-bottom |
| **User message** | Right-aligned, `brand-purple` bg, white text, rounded `12px 12px 4px 12px` |
| **Assistant message** | Left-aligned, `hsl(var(--muted))` bg, foreground text, rounded `12px 12px 12px 4px` |
| **Action card** | Inside assistant message, distinct card with icon + data + action button |
| **Suggestion chips** | Horizontal scroll, `hsl(var(--muted))` bg, `brand-teal` border on hover |
| **Input** | Full-width textarea, `hsl(var(--card))` bg, `brand-purple` ring on focus |
| **Loading** | Three animated dots pulse animation |

---

## 11. Analytics Design

### 11.1 Metrics Definitions

| Metric | Formula | Scope |
|---|---|---|
| **Delivery Rate** | `total_delivered / total_sent × 100` | Campaign-level |
| **Failure Rate** | `total_failed / total_sent × 100` | Campaign-level |
| **Open Rate** | `total_opened / total_delivered × 100` | Campaign-level |
| **Read Rate** | `total_read / total_opened × 100` | Campaign-level |
| **Click Rate** | `total_clicked / total_read × 100` | Campaign-level |
| **Click-through Rate (CTR)** | `total_clicked / total_sent × 100` | Campaign-level (funnel from top) |

### 11.2 Analytics Data Flow

```
┌──────────────────────────────────────────────────────────────────────┐
│                        DATA FLOW                                     │
│                                                                      │
│  Channel Service                                                     │
│       │                                                              │
│       │ POST /api/receipts (per-message callbacks)                   │
│       ▼                                                              │
│  receipt_service.py                                                  │
│       │                                                              │
│       ├── 1. Validate receipt (idempotent, forward-only)             │
│       ├── 2. UPDATE communication_logs SET status, timestamp         │
│       ├── 3. UPDATE campaigns SET total_{status} += 1                │
│       │      (atomic increment using SQLAlchemy update().values(     │
│       │       total_delivered = Campaign.total_delivered + 1))       │
│       ├── 4. Check: total_delivered + total_failed == total_sent?    │
│       │      YES → UPDATE campaign SET status = "completed"          │
│       │            → Trigger AI summary generation (background task) │
│       └── 5. Return {acknowledged: true}                             │
│                                                                      │
│  Frontend (Campaign Detail Page)                                     │
│       │                                                              │
│       ├── TanStack Query: refetchInterval = 3000ms                   │
│       │   (while campaign.status === "sending")                      │
│       ├── GET /api/campaigns/{id} → receive updated stats            │
│       ├── Render DeliveryFunnel with new numbers                     │
│       └── When status === "completed":                               │
│           ├── Stop polling (refetchInterval = false)                 │
│           └── Show AI performance summary                            │
└──────────────────────────────────────────────────────────────────────┘
```

### 11.3 Delivery Funnel Visualization

Rendered as a horizontal bar chart using Recharts `<BarChart>` with:

| Stage | Color | Bar |
|---|---|---|
| Sent | `#6c5ce7` (brand purple) | Full width (100%) |
| Delivered | `#a29bfe` (lighter purple) | Proportional |
| Opened | `#00cec9` (teal) | Proportional |
| Read | `#00b894` (green) | Proportional |
| Clicked | `#fdcb6e` (gold) | Proportional |
| Failed | `#ff7675` (red) | Separate bar at bottom |

---

## 12. Customer Health Score

### 12.1 Score: 0-100 (higher = healthier)

### 12.2 Four Factors

| Factor | Weight | Range | Scoring Logic |
|---|---|---|---|
| **Recency (R)** | 30% | 0-100 | Based on days since last order. 0 days = 100, 30 days = 70, 60 days = 40, 90 days = 20, 120+ days = 0. Linear interpolation between breakpoints. |
| **Frequency (F)** | 25% | 0-100 | Based on order count. 1 order = 20, 3 orders = 50, 5 orders = 70, 8+ orders = 100. Linear interpolation. |
| **Monetary (M)** | 25% | 0-100 | Based on total spend relative to population. Percentile-based: top 10% = 100, top 25% = 80, top 50% = 60, bottom 50% = 30, bottom 25% = 10. |
| **Engagement (E)** | 20% | 0-100 | Based on campaign interaction history. Clicked = 100, Read = 80, Opened = 60, Delivered only = 30, Never received = 50 (neutral). Use best status from last 3 campaigns. |

### 12.3 Formula

```
health_score = round(
    R * 0.30 +
    F * 0.25 +
    M * 0.25 +
    E * 0.20
)
```

### 12.4 Recalculation Triggers

| Event | What's Recalculated |
|---|---|
| Order ingested | R, F, M scores for that customer |
| Receipt callback (opened/clicked) | E score for that customer |
| Daily cron (if implemented) | R scores for all customers (recency decays over time) |

> **Scope note:** For the demo, health scores are computed on order ingest and seed. A daily recomputation would be added in production.

---

## 13. Churn Detection

### 13.1 Risk Levels

| Level | Label | Color | Description |
|---|---|---|---|
| **Low** | `low` | `#00b894` (green) | Actively engaged, recent purchases |
| **Medium** | `medium` | `#fdcb6e` (yellow) | Some inactivity, declining engagement |
| **High** | `high` | `#ff7675` (red) | At serious risk of churning |

### 13.2 Heuristic

The churn risk is derived from a **weighted combination** of signals:

| Signal | Low Risk | Medium Risk | High Risk |
|---|---|---|---|
| **Days since last order** | < 30 days | 30-90 days | > 90 days |
| **Order frequency trend** | Increasing or stable | Slightly declining | Sharply declining or only 1 order |
| **Health Score** | ≥ 70 | 40-69 | < 40 |

### 13.3 Decision Logic

```
IF health_score >= 70 AND days_since_last_order < 30:
    churn_risk = "low"
ELIF health_score < 40 OR days_since_last_order > 90:
    churn_risk = "high"
ELSE:
    churn_risk = "medium"
```

### 13.4 When It's Computed

Churn risk is recomputed:
1. When an order is ingested (recalculates health score → derives churn)
2. During seed data generation
3. Could be a daily background job in production

---

## 14. AI Campaign Simulator

### 14.1 Purpose

Before a campaign is sent, predict its expected performance so the marketer can make informed decisions.

### 14.2 Predictions

| Metric | How It's Predicted |
|---|---|
| **Predicted Delivery Rate** | Base rate from channel probability profile (§8.4), adjusted by segment health score distribution |
| **Predicted Open Rate** | Base rate × health score modifier |
| **Predicted Click Rate** | Base rate × health score modifier × message quality factor (estimated by LLM) |

### 14.3 Methodology

**Step 1: Base rates from channel profile**

| Channel | Base Delivery | Base Open | Base Click |
|---|---|---|---|
| WhatsApp | 92% | 66% | 20% |
| SMS | 88% | 48% | 8% |
| Email | 85% | 30% | 6% |
| RCS | 80% | 48% | 14% |

**Step 2: Segment health modifier**

Compute the average `health_score` of the target segment:

| Avg Health Score | Modifier |
|---|---|
| ≥ 80 | 1.10 (boost) |
| 60-79 | 1.00 (neutral) |
| 40-59 | 0.90 |
| < 40 | 0.75 (penalize) |

**Step 3: Apply modifier**

```
predicted_delivery = min(base_delivery × modifier, 99)
predicted_open = min(base_open × modifier, 95)
predicted_click = min(base_click × modifier, 50)
```

**Step 4: Store predictions**

Predictions are stored on the `campaigns` table (`predicted_delivery_rate`, `predicted_open_rate`, `predicted_click_rate`) and returned to the frontend in the campaign creation response for the preview step.

### 14.4 Display

On the campaign preview step (Step 4), show:

```
📊 Predicted Performance
├── Delivery Rate: ~87%  (based on WhatsApp + segment health)
├── Open Rate:     ~61%
└── Click Rate:    ~18%
```

---

## 15. Seed Data Strategy

### 15.1 Volume

| Entity | Count |
|---|---|
| Customers | 2,000 |
| Orders | ~8,000 (4 per customer avg, power-law distributed) |
| Pre-built Segments | 4 |

### 15.2 Customer Generation

| Field | Strategy |
|---|---|
| **Name** | Random from curated list: 100 Indian first names × 100 last names. Examples: Ananya, Rohan, Sneha, Vikram, Priya / Sharma, Patel, Singh, Mehta, Gupta, Reddy, Kumar, Joshi, Iyer, Das |
| **Email** | `{first}.{last}{random_2digit}@{gmail.com/yahoo.com/outlook.com}` |
| **Phone** | `+91{random 10 digits starting with 7/8/9}` |
| **City** | Weighted: Mumbai 20%, Delhi 18%, Bangalore 15%, Pune 12%, Chennai 10%, Hyderabad 10%, Kolkata 8%, Jaipur 7% |

### 15.3 Order Generation

| Rule | Distribution |
|---|---|
| **Orders per customer** | Power-law: 60% have 1-3, 25% have 4-7, 10% have 8-12, 5% have 13-20 |
| **Order dates** | Random within last 365 days, weighted 60% toward last 180 days |
| **Items per order** | 1-4 items randomly selected from product catalog |
| **Product catalog** | 15 beauty/skincare products with realistic prices |

**Product Catalog:**

| Product | Price Range (₹) |
|---|---|
| Vitamin C Serum | 1,200-1,800 |
| Hydrating Moisturizer | 800-1,400 |
| Sunscreen SPF 50 | 600-1,000 |
| Hydrating Toner | 500-800 |
| Sheet Mask (Pack of 5) | 400-600 |
| Lip Balm | 200-400 |
| Night Cream | 1,000-1,600 |
| Face Wash | 400-700 |
| Eye Cream | 900-1,500 |
| Body Lotion | 500-900 |
| Hair Serum | 800-1,200 |
| Retinol Cream | 1,500-2,500 |
| Clay Mask | 600-1,000 |
| Micellar Water | 400-700 |
| Perfume (50ml) | 2,000-3,500 |

### 15.4 Post-Seed Computation

After inserting customers and orders:

1. Recompute all customer aggregates (`total_spend`, `order_count`, `last_order_date`, `avg_order_value`)
2. Compute `health_score` and `churn_risk` for all customers
3. Create 4 pre-built segments:

| Segment | Rules | Expected Audience |
|---|---|---|
| 🏆 High-Value Customers | `total_spend >= 8000` | ~300-400 |
| 😴 Churning (60+ days) | `last_order_date not_within_days 60` | ~400-500 |
| 🆕 New Customers | `created_at within_days 30` | ~150-200 |
| 🏙️ Mumbai Shoppers | `city eq Mumbai` | ~350-450 |

### 15.5 Seed Endpoint Behavior

- `POST /api/seed` is **idempotent** — it clears all existing data before seeding
- Use SQLAlchemy `bulk_insert_mappings` for performance (target: < 5 seconds for 10K rows)
- Return timing info: `{"timeElapsed": "3.8s"}`

---

## 16. Deployment Architecture

### 16.1 Vercel (Frontend)

| Setting | Value |
|---|---|
| **Framework** | Next.js 15 (auto-detected) |
| **Build Command** | `next build` (auto) |
| **Output Directory** | `.next` (auto) |
| **Node Version** | 20.x |
| **Root Directory** | `/` (repo root) |
| **Environment Variables** | `NEXT_PUBLIC_API_URL=https://reach-api.onrender.com` |

**Deploy flow:** Push to `main` → Vercel auto-builds → deploys to global CDN

### 16.2 Render (CRM Backend)

| Setting | Value |
|---|---|
| **Service Type** | Web Service |
| **Runtime** | Docker (custom `Dockerfile`) |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| **Health Check Path** | `/api/health` |
| **Auto-Deploy** | On push to `main` |

**Dockerfile outline:**
```
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 16.3 Render (Channel Service)

| Setting | Value |
|---|---|
| **Service Type** | Web Service (separate from CRM) |
| **Start Command** | `uvicorn channel_service.main:app --host 0.0.0.0 --port $PORT` |
| **Health Check Path** | `/health` |

### 16.4 Neon (Database)

| Setting | Value |
|---|---|
| **Project** | `reach-crm` |
| **Branch** | `main` (production) |
| **Compute** | Autoscaling (0.25-2 CU on free tier) |
| **Connection** | Pooled connection string (for serverless) |
| **Region** | US East (or closest to Render region) |

### 16.5 Environment Variables

**CRM Backend (Render):**

| Variable | Value |
|---|---|
| `DATABASE_URL` | `postgresql+asyncpg://user:pass@ep-xxx.us-east-2.aws.neon.tech/reach?sslmode=require` |
| `GROQ_API_KEY` | `gsk_...` |
| `CHANNEL_SERVICE_URL` | `https://reach-channel.onrender.com` |
| `ENVIRONMENT` | `production` |
| `CORS_ORIGINS` | `https://reach-crm.vercel.app` |

**Channel Service (Render):**

| Variable | Value |
|---|---|
| `CRM_CALLBACK_URL` | `https://reach-api.onrender.com/api/receipts` |
| `ENVIRONMENT` | `production` |

**Frontend (Vercel):**

| Variable | Value |
|---|---|
| `NEXT_PUBLIC_API_URL` | `https://reach-api.onrender.com` |

### 16.6 Database Migration on Deploy

On Render, add a **pre-deploy command**: `alembic upgrade head`

This runs Alembic migrations before starting the FastAPI server, ensuring the schema is up to date on every deploy.

---

## 17. Implementation Plan

### Phase Overview

| Phase | Focus | Estimated Effort | Cumulative |
|---|---|---|---|
| **Phase 1** | Database & Models | 1.5 hours | 1.5h |
| **Phase 2** | Backend Core APIs | 2.5 hours | 4h |
| **Phase 3** | Channel Service | 1.5 hours | 5.5h |
| **Phase 4** | AI Layer | 2 hours | 7.5h |
| **Phase 5** | Frontend | 4 hours | 11.5h |
| **Phase 6** | Analytics & Polish | 1.5 hours | 13h |
| **Phase 7** | Deployment | 1 hour | 14h |
| | **Total** | | **~14 hours** |

---

### Phase 1: Database & Models (1.5 hours)

| Task | Detail | Time |
|---|---|---|
| Project scaffolding | `xeno-ai-crm-backend/`: FastAPI app structure, requirements.txt, .env.example | 15 min |
| `config.py` | Pydantic BaseSettings with all env vars | 10 min |
| `database.py` | Async engine (asyncpg), sessionmaker, `get_db` dependency | 10 min |
| `models/base.py` | DeclarativeBase with id, created_at, updated_at | 5 min |
| `models/customer.py` | Customer model with all columns + indexes | 10 min |
| `models/order.py` | Order model with FK to customer | 5 min |
| `models/segment.py` | Segment model with JSONB rules column | 5 min |
| `models/campaign.py` | Campaign model with all stat counters | 10 min |
| `models/communication_log.py` | CommunicationLog with unique constraint | 10 min |
| Alembic setup | `alembic init`, configure `env.py`, generate initial migration | 10 min |
| Local DB test | Run migration against local/Neon PG, verify schema | 10 min |

**Deliverable:** All tables created and migrated. Models importable.

---

### Phase 2: Backend Core APIs (2.5 hours)

| Task | Detail | Time |
|---|---|---|
| `schemas/` | All Pydantic models (customer, order, segment, campaign, receipt, common) | 20 min |
| `services/customer_service.py` | List (paginated, search, sort), get by ID, aggregate recomputation | 20 min |
| `services/order_service.py` | Create order, trigger aggregate + health score recomputation | 15 min |
| `services/segment_service.py` | Rule engine (JSON → SQLAlchemy filters), preview, create | 25 min |
| `services/campaign_service.py` | Create campaign, evaluate segment, create comm logs, fan-out to channel | 20 min |
| `services/receipt_service.py` | Idempotent callback handler, status advancement, stat update | 20 min |
| `services/seed_service.py` | Seed data generator (customers, orders, segments) | 15 min |
| `routers/` | All routers wired to services | 20 min |
| `main.py` | FastAPI app, CORS, lifespan events, router mounting | 10 min |
| API testing | Test all endpoints with httpie/curl/Swagger UI | 15 min |

**Deliverable:** All CRUD APIs working. Seed endpoint populates DB. Swagger UI accessible.

---

### Phase 3: Channel Service (1.5 hours)

| Task | Detail | Time |
|---|---|---|
| `channel_service/main.py` | FastAPI app with `/api/send` and `/health` | 10 min |
| `channel_service/schemas.py` | SendRequest, CallbackPayload Pydantic models | 10 min |
| `channel_service/probability.py` | Per-channel probability profiles + failure reasons | 10 min |
| `channel_service/simulator.py` | Async delivery simulation with cascading statuses | 25 min |
| `channel_service/config.py` | CRM callback URL config | 5 min |
| Retry logic | Exponential backoff on callback failures | 15 min |
| Concurrency control | asyncio.Semaphore(50) | 5 min |
| Integration test | Send campaign → verify callbacks arrive → check CRM stats update | 10 min |

**Deliverable:** Channel service running on separate port. Full callback loop working.

---

### Phase 4: AI Layer (2 hours)

| Task | Detail | Time |
|---|---|---|
| `ai/groq_client.py` | httpx-based Groq API client with retry logic | 15 min |
| `ai/prompts.py` | All system prompts (copilot, segmentation, message draft, analytics) | 15 min |
| `ai/tools.py` | Tool definitions in Groq-compatible format | 15 min |
| `ai/segmentation_agent.py` | NL → segment rules with validation | 15 min |
| `ai/campaign_agent.py` | Message drafting + channel recommendation | 15 min |
| `ai/analytics_agent.py` | Campaign performance summarization | 10 min |
| `ai/recommendation_agent.py` | Proactive insights for dashboard | 10 min |
| `ai/copilot_service.py` | Master orchestrator: intent → tool calls → response | 20 min |
| `routers/copilot.py` | `/api/copilot/chat` endpoint | 5 min |
| End-to-end test | Chat with copilot → create segment → draft campaign via NL | 10 min |

**Deliverable:** Copilot fully functional via API. Tool calling working end-to-end.

---

### Phase 5: Frontend (4 hours)

| Task | Detail | Time |
|---|---|---|
| Project scaffolding | `create-next-app`, Tailwind, shadcn/ui init, install deps | 15 min |
| `globals.css` | Dark theme CSS variables | 10 min |
| `tailwind.config.ts` | Custom theme extension | 10 min |
| `lib/api.ts` | Typed API client | 10 min |
| `types/` | All TypeScript interfaces | 10 min |
| `providers/` | QueryProvider, ThemeProvider | 5 min |
| Layout: `app/layout.tsx` + Sidebar + AppShell | Root layout with sidebar navigation | 20 min |
| Dashboard page | Stat cards, AI insight, recent campaigns, quick actions | 25 min |
| Customers page | Data table with search, sort, pagination | 25 min |
| Customer detail page | Profile, order history, communication history | 15 min |
| Segments page | Segment list | 10 min |
| Segment builder page | Rule builder + AI input + live preview | 25 min |
| Campaigns page | Campaign list with status badges | 15 min |
| Campaign wizard | 4-step wizard (audience, channel, compose, preview) | 30 min |
| Campaign detail page | Delivery funnel + stats + recipient table + AI summary | 20 min |
| Copilot sidebar | Chat UI, action cards, suggestion chips | 25 min |
| Hooks | All TanStack Query hooks | 15 min |
| Polish | Animations, loading states, empty states, error states | 15 min |

**Deliverable:** Full frontend with all pages, copilot, and live data from backend.

---

### Phase 6: Analytics & Polish (1.5 hours)

| Task | Detail | Time |
|---|---|---|
| `services/analytics_service.py` | Dashboard stats query | 10 min |
| Health score computation | Implement formula in customer_service | 15 min |
| Churn detection | Implement heuristic | 10 min |
| Campaign predictions | Pre-send prediction logic | 15 min |
| AI performance summary | Auto-generate on campaign completion | 10 min |
| Delivery funnel chart | Recharts horizontal bar implementation | 10 min |
| Campaign polling | TanStack Query refetchInterval while sending | 10 min |
| Final integration test | End-to-end: seed → segment → campaign → delivery → analytics | 10 min |

**Deliverable:** Full analytics pipeline working. Health scores and churn computed. Campaign predictions shown.

---

### Phase 7: Deployment (1 hour)

| Task | Detail | Time |
|---|---|---|
| Neon setup | Create project, get connection string | 5 min |
| Render (CRM Backend) | Create service, set env vars, deploy, run migration | 15 min |
| Render (Channel Service) | Create service, set env vars, deploy | 10 min |
| Vercel (Frontend) | Import repo, set env vars, deploy | 10 min |
| CORS configuration | Set allowed origins in CRM backend | 5 min |
| Seed production data | `POST /api/seed` on deployed backend | 5 min |
| Smoke test | Full walkthrough on production: dashboard → copilot → campaign → analytics | 10 min |

**Deliverable:** Live, deployed product accessible via public URL.

---

### Dependency Graph

```mermaid
graph TD
    P1["Phase 1: Database & Models"]
    P2["Phase 2: Backend Core APIs"]
    P3["Phase 3: Channel Service"]
    P4["Phase 4: AI Layer"]
    P5["Phase 5: Frontend"]
    P6["Phase 6: Analytics & Polish"]
    P7["Phase 7: Deployment"]

    P1 --> P2
    P2 --> P3
    P2 --> P4
    P3 --> P6
    P4 --> P6
    P2 --> P5
    P4 --> P5
    P5 --> P6
    P6 --> P7
```

> **Critical path:** P1 → P2 → P4 → P5 → P6 → P7 (12.5 hours). P3 (Channel Service) can be built in parallel with P4 after P2 is complete.

---

*This TDD is designed as a complete engineering blueprint. A senior engineer should be able to implement the entire system from this document without ambiguity. Every design decision traces back to the approved PRD.*
