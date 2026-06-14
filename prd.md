# PRD: **Reach** — The AI Copilot CRM for D2C Brands

> *"Don't just send campaigns. Have a conversation with your data, and let AI do the heavy lifting."*

---

## 1. Executive Summary

**Reach** is an AI-native Mini CRM that helps Direct-to-Consumer (D2C) brands intelligently reach their shoppers. Rather than building a traditional dashboard with AI bolted on, Reach takes an **AI-copilot-first** approach: every core workflow — audience discovery, message crafting, channel selection, and performance analysis — is powered by an AI copilot that acts as the marketer's strategic partner.

The product ships as **two decoupled services**:

| Service | Role |
|---|---|
| **Reach CRM** | Full-stack app: data ingestion, segmentation, campaign orchestration, analytics, AI copilot |
| **Channel Simulator** | Standalone service simulating message delivery lifecycle (sent → delivered → opened → clicked → failed) via async callbacks |

**Point of View (the bold bet):** Instead of choosing between a "classic dashboard with AI assist" and a "pure chat agent," Reach combines both into a **dual-mode interface** — a polished visual dashboard for power users who want control, *plus* a persistent AI copilot sidebar that understands the full context of the CRM and can execute actions on the marketer's behalf. The copilot doesn't replace the UI; it accelerates it. Think GitHub Copilot, but for marketing.

**Buildable in 1 day?** Yes. The scope is deliberately narrow but deep:
- One brand, pre-seeded realistic data (~2,000 customers, ~8,000 orders)
- Four channels (WhatsApp, SMS, Email, RCS) — all simulated
- A focused feature set executed with high craft, not a sprawling feature list executed shallowly

---

## 2. Product Vision

### The Insight

Most CRM tools force marketers into a rigid workflow: build a segment → write a message → pick a channel → send → check stats. Every step is manual. The marketer is the glue between disconnected screens.

### The Vision

Reach reimagines this workflow around **intent, not steps**. A marketer should be able to say:

> *"I want to re-engage customers who bought coffee beans in the last 3 months but haven't ordered in 30 days. Send them a WhatsApp message with a 15% discount."*

…and have the system **understand the intent, build the segment, draft the message, preview the audience, and execute the campaign** — all while keeping the marketer in the loop at every decision point.

### Design Principles

| Principle | What It Means |
|---|---|
| **Intent over interface** | The copilot translates natural language intent into CRM actions |
| **Transparent AI** | Every AI decision is explainable — show the segment query, the audience count, the message draft |
| **Marketer stays in control** | AI proposes, the marketer disposes. No campaign sends without explicit confirmation |
| **Async-first delivery** | The communication lifecycle is modeled realistically with callbacks, not synchronous fire-and-forget |
| **Ship quality over quantity** | Fewer features, higher craft. Every screen should feel polished |

---

## 3. Problem Statement

### For the Marketer (the user)

D2C brand marketers juggle customer data, audience segmentation, and multi-channel communications daily. Current tools either:
1. **Require too much manual work** — building segments with complex query builders, writing messages from scratch, manually analyzing performance across channels.
2. **Bolt AI on as an afterthought** — a "Generate with AI" button in the message composer, disconnected from the customer data and campaign context.

### For this Assignment (the meta-problem)

The assignment evaluates **product thinking** as much as engineering. The danger is building a generic CRUD app with a chat widget. The opportunity is building something with a genuine **point of view** about how AI changes the CRM workflow.

### What Reach Solves

| Pain Point | Reach's Answer |
|---|---|
| "I don't know who to target" | AI analyzes purchase data and surfaces high-value segments proactively |
| "I spend 30 min writing messages" | AI drafts channel-appropriate messages using customer context |
| "I don't know which channel to use" | AI recommends the best channel based on audience characteristics |
| "I can't tell what worked" | Real-time delivery analytics with AI-generated performance summaries |
| "I need to build segments with complex filters" | Natural-language segmentation: *"customers who spent over ₹5000 last month"* |

---

## 4. Success Metrics

> These are the metrics that would matter if Reach were a real product. For the assignment, they serve as design guardrails.

### North Star Metric
**Campaigns sent per marketer per day** — measures how much the AI reduces friction.

### Supporting Metrics

| Category | Metric | Target (conceptual) |
|---|---|---|
| **Activation** | Time from login to first campaign sent | < 5 minutes |
| **Efficiency** | Segments created via copilot vs. manual filter | > 60% copilot |
| **Delivery** | Message delivery success rate (simulated) | ~85–92% |
| **Engagement** | Campaign analytics viewed within 1 hour of send | > 80% |
| **AI Adoption** | Copilot interactions per session | > 3 |

---

## 5. User Personas

### Primary: **Priya — The Brand Marketer**

| Attribute | Detail |
|---|---|
| **Role** | Marketing Manager at a D2C beauty brand |
| **Experience** | 3 years in digital marketing, comfortable with CRMs |
| **Goals** | Run weekly campaigns, grow repeat purchase rate, reduce churn |
| **Frustrations** | Spends too long building segments, never sure which channel works best |
| **AI Comfort** | Uses ChatGPT daily, wants AI in her tools but doesn't trust "black box" automation |
| **Key Quote** | *"I want AI to do the grunt work, but I want to approve everything before it goes out."* |

### Secondary: **Arjun — The Founder-Marketer**

| Attribute | Detail |
|---|---|
| **Role** | Founder of a small D2C coffee brand, wears all hats |
| **Experience** | Technical but not a marketer by training |
| **Goals** | Send relevant messages without learning complex CRM tools |
| **Frustrations** | Doesn't know marketing best practices, overwhelmed by dashboards |
| **AI Comfort** | High — wants AI to just handle it |
| **Key Quote** | *"Just tell me who to talk to and what to say. I'll hit send."* |

---

## 6. User Stories

### Data Ingestion
| ID | Story | Priority |
|---|---|---|
| US-1 | As a marketer, I want customer and order data pre-loaded so I can start using the CRM immediately | P0 |
| US-2 | As a marketer, I want to browse my customer list with search and filters so I can understand my audience | P0 |

### Segmentation
| ID | Story | Priority |
|---|---|---|
| US-3 | As a marketer, I want to create audience segments using visual filters (spend, recency, frequency, location) so I can target specific groups | P0 |
| US-4 | As a marketer, I want to describe a segment in natural language and have AI build it for me so I save time | P0 |
| US-5 | As a marketer, I want to see the audience count update in real-time as I adjust segment criteria so I know my reach | P1 |

### Campaigns
| ID | Story | Priority |
|---|---|---|
| US-6 | As a marketer, I want to create a campaign by selecting a segment, channel, and message so I can reach my audience | P0 |
| US-7 | As a marketer, I want AI to draft a personalized message based on my segment and campaign goal so I don't start from scratch | P0 |
| US-8 | As a marketer, I want to preview the campaign (audience size, message, channel) before confirming send | P0 |
| US-9 | As a marketer, I want to select from WhatsApp, SMS, Email, and RCS as delivery channels | P0 |

### Communication Tracking
| ID | Story | Priority |
|---|---|---|
| US-10 | As a marketer, I want to see real-time delivery status of each campaign (sent, delivered, failed, opened, read, clicked) | P0 |
| US-11 | As a marketer, I want to see campaign-level analytics (delivery rate, open rate, click rate) | P0 |
| US-12 | As a marketer, I want AI to summarize campaign performance in plain English | P1 |

### AI Copilot
| ID | Story | Priority |
|---|---|---|
| US-13 | As a marketer, I want a persistent AI copilot I can chat with about my data, segments, and campaigns | P0 |
| US-14 | As a marketer, I want the copilot to suggest audience segments I should target based on my data | P1 |
| US-15 | As a marketer, I want the copilot to execute CRM actions (create segment, draft campaign) from our conversation | P0 |

---

## 7. User Journey

### Primary Flow: "Natural Language Campaign"

```mermaid
journey
    title Priya creates a re-engagement campaign
    section Discovery
      Opens Reach dashboard: 5: Priya
      Sees overview of customers & recent campaigns: 4: Priya
    section Copilot Interaction
      Opens copilot sidebar: 5: Priya
      Types "Show me customers who bought in Q1 but not since April": 5: Priya
      Copilot builds segment, shows count (347 customers): 5: Priya, AI
    section Campaign Creation
      Copilot suggests "Send a WhatsApp win-back message": 4: AI
      Priya says "Yes, with a 15% discount code": 5: Priya
      Copilot drafts message, shows preview: 5: AI
      Priya edits message slightly, confirms: 5: Priya
    section Execution
      Campaign sends to Channel Simulator: 3: System
      Delivery callbacks arrive over 10-30 seconds: 3: System
    section Analysis
      Priya opens campaign detail page: 5: Priya
      Sees real-time delivery funnel updating: 5: Priya
      Copilot says "87% delivered, 42% opened – strong for WhatsApp": 5: AI
```

### Alternative Flow: "Manual Dashboard"

1. Marketer navigates to **Segments** → clicks **New Segment**
2. Uses visual filter builder (attribute + operator + value)
3. Saves segment → navigates to **Campaigns** → clicks **New Campaign**
4. Selects segment, channel, writes/generates message
5. Previews and sends
6. Views analytics on campaign detail page

> Both flows are first-class. The copilot doesn't replace the dashboard — it's an accelerator.

---

## 8. Core Features

### 8.1 Dashboard (Home)

| Feature | Detail |
|---|---|
| **Customer Overview** | Total customers, total orders, avg. order value, active vs. churning |
| **Recent Campaigns** | Last 5 campaigns with status badges (Sent, Delivering, Completed) |
| **Quick Actions** | "New Campaign", "New Segment", "Open Copilot" |
| **AI Insight Card** | One proactive insight (e.g., "23% of your customers haven't ordered in 60+ days — consider a win-back campaign") |

### 8.2 Customers

| Feature | Detail |
|---|---|
| **Customer Table** | Paginated, searchable, sortable table of all customers |
| **Columns** | Name, Email, Phone, Total Spend, Order Count, Last Order Date, City |
| **Customer Detail** | Click-through to individual customer profile with order history |

### 8.3 Segments

| Feature | Detail |
|---|---|
| **Segment List** | All saved segments with audience count and creation date |
| **Segment Builder** | Visual rule builder: attribute → operator → value, with AND/OR logic |
| **AI Segment Creation** | Natural language input → AI generates filter rules → marketer reviews & saves |
| **Live Count** | Real-time audience count as rules change |

### 8.4 Campaigns

| Feature | Detail |
|---|---|
| **Campaign List** | All campaigns with status, channel, segment, sent date, key stats |
| **Campaign Creator** | Step flow: Select Segment → Select Channel → Compose Message → Preview → Send |
| **AI Message Drafting** | Given segment + channel + optional goal, AI drafts a personalized message template |
| **Campaign Detail** | Delivery funnel (Sent → Delivered → Opened → Read → Clicked → Failed), per-recipient status table |

### 8.5 Analytics

| Feature | Detail |
|---|---|
| **Campaign Performance** | Delivery funnel visualization, per-channel breakdown |
| **AI Summary** | Natural language summary of campaign performance |

---

## 9. AI-Native Features (Deep Dive)

### 9.1 Architecture: The Copilot as an Action Layer

The AI copilot is not a standalone chatbot. It is wired into the CRM's data and action layer:

```
┌─────────────────────────────────────────────┐
│                 FRONTEND                     │
│  ┌──────────────────┐  ┌──────────────────┐ │
│  │  Dashboard UI     │  │  Copilot Sidebar │ │
│  │  (visual tools)   │  │  (chat + actions)│ │
│  └────────┬─────────┘  └────────┬─────────┘ │
│           │                      │           │
│           ▼                      ▼           │
│  ┌──────────────────────────────────────┐   │
│  │         Same API Layer               │   │
│  └──────────────────┬───────────────────┘   │
└─────────────────────┼───────────────────────┘
                      ▼
┌─────────────────────────────────────────────┐
│              BACKEND                         │
│  ┌────────────┐  ┌────────────────────────┐ │
│  │ CRM APIs   │  │ AI Copilot Service     │ │
│  │ (CRUD,     │  │ ┌────────────────────┐ │ │
│  │  segment,  │  │ │ LLM (Llama 3.3    │ │ │
│  │  campaign) │  │ ├────────────────────┤ │ │
│  │            │  │ │ Tool/Function Layer│ │ │
│  │            │  │ │ - query_customers  │ │ │
│  │            │  │ │ - create_segment   │ │ │
│  │            │  │ │ - draft_message    │ │ │
│  │            │  │ │ - create_campaign  │ │ │
│  │            │  │ │ - get_analytics    │ │ │
│  │            │  │ └────────────────────┘ │ │
│  └────────────┘  └────────────────────────┘ │
└─────────────────────────────────────────────┘
```

### 9.2 Copilot Capabilities

| Capability | Implementation | Example |
|---|---|---|
| **Natural Language Segmentation** | LLM translates NL to segment filter JSON, which the segment engine evaluates | *"Customers in Mumbai who spent over ₹3000"* → `{rules: [{field: "city", op: "eq", value: "Mumbai"}, {field: "totalSpend", op: "gte", value: 3000}], logic: "AND"}` |
| **Message Drafting** | LLM generates channel-appropriate copy given segment context, brand tone, and campaign goal | WhatsApp: short, emoji-rich. Email: subject line + body. SMS: 160 chars. RCS: rich card. |
| **Campaign Creation from Chat** | LLM uses function calling to chain: create_segment → draft_message → create_campaign | *"Send a Diwali offer to my top spenders on WhatsApp"* |
| **Performance Summarization** | LLM receives campaign stats, generates natural language insight | *"Your campaign reached 347 customers. 87% delivery rate, 42% opened — above average for WhatsApp."* |
| **Proactive Suggestions** | On dashboard load, backend runs simple heuristics (e.g., churn detection) and passes to LLM for framing | *"23% of customers haven't ordered in 60+ days. Want me to create a win-back campaign?"* |

### 9.3 Function Calling Schema

The copilot uses **Groq-compatible tool calling** (OpenAI-compatible API format). The LLM has access to these tools:

```json
[
  {
    "name": "query_customers",
    "description": "Query customers by filters. Returns count and sample.",
    "parameters": {
      "rules": [{"field": "string", "operator": "string", "value": "any"}],
      "logic": "AND | OR"
    }
  },
  {
    "name": "create_segment",
    "description": "Save a segment with given rules and name.",
    "parameters": {
      "name": "string",
      "rules": [{"field": "string", "operator": "string", "value": "any"}],
      "logic": "AND | OR"
    }
  },
  {
    "name": "draft_message",
    "description": "Draft a marketing message for a channel and goal.",
    "parameters": {
      "channel": "whatsapp | sms | email | rcs",
      "goal": "string",
      "segment_context": "string"
    }
  },
  {
    "name": "create_campaign",
    "description": "Create and optionally send a campaign.",
    "parameters": {
      "segment_id": "string",
      "channel": "string",
      "message": "string",
      "subject": "string (email only)",
      "send_immediately": "boolean"
    }
  },
  {
    "name": "get_campaign_stats",
    "description": "Get delivery stats for a campaign.",
    "parameters": {
      "campaign_id": "string"
    }
  }
]
```

---

## 10. Screen-by-Screen Breakdown

### Screen 1: Dashboard (`/`)

```
┌──────────────────────────────────────────────────────────────────────┐
│  REACH                              [Customers] [Segments] [Campaigns]│
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐               │
│  │ 2,147    │ │ 8,392    │ │ ₹2,340   │ │ 12       │               │
│  │Customers │ │ Orders   │ │ Avg AOV  │ │Campaigns │               │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘               │
│                                                                      │
│  ┌─────────────────────────────┐  ┌──────────────────────────────┐  │
│  │ 💡 AI Insight               │  │ Recent Campaigns             │  │
│  │                             │  │                              │  │
│  │ 23% of customers haven't   │  │ Summer Sale - WhatsApp  ✅  │  │
│  │ ordered in 60+ days.        │  │ New Arrivals - Email    ✅  │  │
│  │ [Create Win-back Campaign]  │  │ Flash Deal - SMS       🔄  │  │
│  └─────────────────────────────┘  └──────────────────────────────┘  │
│                                                                      │
│  ┌─── Quick Actions ─────────────────────────────────────────────┐  │
│  │  [+ New Campaign]    [+ New Segment]    [💬 Open Copilot]    │  │
│  └───────────────────────────────────────────────────────────────┘  │
│                                                                      │
├──────────────────────────────────────────────────────────────────────┤
│  🤖 Copilot                                              [_] [×]   │
│  ─────────────────────────────────────────────────────────────       │
│  Hi Priya! You have 2,147 customers. Your last campaign had        │
│  an 87% delivery rate. What would you like to do today?             │
│                                                                      │
│  [Type a message...]                                      [Send]    │
└──────────────────────────────────────────────────────────────────────┘
```

**Components:**
- Stat cards (Customers, Orders, Avg AOV, Campaigns sent)
- AI Insight card (proactive suggestion from copilot service)
- Recent Campaigns list (last 5, with status badges)
- Quick Action buttons
- Copilot sidebar (collapsible, persistent across pages)

---

### Screen 2: Customers (`/customers`)

```
┌──────────────────────────────────────────────────────────────────────┐
│  Customers                                    [Search 🔍] [Filter]  │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌────┬──────────────┬─────────────────┬────────┬────────┬────────┐ │
│  │ #  │ Name         │ Email           │ Spend  │ Orders │ Last   │ │
│  ├────┼──────────────┼─────────────────┼────────┼────────┼────────┤ │
│  │ 1  │ Ananya Sharma│ ananya@mail.com │ ₹12,400│   6    │ May 22 │ │
│  │ 2  │ Rohan Mehta  │ rohan@mail.com  │ ₹8,200 │   4    │ Apr 15 │ │
│  │ 3  │ Sneha Patel  │ sneha@mail.com  │ ₹3,100 │   2    │ Jun 01 │ │
│  │... │ ...          │ ...             │ ...    │  ...   │ ...    │ │
│  └────┴──────────────┴─────────────────┴────────┴────────┴────────┘ │
│                                                                      │
│  Showing 1-20 of 2,147              [◀ Prev] [1] [2] ... [Next ▶]  │
└──────────────────────────────────────────────────────────────────────┘
```

**Components:**
- Paginated data table (20 per page)
- Search bar (searches name, email)
- Sort by any column (click header)
- Click row → Customer Detail modal/panel

---

### Screen 3: Customer Detail (Modal/Panel from `/customers`)

```
┌──────────────────────────────────────────────────────────────────────┐
│  ← Back                                                              │
│                                                                      │
│  Ananya Sharma                                                       │
│  ananya@mail.com  •  +91-98765-43210  •  Mumbai                     │
│                                                                      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                             │
│  │ ₹12,400  │ │   6      │ │ May 22   │                             │
│  │Total Spend│ │ Orders  │ │Last Order│                             │
│  └──────────┘ └──────────┘ └──────────┘                             │
│                                                                      │
│  Order History                                                       │
│  ┌─────────┬──────────────────────┬──────────┐                      │
│  │ Date    │ Items                │ Amount   │                      │
│  ├─────────┼──────────────────────┼──────────┤                      │
│  │ May 22  │ Serum x1, Toner x2  │ ₹2,800   │                      │
│  │ Apr 10  │ Moisturizer x1      │ ₹1,400   │                      │
│  │ Mar 05  │ Sunscreen x3        │ ₹3,600   │                      │
│  └─────────┴──────────────────────┴──────────┘                      │
│                                                                      │
│  Communication History                                               │
│  ┌─────────┬──────────────────────┬──────────┬──────────┐           │
│  │ Date    │ Campaign             │ Channel  │ Status   │           │
│  ├─────────┼──────────────────────┼──────────┼──────────┤           │
│  │ May 25  │ Summer Sale          │ WhatsApp │ Opened ✅│           │
│  │ Apr 12  │ New Arrivals         │ Email    │ Delivered│           │
│  └─────────┴──────────────────────┴──────────┴──────────┘           │
└──────────────────────────────────────────────────────────────────────┘
```

---

### Screen 4: Segments (`/segments`)

```
┌──────────────────────────────────────────────────────────────────────┐
│  Segments                                        [+ New Segment]     │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────────────────────────────┬──────────┬────────────┐   │
│  │ Segment Name                         │ Audience │ Created    │   │
│  ├──────────────────────────────────────┼──────────┼────────────┤   │
│  │ 🏆 High-Value Customers              │    312   │ Jun 10     │   │
│  │ 😴 Churning (no order in 60 days)    │    489   │ Jun 09     │   │
│  │ 🆕 New Customers (last 30 days)      │    156   │ Jun 08     │   │
│  │ 🏙️ Mumbai Shoppers                   │    673   │ Jun 07     │   │
│  └──────────────────────────────────────┴──────────┴────────────┘   │
└──────────────────────────────────────────────────────────────────────┘
```

---

### Screen 5: Segment Builder (`/segments/new`)

```
┌──────────────────────────────────────────────────────────────────────┐
│  Create Segment                                                      │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌─── Or describe it to AI ──────────────────────────────────────┐  │
│  │ "Customers who spent over ₹5000 and ordered in the last 90   │  │
│  │  days"                                                [✨ Go] │  │
│  └───────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  ┌─── Filter Rules ─────────────────────────────────────────────┐   │
│  │                                                               │   │
│  │  [Total Spend ▼]  [is greater than ▼]  [5000        ]  [×]  │   │
│  │                         AND                                   │   │
│  │  [Last Order  ▼]  [is within last   ▼]  [90 days     ]  [×]  │   │
│  │                                                               │   │
│  │  [+ Add Rule]                                [AND ▼ / OR ▼]  │   │
│  └───────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  ┌─── Preview ──────────────────────────────────────────────────┐   │
│  │  🎯 428 customers match this segment                         │   │
│  │                                                               │   │
│  │  Ananya Sharma  •  ₹12,400  •  Last order: May 22           │   │
│  │  Vikram Singh   •  ₹9,800   •  Last order: Jun 01           │   │
│  │  ... (showing 5 of 428)                                      │   │
│  └───────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  Segment Name: [High-Value Recent Buyers     ]                      │
│                                                                      │
│  [Cancel]                                             [Save Segment] │
└──────────────────────────────────────────────────────────────────────┘
```

**Key Interaction:**
1. Marketer types natural language → AI populates filter rules below
2. Marketer can also manually add/edit/remove rules
3. Preview updates live as rules change
4. Both paths lead to the same saved segment structure

---

### Screen 6: Campaign Creator (`/campaigns/new`)

**Step 1: Select Audience**
```
┌──────────────────────────────────────────────────────────────────────┐
│  New Campaign                          Step 1 of 4: Select Audience  │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Choose a segment:                                                   │
│                                                                      │
│  ○ 🏆 High-Value Customers (312)                                    │
│  ● 😴 Churning Customers (489)           ← selected                │
│  ○ 🆕 New Customers (156)                                           │
│  ○ 🏙️ Mumbai Shoppers (673)                                         │
│                                                                      │
│  [Back]                                                     [Next →] │
└──────────────────────────────────────────────────────────────────────┘
```

**Step 2: Select Channel**
```
┌──────────────────────────────────────────────────────────────────────┐
│  New Campaign                           Step 2 of 4: Select Channel  │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌───────────┐           │
│  │ WhatsApp  │ │   SMS     │ │  Email    │ │   RCS     │           │
│  │    💬     │ │    📱     │ │    📧     │ │    💎     │           │
│  │ ●selected │ │           │ │           │ │           │           │
│  └───────────┘ └───────────┘ └───────────┘ └───────────┘           │
│                                                                      │
│  💡 AI Recommendation: WhatsApp has the highest engagement for      │
│     win-back campaigns in your data.                                 │
│                                                                      │
│  [← Back]                                                   [Next →] │
└──────────────────────────────────────────────────────────────────────┘
```

**Step 3: Compose Message**
```
┌──────────────────────────────────────────────────────────────────────┐
│  New Campaign                        Step 3 of 4: Compose Message    │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Campaign Name: [Win-back: Churning Customers            ]          │
│                                                                      │
│  Message:                                                            │
│  ┌───────────────────────────────────────────────────────────────┐   │
│  │ Hey {{name}}! 👋 We miss you at GlowUp Beauty!               │   │
│  │                                                               │   │
│  │ It's been a while since your last order. Here's a special    │   │
│  │ 20% off just for you — use code COMEBACK20 💄                │   │
│  │                                                               │   │
│  │ Shop now: https://glowup.com/shop                            │   │
│  └───────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  [✨ AI Draft]  [✨ Rewrite]  [✨ Shorter]  [✨ More Casual]        │
│                                                                      │
│  [← Back]                                                   [Next →] │
└──────────────────────────────────────────────────────────────────────┘
```

**Step 4: Preview & Send**
```
┌──────────────────────────────────────────────────────────────────────┐
│  New Campaign                         Step 4 of 4: Preview & Send    │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Campaign Summary                                                    │
│  ─────────────────────────────────────                               │
│  Name:     Win-back: Churning Customers                              │
│  Segment:  😴 Churning Customers (489 recipients)                   │
│  Channel:  WhatsApp 💬                                               │
│  Message:  "Hey {{name}}! 👋 We miss you at GlowUp..."              │
│                                                                      │
│  ⚠️  This will send 489 messages via WhatsApp.                      │
│                                                                      │
│  [← Back]                                       [🚀 Send Campaign]  │
└──────────────────────────────────────────────────────────────────────┘
```

---

### Screen 7: Campaign Detail (`/campaigns/:id`)

```
┌──────────────────────────────────────────────────────────────────────┐
│  ← Campaigns    Win-back: Churning Customers           Status: ✅   │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────────────────── Delivery Funnel ─────────────────┐   │
│  │                                                               │   │
│  │  Sent        ████████████████████████████████████████  489    │   │
│  │  Delivered   ██████████████████████████████████        425    │   │
│  │  Opened      ████████████████████                     287    │   │
│  │  Read        ██████████████                           198    │   │
│  │  Clicked     ████████                                 112    │   │
│  │  Failed      ███                                       64    │   │
│  │                                                               │   │
│  └───────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐               │
│  │  86.9%   │ │  58.7%   │ │  40.5%   │ │  22.9%   │               │
│  │ Delivery │ │ Open Rate│ │ Read Rate│ │Click Rate│               │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘               │
│                                                                      │
│  🤖 AI Summary: "Strong performance. 87% delivery rate is above    │
│  average. 23% click rate suggests the discount code resonated.      │
│  Consider A/B testing the CTA next time."                           │
│                                                                      │
│  ┌─── Recipient Details ────────────────────────────────────────┐   │
│  │ Name            │ Status      │ Delivered At │ Opened At     │   │
│  │ Ananya Sharma   │ Clicked ✅  │ 10:32 AM    │ 10:45 AM      │   │
│  │ Rohan Mehta     │ Delivered   │ 10:33 AM    │ —             │   │
│  │ Sneha Patel     │ Failed ❌   │ —           │ —             │   │
│  └──────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 11. Database Design

### Technology Choice
**PostgreSQL (Neon)** — Serverless PostgreSQL with relational integrity for CRM data, JSON support for flexible attributes, excellent for the query complexity of segmentation. Neon provides instant branching, autoscaling, and a generous free tier for deployment.

### Schema

```sql
-- ============================================================
-- CUSTOMERS
-- ============================================================
CREATE TABLE customers (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(255) NOT NULL,
    email           VARCHAR(255) UNIQUE NOT NULL,
    phone           VARCHAR(20),
    city            VARCHAR(100),
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    
    -- Denormalized aggregates (updated on order ingest)
    total_spend     DECIMAL(12,2) DEFAULT 0,
    order_count     INTEGER DEFAULT 0,
    last_order_date TIMESTAMPTZ,
    avg_order_value DECIMAL(12,2) DEFAULT 0
);

CREATE INDEX idx_customers_email ON customers(email);
CREATE INDEX idx_customers_city ON customers(city);
CREATE INDEX idx_customers_total_spend ON customers(total_spend);
CREATE INDEX idx_customers_last_order_date ON customers(last_order_date);

-- ============================================================
-- ORDERS
-- ============================================================
CREATE TABLE orders (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id     UUID NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    order_date      TIMESTAMPTZ NOT NULL,
    total_amount    DECIMAL(12,2) NOT NULL,
    items           JSONB NOT NULL DEFAULT '[]',
    -- items format: [{"name": "Serum", "qty": 1, "price": 1400}]
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_order_date ON orders(order_date);

-- ============================================================
-- SEGMENTS
-- ============================================================
CREATE TABLE segments (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(255) NOT NULL,
    rules           JSONB NOT NULL,
    -- rules format: {"logic": "AND", "conditions": [
    --   {"field": "total_spend", "operator": "gte", "value": 5000},
    --   {"field": "last_order_date", "operator": "within_days", "value": 90}
    -- ]}
    audience_count  INTEGER DEFAULT 0,  -- cached, refreshed on evaluation
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================
-- CAMPAIGNS
-- ============================================================
CREATE TABLE campaigns (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(255) NOT NULL,
    segment_id      UUID NOT NULL REFERENCES segments(id),
    channel         VARCHAR(20) NOT NULL CHECK (channel IN ('whatsapp', 'sms', 'email', 'rcs')),
    message_body    TEXT NOT NULL,
    subject         VARCHAR(255),  -- for email only
    status          VARCHAR(20) NOT NULL DEFAULT 'draft'
                    CHECK (status IN ('draft', 'sending', 'sent', 'completed', 'failed')),
    
    -- Denormalized stats (updated by receipt callbacks)
    total_sent      INTEGER DEFAULT 0,
    total_delivered  INTEGER DEFAULT 0,
    total_failed    INTEGER DEFAULT 0,
    total_opened    INTEGER DEFAULT 0,
    total_read      INTEGER DEFAULT 0,
    total_clicked   INTEGER DEFAULT 0,
    
    sent_at         TIMESTAMPTZ,
    completed_at    TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_campaigns_segment_id ON campaigns(segment_id);
CREATE INDEX idx_campaigns_status ON campaigns(status);

-- ============================================================
-- COMMUNICATION LOG (per-recipient tracking)
-- ============================================================
CREATE TABLE communication_logs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_id     UUID NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
    customer_id     UUID NOT NULL REFERENCES customers(id),
    channel         VARCHAR(20) NOT NULL,
    
    -- Lifecycle status
    status          VARCHAR(20) NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'sent', 'delivered', 'failed', 
                                      'opened', 'read', 'clicked')),
    
    -- Timestamps for each lifecycle stage
    sent_at         TIMESTAMPTZ,
    delivered_at    TIMESTAMPTZ,
    failed_at       TIMESTAMPTZ,
    opened_at       TIMESTAMPTZ,
    read_at         TIMESTAMPTZ,
    clicked_at      TIMESTAMPTZ,
    
    failure_reason  VARCHAR(255),
    
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_commlogs_campaign_id ON communication_logs(campaign_id);
CREATE INDEX idx_commlogs_customer_id ON communication_logs(customer_id);
CREATE INDEX idx_commlogs_status ON communication_logs(status);
CREATE UNIQUE INDEX idx_commlogs_campaign_customer ON communication_logs(campaign_id, customer_id);
```

### Denormalization Strategy

| Denormalized Field | Source | Update Trigger |
|---|---|---|
| `customers.total_spend` | `SUM(orders.total_amount)` | On order ingest |
| `customers.order_count` | `COUNT(orders.id)` | On order ingest |
| `customers.last_order_date` | `MAX(orders.order_date)` | On order ingest |
| `customers.avg_order_value` | `total_spend / order_count` | On order ingest |
| `segments.audience_count` | Segment evaluation query | On segment save/edit |
| `campaigns.total_*` | `COUNT(communication_logs)` by status | On receipt callback |

> **Tradeoff:** Denormalization adds write complexity but makes segmentation queries and dashboard stats fast without JOINs or sub-queries. At ~2K customers this isn't strictly necessary, but it demonstrates production-grade data modeling.

---

## 12. Entity Relationships

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : "places"
    CUSTOMER ||--o{ COMMUNICATION_LOG : "receives"
    SEGMENT ||--o{ CAMPAIGN : "targeted by"
    CAMPAIGN ||--o{ COMMUNICATION_LOG : "generates"
    
    CUSTOMER {
        uuid id PK
        string name
        string email
        string phone
        string city
        decimal total_spend
        int order_count
        timestamp last_order_date
        decimal avg_order_value
    }
    
    ORDER {
        uuid id PK
        uuid customer_id FK
        timestamp order_date
        decimal total_amount
        jsonb items
    }
    
    SEGMENT {
        uuid id PK
        string name
        jsonb rules
        int audience_count
    }
    
    CAMPAIGN {
        uuid id PK
        string name
        uuid segment_id FK
        string channel
        text message_body
        string status
        int total_sent
        int total_delivered
        int total_opened
        int total_read
        int total_clicked
        int total_failed
    }
    
    COMMUNICATION_LOG {
        uuid id PK
        uuid campaign_id FK
        uuid customer_id FK
        string channel
        string status
        timestamp sent_at
        timestamp delivered_at
        timestamp opened_at
        timestamp read_at
        timestamp clicked_at
        timestamp failed_at
    }
```

---

## 13. API Contracts

### Base URL
- **CRM Service:** `https://reach-crm.example.com/api`
- **Channel Service:** `https://reach-channel.example.com/api`

---

### 13.1 Customer APIs

#### `GET /api/customers`
List customers with pagination, search, and sorting.

**Query Parameters:**
| Param | Type | Default | Description |
|---|---|---|---|
| `page` | int | 1 | Page number |
| `limit` | int | 20 | Items per page (max 100) |
| `search` | string | — | Search name or email |
| `sortBy` | string | `created_at` | Sort field |
| `sortOrder` | string | `desc` | `asc` or `desc` |

**Response: `200 OK`**
```json
{
  "data": [
    {
      "id": "uuid",
      "name": "Ananya Sharma",
      "email": "ananya@mail.com",
      "phone": "+919876543210",
      "city": "Mumbai",
      "totalSpend": 12400,
      "orderCount": 6,
      "lastOrderDate": "2026-05-22T00:00:00Z",
      "avgOrderValue": 2066.67
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 2147,
    "totalPages": 108
  }
}
```

#### `GET /api/customers/:id`
Get customer detail with order history and communication history.

**Response: `200 OK`**
```json
{
  "customer": { "...same as list item..." },
  "orders": [
    {
      "id": "uuid",
      "orderDate": "2026-05-22T00:00:00Z",
      "totalAmount": 2800,
      "items": [{"name": "Serum", "qty": 1, "price": 1400}, {"name": "Toner", "qty": 2, "price": 700}]
    }
  ],
  "communications": [
    {
      "id": "uuid",
      "campaignId": "uuid",
      "campaignName": "Summer Sale",
      "channel": "whatsapp",
      "status": "opened",
      "sentAt": "2026-05-25T10:32:00Z",
      "openedAt": "2026-05-25T10:45:00Z"
    }
  ]
}
```

---

### 13.2 Segment APIs

#### `POST /api/segments`
Create a new segment.

**Request Body:**
```json
{
  "name": "High-Value Recent Buyers",
  "rules": {
    "logic": "AND",
    "conditions": [
      {"field": "total_spend", "operator": "gte", "value": 5000},
      {"field": "last_order_date", "operator": "within_days", "value": 90}
    ]
  }
}
```

**Response: `201 Created`**
```json
{
  "id": "uuid",
  "name": "High-Value Recent Buyers",
  "rules": { "..." },
  "audienceCount": 428,
  "createdAt": "2026-06-13T10:00:00Z"
}
```

#### `POST /api/segments/preview`
Preview audience count without saving (used for live count in builder).

**Request Body:** Same `rules` object as create.

**Response: `200 OK`**
```json
{
  "audienceCount": 428,
  "sample": [
    {"id": "uuid", "name": "Ananya Sharma", "totalSpend": 12400, "lastOrderDate": "2026-05-22T00:00:00Z"}
  ]
}
```

#### `GET /api/segments`
List all segments.

**Response: `200 OK`**
```json
{
  "data": [
    {
      "id": "uuid",
      "name": "High-Value Recent Buyers",
      "audienceCount": 428,
      "createdAt": "2026-06-13T10:00:00Z"
    }
  ]
}
```

#### `GET /api/segments/:id`
Get segment detail with rules.

---

### 13.3 Campaign APIs

#### `POST /api/campaigns`
Create and send a campaign.

**Request Body:**
```json
{
  "name": "Win-back: Churning Customers",
  "segmentId": "uuid",
  "channel": "whatsapp",
  "messageBody": "Hey {{name}}! 👋 We miss you at GlowUp! Use code COMEBACK20 for 20% off 💄",
  "subject": null,
  "sendImmediately": true
}
```

**Response: `201 Created`**
```json
{
  "id": "uuid",
  "name": "Win-back: Churning Customers",
  "segmentId": "uuid",
  "channel": "whatsapp",
  "status": "sending",
  "totalSent": 489,
  "sentAt": "2026-06-13T10:30:00Z"
}
```

**Internal flow on send:**
1. Evaluate segment → get list of customer IDs
2. Create `communication_logs` entries (status: `pending`)
3. Batch-call Channel Service's `/api/send` endpoint
4. Update campaign status to `sending`
5. As delivery receipts arrive via callback, update `communication_logs` and campaign stats

#### `GET /api/campaigns`
List all campaigns with summary stats.

#### `GET /api/campaigns/:id`
Get campaign detail with delivery funnel stats and per-recipient communication logs.

**Response: `200 OK`**
```json
{
  "campaign": {
    "id": "uuid",
    "name": "Win-back: Churning Customers",
    "segmentId": "uuid",
    "segmentName": "Churning Customers",
    "channel": "whatsapp",
    "messageBody": "Hey {{name}}! ...",
    "status": "completed",
    "totalSent": 489,
    "totalDelivered": 425,
    "totalFailed": 64,
    "totalOpened": 287,
    "totalRead": 198,
    "totalClicked": 112,
    "sentAt": "2026-06-13T10:30:00Z",
    "completedAt": "2026-06-13T10:35:00Z"
  },
  "deliveryFunnel": [
    {"stage": "sent", "count": 489, "percentage": 100},
    {"stage": "delivered", "count": 425, "percentage": 86.9},
    {"stage": "opened", "count": 287, "percentage": 58.7},
    {"stage": "read", "count": 198, "percentage": 40.5},
    {"stage": "clicked", "count": 112, "percentage": 22.9},
    {"stage": "failed", "count": 64, "percentage": 13.1}
  ],
  "recipients": [
    {
      "customerId": "uuid",
      "customerName": "Ananya Sharma",
      "status": "clicked",
      "sentAt": "...",
      "deliveredAt": "...",
      "openedAt": "...",
      "clickedAt": "..."
    }
  ]
}
```

---

### 13.4 Receipt Callback API (CRM receives from Channel Service)

#### `POST /api/receipts`
Channel Service calls this to report delivery status updates.

**Request Body:**
```json
{
  "communicationLogId": "uuid",
  "campaignId": "uuid",
  "status": "delivered",
  "timestamp": "2026-06-13T10:32:15Z",
  "metadata": {
    "failureReason": null
  }
}
```

**Response: `200 OK`**
```json
{ "acknowledged": true }
```

**Idempotency:** The CRM should handle duplicate callbacks gracefully (same `communicationLogId` + `status` combination). Use the unique index on `(campaign_id, customer_id)` and only advance status forward (not backward).

---

### 13.5 AI Copilot API

#### `POST /api/copilot/chat`
Send a message to the AI copilot.

**Request Body:**
```json
{
  "message": "Show me customers in Mumbai who spent over ₹5000",
  "conversationHistory": [
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ]
}
```

**Response: `200 OK` (streamed or full)**
```json
{
  "reply": "I found 187 customers in Mumbai who spent over ₹5,000. Here are a few:\n\n1. Ananya Sharma — ₹12,400 (6 orders)\n2. Vikram Singh — ₹9,800 (4 orders)\n...\n\nWould you like me to save this as a segment?",
  "actions": [
    {
      "type": "segment_preview",
      "data": {
        "rules": {
          "logic": "AND",
          "conditions": [
            {"field": "city", "operator": "eq", "value": "Mumbai"},
            {"field": "total_spend", "operator": "gte", "value": 5000}
          ]
        },
        "audienceCount": 187
      }
    }
  ],
  "suggestedFollowUps": [
    "Save this as a segment",
    "Send them a WhatsApp campaign",
    "Show me their purchase trends"
  ]
}
```

**The `actions` array** is the key differentiator. The copilot doesn't just return text — it returns structured actions that the frontend can render as interactive cards (e.g., a segment preview card with a "Save" button, a campaign draft card with an "Edit & Send" button).

---

### 13.6 Channel Service APIs

#### `POST /api/send` (Channel Service receives from CRM)
Send a message for delivery simulation.

**Request Body:**
```json
{
  "communicationLogId": "uuid",
  "campaignId": "uuid",
  "recipientPhone": "+919876543210",
  "recipientEmail": "ananya@mail.com",
  "recipientName": "Ananya Sharma",
  "channel": "whatsapp",
  "messageBody": "Hey Ananya! 👋 ...",
  "callbackUrl": "https://reach-crm.example.com/api/receipts"
}
```

**Response: `202 Accepted`**
```json
{ "accepted": true, "communicationLogId": "uuid" }
```

**The Channel Service then simulates delivery asynchronously** — see §16 for the simulation logic.

---

## 14. Backend Architecture

### Technology Stack

| Layer | Choice | Rationale |
|---|---|---|
| **Language** | Python 3.12 | Rich ecosystem for AI/ML, excellent async support, fast iteration |
| **Framework** | FastAPI | Async-native, auto-generated OpenAPI docs, Pydantic validation built-in, high performance |
| **Database** | PostgreSQL 15 (Neon) | Serverless PostgreSQL — relational integrity, JSONB for flexible schema, robust query capabilities, generous free tier |
| **ORM** | SQLAlchemy 2.0 (async) | Industry-standard Python ORM, async support, flexible query builder for dynamic segmentation |
| **Migrations** | Alembic | SQLAlchemy-native schema migrations, auto-generation from models |
| **Validation** | Pydantic v2 | Request/response schema validation, serialization, deeply integrated with FastAPI |
| **AI** | Groq API (llama-3.3-70b-versatile) | Ultra-fast inference (~10x faster than OpenAI), OpenAI-compatible API, generous free tier, supports tool calling |
| **HTTP Client** | httpx (async) | Async HTTP client for Channel Service communication and Groq API calls |

### Service Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CRM SERVICE                              │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                   FastAPI (uvicorn)                       │   │
│  │                                                         │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐ │   │
│  │  │ Customer │  │ Segment  │  │ Campaign │  │Copilot │ │   │
│  │  │ Router   │  │ Router   │  │ Router   │  │Router  │ │   │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └───┬────┘ │   │
│  │       │              │              │             │      │   │
│  │  ┌────▼─────┐  ┌────▼─────┐  ┌────▼─────┐  ┌───▼────┐ │   │
│  │  │ Customer │  │ Segment  │  │ Campaign │  │Copilot │ │   │
│  │  │ Service  │  │ Service  │  │ Service  │  │Service │ │   │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └───┬────┘ │   │
│  │       │              │              │             │      │   │
│  │  ┌────▼──────────────▼──────────────▼─────────────▼──┐  │   │
│  │  │         SQLAlchemy 2.0 (async) / Neon PG          │  │   │
│  │  └───────────────────────────────────────────────────┘  │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  Receipt Callback Handler ◄──── HTTP POST from Channel Service │
└─────────────────────────────────────────────────────────────────┘
           │
           │ HTTP POST /api/send (via httpx async)
           ▼
┌─────────────────────────────────────────────────────────────────┐
│                    CHANNEL SERVICE                               │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                   FastAPI (uvicorn)                       │   │
│  │                                                         │   │
│  │  POST /api/send ──► Simulation Engine                   │   │
│  │                     │                                   │   │
│  │                     ├─ Random delay (1-30s)             │   │
│  │                     ├─ Outcome probability              │   │
│  │                     ├─ Sequential status callbacks      │   │
│  │                     │  (delivered → opened → read →     │   │
│  │                     │   clicked)                        │   │
│  │                     └─ HTTP POST callback to CRM        │   │
│  │                        (via httpx async)                │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

### Key Backend Modules

```
backend/
├── main.py                     # FastAPI app entry, lifespan events
├── config.py                   # Pydantic Settings (env vars)
├── database.py                 # SQLAlchemy async engine + session factory
│
├── models/                     # SQLAlchemy ORM models
│   ├── customer.py
│   ├── order.py
│   ├── segment.py
│   ├── campaign.py
│   └── communication_log.py
│
├── schemas/                    # Pydantic request/response schemas
│   ├── customer.py
│   ├── segment.py
│   ├── campaign.py
│   ├── receipt.py
│   └── copilot.py
│
├── routers/                    # FastAPI APIRouter modules
│   ├── customers.py
│   ├── segments.py
│   ├── campaigns.py
│   ├── receipts.py
│   └── copilot.py
│
├── services/                   # Business logic layer
│   ├── customer_service.py     # CRUD, search, aggregate computation
│   ├── segment_service.py      # Rule evaluation engine (JSON rules → SQLAlchemy filters)
│   ├── campaign_service.py     # Campaign orchestration, fan-out to channel service
│   ├── receipt_service.py      # Idempotent callback handler, status advancement
│   ├── copilot_service.py      # Groq LLM orchestration, tool calling dispatch
│   └── seed_service.py         # Realistic seed data generation
│
├── alembic/                    # Alembic migration files
│   ├── env.py
│   └── versions/
│
├── alembic.ini
└── requirements.txt
```

| Module | Responsibility |
|---|---|
| `customer_service` | CRUD, search, aggregate computation on order ingest |
| `segment_service` | Rule evaluation engine (translates JSON rules → SQLAlchemy WHERE clauses), live preview |
| `campaign_service` | Campaign creation, orchestration (async fan-out to channel service via httpx), stat aggregation |
| `receipt_service` | Idempotent callback handler, status advancement logic, stat updates |
| `copilot_service` | Groq LLM orchestration, tool calling dispatch, conversation management |
| `seed_service` | Generates realistic seed data (customers, orders) on first boot |

### Segment Rule Engine (Detail)

The segment service translates JSON rules into dynamic SQLAlchemy filter clauses:

```python
# Input (Pydantic model):
class SegmentCondition(BaseModel):
    field: str
    operator: str
    value: Any

class SegmentRules(BaseModel):
    logic: Literal["AND", "OR"]
    conditions: list[SegmentCondition]

# Example input:
{
  "logic": "AND",
  "conditions": [
    {"field": "total_spend", "operator": "gte", "value": 5000},
    {"field": "city", "operator": "eq", "value": "Mumbai"},
    {"field": "last_order_date", "operator": "within_days", "value": 90}
  ]
}

# Output (SQLAlchemy):
from sqlalchemy import and_, or_

filters = [
    Customer.total_spend >= 5000,
    Customer.city == "Mumbai",
    Customer.last_order_date >= func.now() - text("INTERVAL '90 days'")
]
query = select(Customer).where(and_(*filters))
```

**Supported operators:**

| Operator | SQLAlchemy Equivalent | Applicable Fields |
|---|---|---|
| `eq` | `Column == val` | All |
| `neq` | `Column != val` | All |
| `gt` | `Column > val` | Numeric, Date |
| `gte` | `Column >= val` | Numeric, Date |
| `lt` | `Column < val` | Numeric, Date |
| `lte` | `Column <= val` | Numeric, Date |
| `contains` | `Column.ilike(f"%{val}%")` | String |
| `within_days` | `Column >= func.now() - interval` | Date |
| `not_within_days` | `Column < func.now() - interval` | Date |

---

## 15. Frontend Architecture

### Technology Stack

| Layer | Choice | Rationale |
|---|---|---|
| **Framework** | Next.js 15 (App Router) | Server components, file-based routing, API routes for BFF patterns, built-in optimizations, excellent Vercel deploy story |
| **Language** | TypeScript | Full type safety, Pydantic-like contracts on the frontend |
| **Styling** | Tailwind CSS v4 | Utility-first, rapid iteration, consistent design tokens, dark mode built-in |
| **UI Components** | shadcn/ui | High-quality, accessible, copy-paste components built on Radix primitives — not a dependency, lives in your codebase |
| **State** | TanStack Query (React Query) v5 | Server state management, caching, real-time refetching via polling |
| **Charts** | Recharts | Simple, React-native charting |
| **Icons** | Lucide React | Clean, consistent icon set (used by shadcn/ui) |
| **Font** | Inter (next/font/google) | Modern, highly legible, optimized via Next.js font loading |

### Component Architecture

```
frontend/
├── app/                            # Next.js 15 App Router
│   ├── layout.tsx                  # Root layout (sidebar, copilot, providers)
│   ├── page.tsx                    # Dashboard (home)
│   ├── customers/
│   │   ├── page.tsx                # Customer list
│   │   └── [id]/
│   │       └── page.tsx            # Customer detail
│   ├── segments/
│   │   ├── page.tsx                # Segment list
│   │   └── new/
│   │       └── page.tsx            # Segment builder
│   └── campaigns/
│       ├── page.tsx                # Campaign list
│       ├── new/
│       │   └── page.tsx            # Campaign wizard
│       └── [id]/
│           └── page.tsx            # Campaign detail + analytics
│
├── components/
│   ├── layout/
│   │   ├── sidebar.tsx             # Main nav sidebar
│   │   ├── header.tsx              # Page header with breadcrumbs
│   │   └── app-shell.tsx           # Layout wrapper (sidebar + content + copilot)
│   │
│   ├── copilot/
│   │   ├── copilot-sidebar.tsx     # Persistent AI chat sidebar (Sheet component)
│   │   ├── copilot-message.tsx     # Chat message bubble
│   │   ├── copilot-actions.tsx     # Renders structured actions (segment cards, etc.)
│   │   └── copilot-input.tsx       # Chat input with suggestion chips
│   │
│   ├── ui/                         # shadcn/ui components (auto-installed)
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   ├── badge.tsx
│   │   ├── dialog.tsx
│   │   ├── select.tsx
│   │   ├── input.tsx
│   │   ├── table.tsx
│   │   ├── sheet.tsx               # For copilot sidebar
│   │   ├── textarea.tsx
│   │   ├── separator.tsx
│   │   ├── skeleton.tsx
│   │   └── ...                     # Other shadcn primitives as needed
│   │
│   ├── segments/
│   │   ├── segment-builder.tsx     # Visual rule builder
│   │   ├── rule-row.tsx            # Single filter rule row
│   │   ├── ai-segment-input.tsx    # NL segment input
│   │   └── audience-preview.tsx    # Live count + sample
│   │
│   ├── campaigns/
│   │   ├── campaign-wizard.tsx     # Multi-step campaign creation
│   │   ├── channel-picker.tsx      # Channel selection cards
│   │   ├── message-composer.tsx    # Message editor with AI assist
│   │   └── campaign-preview.tsx    # Pre-send review
│   │
│   └── dashboard/
│       ├── stat-card.tsx           # Metric display card
│       ├── ai-insight-card.tsx     # Proactive AI suggestion
│       ├── recent-campaigns.tsx    # Last 5 campaigns list
│       └── delivery-funnel.tsx     # Campaign delivery funnel visualization
│
├── hooks/
│   ├── use-customers.ts           # Customer data fetching (TanStack Query)
│   ├── use-segments.ts            # Segment CRUD
│   ├── use-campaigns.ts           # Campaign CRUD + analytics polling
│   └── use-copilot.ts             # Copilot chat state + API
│
├── lib/
│   ├── api.ts                     # Typed fetch wrapper for all API calls
│   ├── utils.ts                   # cn() helper, formatters
│   └── constants.ts               # Channel configs, status colors, etc.
│
├── types/
│   ├── customer.ts                # Customer, Order types
│   ├── segment.ts                 # Segment, SegmentRules types
│   ├── campaign.ts                # Campaign, CommunicationLog types
│   └── copilot.ts                 # CopilotMessage, CopilotAction types
│
├── tailwind.config.ts             # Tailwind config with custom theme
├── components.json                # shadcn/ui config
├── next.config.ts
├── tsconfig.json
└── package.json
```

### Design System (Tailwind + shadcn/ui Theme)

The design system is configured via `tailwind.config.ts` extending shadcn/ui's CSS variables:

```typescript
// tailwind.config.ts
import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // shadcn/ui CSS variable integration
        background: "hsl(var(--background))",
        foreground: "hsl(var(--foreground))",
        primary: {
          DEFAULT: "hsl(var(--primary))",
          foreground: "hsl(var(--primary-foreground))",
        },
        muted: {
          DEFAULT: "hsl(var(--muted))",
          foreground: "hsl(var(--muted-foreground))",
        },
        accent: {
          DEFAULT: "hsl(var(--accent))",
          foreground: "hsl(var(--accent-foreground))",
        },
        card: {
          DEFAULT: "hsl(var(--card))",
          foreground: "hsl(var(--card-foreground))",
        },
        // Custom brand colors
        brand: {
          purple: "#6c5ce7",
          teal: "#00cec9",
          success: "#00b894",
          warning: "#fdcb6e",
          danger: "#ff7675",
        },
      },
      fontFamily: {
        sans: ["var(--font-inter)", "system-ui", "sans-serif"],
      },
      animation: {
        "glow-pulse": "glow-pulse 2s ease-in-out infinite",
        "slide-in": "slide-in 0.3s ease-out",
      },
    },
  },
  plugins: [require("tailwindcss-animate")],
};
export default config;
```

```css
/* app/globals.css — Dark mode first */
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  :root {
    --background: 240 10% 4%;      /* #0a0a0f */
    --foreground: 240 10% 96%;     /* #f0f0f5 */
    --card: 240 10% 7%;            /* #12121a */
    --card-foreground: 240 10% 96%;
    --primary: 255 72% 64%;        /* #6c5ce7 */
    --primary-foreground: 0 0% 100%;
    --muted: 240 10% 15%;          /* #1a1a2e */
    --muted-foreground: 240 10% 55%;
    --accent: 175 100% 40%;        /* #00cec9 */
    --accent-foreground: 0 0% 100%;
    --border: 240 10% 15%;
    --ring: 255 72% 64%;
    --radius: 0.625rem;
  }
}
```

---

## 16. Channel Service Design

### Purpose
A standalone microservice that simulates message delivery across WhatsApp, SMS, Email, and RCS. It receives send requests from the CRM and asynchronously calls back with delivery lifecycle events.

### Simulation Logic

```
┌─────────────────────────────────────────────────────────────────┐
│              CHANNEL SIMULATION ENGINE                           │
│                                                                 │
│  Receive /api/send request                                      │
│        │                                                        │
│        ▼                                                        │
│  Immediately return 202 Accepted                                │
│        │                                                        │
│        ▼                                                        │
│  Queue simulation (asyncio.create_task / in-memory queue)       │
│        │                                                        │
│        ▼                                                        │
│  After random delay (1-5s):                                     │
│  Roll dice: 87% → DELIVERED, 13% → FAILED                      │
│        │                                                        │
│        ├─── FAILED ──► Callback: {status: "failed"}             │
│        │                                                        │
│        ▼ DELIVERED                                              │
│  Callback: {status: "delivered"}                                │
│        │                                                        │
│        ▼ After 2-10s delay:                                     │
│  Roll dice: 65% → OPENED                                       │
│        │                                                        │
│        ├─── NOT OPENED ──► Stop (no more callbacks)             │
│        │                                                        │
│        ▼ OPENED                                                 │
│  Callback: {status: "opened"}                                   │
│        │                                                        │
│        ▼ After 1-5s delay:                                      │
│  Roll dice: 70% → READ                                         │
│        │                                                        │
│        ├─── NOT READ ──► Stop                                   │
│        │                                                        │
│        ▼ READ                                                   │
│  Callback: {status: "read"}                                     │
│        │                                                        │
│        ▼ After 3-15s delay:                                     │
│  Roll dice: 40% → CLICKED                                      │
│        │                                                        │
│        ├─── NOT CLICKED ──► Stop                                │
│        │                                                        │
│        ▼ CLICKED                                                │
│  Callback: {status: "clicked"}                                  │
│  Done.                                                          │
└─────────────────────────────────────────────────────────────────┘
```

### Per-Channel Probability Profiles

| Stage | WhatsApp | SMS | Email | RCS |
|---|---|---|---|---|
| Delivered | 92% | 88% | 85% | 80% |
| Opened (of delivered) | 72% | 55% | 35% | 60% |
| Read (of opened) | 80% | 65% | 50% | 70% |
| Clicked (of read) | 35% | 20% | 25% | 30% |

> These probabilities create realistic-looking campaign analytics that vary meaningfully by channel.

### Failure Reasons

| Channel | Possible Failure Reasons |
|---|---|
| WhatsApp | `phone_not_registered`, `rate_limited`, `template_rejected` |
| SMS | `invalid_number`, `carrier_blocked`, `rate_limited` |
| Email | `bounced`, `spam_filtered`, `invalid_address` |
| RCS | `device_not_supported`, `carrier_not_supported`, `timeout` |

### Callback Retry Strategy

The Channel Service attempts callbacks with **3 retries** and exponential backoff (1s, 2s, 4s). If all retries fail, the message is logged as a dead letter (in-memory for this scope).

> **Design choice:** The retry logic is in the Channel Service (simulating how real providers like Twilio behave — they retry webhook delivery). The CRM's receipt handler is idempotent, so duplicate callbacks are safe.

---

## 17. Communication Lifecycle

### State Machine

```mermaid
stateDiagram-v2
    [*] --> Pending: Campaign created
    Pending --> Sent: CRM calls Channel Service
    Sent --> Delivered: Callback (success)
    Sent --> Failed: Callback (failure)
    Delivered --> Opened: Callback
    Opened --> Read: Callback
    Read --> Clicked: Callback
    Failed --> [*]
    Clicked --> [*]
    
    note right of Sent: Status advances forward only
    note right of Failed: Terminal state
    note right of Clicked: Terminal success state
```

### Status Advancement Rules (CRM Receipt Handler)

1. **Forward-only:** A communication can only move forward in the lifecycle. If the CRM receives `opened` for a `pending` record, it should first mark it as `delivered`, then `opened` (or reject it — implementation choice).
2. **Idempotent:** Receiving the same status twice for the same communication is a no-op.
3. **Timestamp recording:** Each status transition records a timestamp on the corresponding field.
4. **Campaign stat update:** On each status change, increment the campaign's denormalized counter (`total_delivered`, `total_opened`, etc.) and decrement the previous stage counter if applicable.

### Campaign Completion Detection

A campaign transitions from `sending` to `completed` when **all** communication logs have reached a terminal state (`delivered`, `failed`, `opened`, `read`, or `clicked`). In practice, use a simple check: `total_delivered + total_failed == total_sent` — once all messages have at least been resolved as delivered or failed, mark the campaign as completed. (Engagement events like opened/read/clicked continue to trickle in after completion.)

> **Tradeoff:** In production, you'd use a timeout-based completion (e.g., mark complete after 5 minutes of no new callbacks) since some callbacks may never arrive. For this demo, the simulation guarantees all messages get at least a delivered/failed callback.

---

## 18. AI Copilot Design

### LLM Integration Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     COPILOT SERVICE                              │
│                                                                 │
│  User Message                                                   │
│       │                                                         │
│       ▼                                                         │
│  ┌─────────────────────┐                                        │
│  │ System Prompt        │  Contains:                            │
│  │ Construction         │  - Role & personality                 │
│  │                     │  - Available functions                 │
│  │                     │  - CRM data summary (customer count,   │
│  │                     │    available fields, recent campaigns) │
│  │                     │  - Response format instructions        │
│  └─────────┬───────────┘                                        │
│            │                                                    │
│            ▼                                                    │
│  ┌─────────────────────┐                                        │
│  │ Groq Chat            │                                       │
│  │ Completion           │  Model: llama-3.3-70b-versatile       │
│  │ (with tool           │  Temperature: 0.7                     │
│  │  calling)            │  Max tokens: 1000                     │
│  └─────────┬───────────┘                                        │
│            │                                                    │
│            ├─── Function call? ──► Execute function             │
│            │                       (query_customers,            │
│            │                        create_segment, etc.)       │
│            │                       ──► Feed result back to LLM  │
│            │                                                    │
│            ▼                                                    │
│  ┌─────────────────────┐                                        │
│  │ Response Parser      │  Extracts:                            │
│  │                     │  - Text reply                         │
│  │                     │  - Structured actions (for UI cards)  │
│  │                     │  - Suggested follow-ups               │
│  └─────────────────────┘                                        │
└─────────────────────────────────────────────────────────────────┘
```

### System Prompt (Core)

```
You are Reach Copilot, an AI marketing assistant for a D2C brand CRM.
You help marketers understand their customer data, create audience segments,
draft messages, and run campaigns.

CONTEXT:
- The brand is "GlowUp Beauty" — a D2C beauty & skincare brand.
- There are approximately 2,000 customers and 8,000 orders in the system.
- Available customer fields: name, email, phone, city, total_spend, order_count, 
  last_order_date, avg_order_value.
- Available channels: WhatsApp, SMS, Email, RCS.

BEHAVIOR:
- Be concise and action-oriented.
- When the user describes an audience, use the query_customers function to find matches.
- When the user wants to save a segment, use create_segment.
- When drafting messages, adapt tone and length to the channel.
- Always show the user what you're about to do and ask for confirmation before 
  creating campaigns.
- Use data to back up your suggestions (e.g., "I found 312 customers...").

RESPONSE FORMAT:
- Keep responses under 150 words unless the user asks for detail.
- Use markdown formatting for readability.
- When you execute a function, summarize the result conversationally.
```

### Conversation Management

- **Session-based:** Conversation history is stored in-memory per browser session (not persisted to DB for this scope).
- **Context window:** Last 10 messages are sent to the LLM. Older messages are summarized.
- **Cost & speed:** Groq's inference on `llama-3.3-70b-versatile` is ~10x faster than OpenAI equivalents and free-tier friendly. Latency is typically <500ms for tool-calling responses.

---

## 19. Analytics Design

### Campaign-Level Analytics

| Metric | Calculation | Display |
|---|---|---|
| Delivery Rate | `total_delivered / total_sent × 100` | Percentage + progress bar |
| Open Rate | `total_opened / total_delivered × 100` | Percentage + progress bar |
| Read Rate | `total_read / total_opened × 100` | Percentage + progress bar |
| Click Rate | `total_clicked / total_read × 100` | Percentage + progress bar |
| Failure Rate | `total_failed / total_sent × 100` | Percentage (red) |

### Delivery Funnel Visualization

A horizontal bar chart showing the cascade:
```
Sent       ████████████████████████████████████  489  (100%)
Delivered  ████████████████████████████████      425  (86.9%)
Opened     █████████████████████████             287  (58.7%)
Read       ██████████████████                    198  (40.5%)
Clicked    ██████████                            112  (22.9%)
Failed     ████                                   64  (13.1%)
```

### Real-Time Updates

Campaign analytics should poll or use server-sent events to update as callbacks arrive from the Channel Service. For this scope:

- **Approach:** Poll `GET /api/campaigns/:id` every 3 seconds while campaign status is `sending`. Stop polling when status changes to `completed`.
- **Tradeoff:** Polling is simpler than WebSockets/SSE for a 1-day build. At scale, you'd use WebSockets for true real-time updates.

### AI-Generated Performance Summary

After campaign completion, the copilot service generates a natural language summary:

**Input to LLM:**
```json
{
  "campaignName": "Win-back: Churning Customers",
  "channel": "whatsapp",
  "stats": {
    "sent": 489, "delivered": 425, "opened": 287,
    "read": 198, "clicked": 112, "failed": 64
  }
}
```

**Output:**
> "Your Win-back campaign reached 489 customers via WhatsApp. With an 87% delivery rate and 23% click-through, this outperforms typical re-engagement campaigns. The 13% failure rate suggests some phone numbers may be outdated — consider running a data hygiene pass. Top suggestion: try an A/B test with a shorter message next time."

---

## 20. Deployment Architecture

### Stack

| Component | Platform | Rationale |
|---|---|---|
| **CRM Frontend** | Vercel | Zero-config Next.js deploys, edge functions, global CDN, free tier |
| **CRM Backend** | Railway / Render | Easy Python/FastAPI deploys, Dockerfile support, free tier |
| **Channel Service** | Railway / Render | Same platform, separate FastAPI service |
| **Database** | Neon (Serverless PostgreSQL) | Serverless scaling, branching for dev/staging, generous free tier, connection pooling built-in |

### Deployment Topology

```
┌──────────────────────────────────────────────────────────────────┐
│                          INTERNET                                │
│                                                                  │
│  User Browser ──────► Vercel (Next.js 15 SSR + CDN)             │
│                              │                                   │
│                              │ API calls (fetch to backend)      │
│                              ▼                                   │
│                     Railway (CRM Backend)                        │
│                        ├── FastAPI + uvicorn                     │
│                        ├── SQLAlchemy 2.0 (async)                │
│                        └── Neon PostgreSQL (serverless)          │
│                              │                                   │
│                              │ HTTP POST /api/send (httpx)       │
│                              ▼                                   │
│                     Railway (Channel Service)                    │
│                        ├── FastAPI + uvicorn                     │
│                        └── Simulation Engine (asyncio)           │
│                              │                                   │
│                              │ HTTP POST /api/receipts           │
│                              │ (callback via httpx)              │
│                              ▼                                   │
│                     Railway (CRM Backend)                        │
│                        └── Receipt Handler                       │
└──────────────────────────────────────────────────────────────────┘
```

### Environment Variables

| Variable | Service | Description |
|---|---|---|
| `DATABASE_URL` | CRM Backend | Neon PostgreSQL connection string (pooled) |
| `GROQ_API_KEY` | CRM Backend | For AI copilot (Groq inference) |
| `CHANNEL_SERVICE_URL` | CRM Backend | URL of the Channel Service |
| `CRM_CALLBACK_URL` | Channel Service | URL for delivery receipts |
| `PORT` | Both backend services | Service port (default: 8000) |
| `ENVIRONMENT` | Both backend services | `production` or `development` |
| `NEXT_PUBLIC_API_URL` | Frontend | CRM Backend base URL for client-side fetch |

### Seed Data

On first boot (or via a `/api/seed` endpoint), the CRM backend generates:
- **~2,000 customers** with realistic Indian names, cities (Mumbai, Delhi, Bangalore, Pune, Chennai, Hyderabad, Kolkata, Jaipur), email addresses, phone numbers
- **~8,000 orders** distributed across customers with realistic patterns (some customers buy frequently, most buy occasionally, power-law distribution)
- **Products** from a beauty brand catalog (Serums, Moisturizers, Sunscreens, Toners, Face Masks, Lip Balms — with realistic prices ₹400–₹3,500)
- **3-4 pre-built segments** to demonstrate immediately (High-Value, Churning, New, City-based)

---

## 21. Scalability Considerations

> The assignment asks for explicit scale assumptions. Here's the honest framing:

### Current Scale (Demo)

| Dimension | Value |
|---|---|
| Customers | ~2,000 |
| Orders | ~8,000 |
| Campaigns | ~10–20 during demo |
| Max campaign size | ~500 recipients |
| Concurrent users | 1 |

### What Would Change at 100x Scale (200K customers)

| Concern | Current Approach | At-Scale Approach |
|---|---|---|
| **Segmentation queries** | Direct SQL on `customers` table | Pre-computed materialized views, background segment refresh |
| **Campaign fan-out** | Sequential HTTP calls to Channel Service | Message queue (Redis/SQS) with worker pool for batch processing |
| **Receipt callbacks** | Direct DB writes per callback | Buffer callbacks in Redis, batch-write to DB every 1s |
| **Campaign stats** | Denormalized counters with per-callback updates | Redis counters with periodic DB sync |
| **Real-time updates** | Polling every 3s | WebSocket/SSE with pub-sub (Redis) |
| **AI copilot** | Per-request LLM calls | Cached common queries, streaming responses, rate limiting |
| **Database** | Single PostgreSQL instance | Read replicas for analytics, connection pooling (PgBouncer) |

### What Would Change at 10,000x Scale (20M customers)

At this scale, the architecture needs fundamental changes:
- **Segmentation:** Move to a columnar store (ClickHouse) or pre-computed segment membership tables
- **Campaign execution:** Distributed job queue with rate limiting per channel
- **Analytics:** Separate OLAP pipeline (ClickHouse or BigQuery)
- **Channel Service:** Horizontal scaling with load balancer, circuit breakers

> **Key insight for the evaluator:** I'm not building for 20M customers. I'm building for 2K customers with an architecture that has clear, documented extension points for scale. The data model and API contracts are designed to be scale-aware without over-engineering the implementation.

---

## 22. Tradeoffs

### Deliberate Tradeoffs Made

| Decision | What I Chose | What I Didn't Choose | Why |
|---|---|---|---|
| **AI approach** | Copilot sidebar (assists marketer) | Full autonomous agent | Marketer stays in control; easier to demo and debug; more trustworthy |
| **Database** | PostgreSQL (Neon) | MongoDB / Supabase | Relational integrity matters for CRM data; Neon gives serverless scaling + branching; JSONB gives flexibility where needed |
| **Backend framework** | FastAPI (Python) | Django / Flask | Async-native, auto-generated OpenAPI docs, Pydantic validation built-in, high performance for callback-heavy architecture |
| **Frontend framework** | Next.js 15 (App Router) | Vite + React Router | Server components, file-based routing, optimized deploys on Vercel, TypeScript-first |
| **State management** | TanStack Query (server state) | Redux/Zustand | Most state is server-derived; TanStack Query handles caching, refetching, loading states |
| **Polling for updates** | 3-second poll | WebSockets/SSE | Simpler to implement in 1 day; sufficient for demo scale |
| **Segment evaluation** | Dynamic SQLAlchemy filters at query time | Pre-computed membership | Simpler; fast enough at 2K customers; easier to keep in sync |
| **Channel Service** | Same tech stack (FastAPI) | Different language/framework | Consistency reduces cognitive load; demonstrates service boundary, not polyglot |
| **Auth** | None (single-user demo) | JWT/OAuth | Not in scope; would add complexity without demonstrating CRM skills |
| **Message personalization** | `{{name}}` template variable | Full template engine (Jinja2) | One variable demonstrates the concept; a full engine is scope creep |
| **LLM model** | Groq (llama-3.3-70b-versatile) | OpenAI GPT-4o / Claude | Ultra-fast inference (~10x faster), free tier, supports tool calling, OpenAI-compatible API |
| **Styling** | Tailwind CSS + shadcn/ui | Vanilla CSS / Chakra UI | Rapid iteration with utility classes; shadcn gives accessible, high-quality components that live in your codebase |

### What I Consciously Chose NOT to Build

| Feature | Why Not |
|---|---|
| **Multi-brand / multi-tenant** | Out of scope; would require auth, org management, data isolation |
| **A/B testing** | Great feature but adds significant complexity to campaign model |
| **Scheduling campaigns** | Nice-to-have but not core to demonstrating the delivery lifecycle |
| **Template library** | Would be important in production but is UI chrome, not architecture |
| **Webhook management UI** | The callback URL is configured via environment variable |
| **User authentication** | Single-user demo; auth is table-stakes, not differentiating |
| **Rate limiting** | Would be critical in production; not meaningful at demo scale |

---

## 23. Future Improvements

### Short-term (Week 2-4 if this were a real product)

| Improvement | Impact |
|---|---|
| **Campaign scheduling** | Let marketers schedule sends for optimal times |
| **A/B message testing** | Split audience, test two messages, auto-select winner |
| **Segment auto-refresh** | Background job to keep audience counts current |
| **Template library** | Save and reuse message templates |
| **Batch data import** | CSV upload for customers and orders |

### Medium-term (Month 2-3)

| Improvement | Impact |
|---|---|
| **Multi-channel campaigns** | Send same campaign across multiple channels with fallback |
| **Customer journey builder** | Visual workflow: trigger → wait → branch → send |
| **Cohort analysis** | Compare segment behavior over time |
| **Revenue attribution** | Track orders that came from a campaign (conversion tracking) |
| **WebSocket real-time updates** | Replace polling with push-based updates |

### Long-term (Quarter 2+)

| Improvement | Impact |
|---|---|
| **Predictive churn scoring** | ML model predicts churn probability per customer |
| **Send-time optimization** | AI picks the optimal time to send per recipient |
| **Channel preference learning** | AI learns which channel each customer responds to best |
| **Autonomous campaign agent** | AI proposes, schedules, and runs campaigns with minimal oversight |
| **Multi-tenant architecture** | Support multiple brands on one platform |

---

## 24. Walkthrough Demo Flow

> This is the suggested script for the 5-6 minute walkthrough video.

### Section 1: Product Intro (~30 seconds)

**Script:**
> "Hi, I'm [Name]. I built Reach — an AI-native mini CRM that helps D2C brands reach their shoppers. The core insight behind Reach is that marketers shouldn't have to choose between powerful tools and easy tools. With Reach, you get a polished visual dashboard for full control, plus an AI copilot that can do the heavy lifting — from finding the right audience to drafting the perfect message."

**Show:** Dashboard with stats, AI insight card, copilot sidebar.

### Section 2: Functional Demo (~90 seconds)

**Flow:**

1. **Show customer data** (10s)
   - Navigate to Customers page, scroll through table, click into one customer profile
   - Point out order history and communication history

2. **Create a segment with AI** (25s)
   - Open copilot, type: "Find me customers who spent over ₹5000 but haven't ordered in 60 days"
   - Show copilot building the segment, display audience count
   - Save the segment

3. **Create a campaign** (30s)
   - From copilot: "Send them a WhatsApp win-back message with a 20% discount"
   - Show copilot drafting the message
   - Edit the message slightly in the composer
   - Preview and send

4. **Watch delivery analytics** (25s)
   - Navigate to campaign detail
   - Show delivery funnel updating in real-time as callbacks arrive
   - Show AI-generated performance summary

### Section 3: Technical Architecture (~60 seconds)

**Show:** Architecture diagram (prepare as an image or draw live)

**Script:**
> "Reach is two decoupled services — both FastAPI. The CRM service handles everything — data, segmentation, campaigns, and the AI copilot. The Channel Service is a separate microservice that simulates message delivery with realistic probability profiles per channel. They communicate via HTTP — the CRM pushes send requests using httpx, and the Channel Service calls back with delivery status updates asynchronously. The AI copilot uses Groq's ultra-fast inference with Llama 3.3 and tool calling to execute CRM actions — it's not just a chatbot, it's wired into the same APIs the dashboard uses."

### Section 4: Code Walkthrough (~60 seconds)

**Highlight:**
1. **Segment rule engine** — show how JSON rules translate to SQL
2. **Channel Service simulation** — show the probability cascade and callback logic
3. **Copilot function calling** — show the tool definitions and dispatch logic
4. **Receipt handler** — show idempotent status advancement

### Section 5: AI-Native Workflow (~60 seconds)

**Script:**
> "I used AI throughout the build process. [Show specific examples — cursor prompts, code generation, debugging sessions]. The key was directing AI with clear context — I'd describe the data model, the API contract, and the behavior I wanted, then review and iterate on the output. I treated AI as a pair programmer, not an autopilot."

---

## Appendix A: Seed Data Specification

### Customer Generation Rules

| Field | Generation Logic |
|---|---|
| `name` | Random from curated list of 200 Indian first + last names |
| `email` | `{firstname}.{lastname}@{gmail/yahoo/outlook}.com` |
| `phone` | `+91-{random 10 digits}` |
| `city` | Weighted random: Mumbai (20%), Delhi (18%), Bangalore (15%), Pune (12%), Chennai (10%), Hyderabad (10%), Kolkata (8%), Jaipur (7%) |

### Order Generation Rules

| Rule | Logic |
|---|---|
| Orders per customer | Power-law: 70% have 1-3 orders, 20% have 4-8, 10% have 9-15 |
| Order date | Random within last 365 days, weighted toward recent |
| Items per order | 1-4 items from product catalog |
| Product catalog | ~15 beauty products, ₹400–₹3,500 each |

### Pre-built Segments

| Name | Rules |
|---|---|
| 🏆 High-Value Customers | `total_spend >= 8000` |
| 😴 Churning (60+ days inactive) | `last_order_date not_within_days 60` |
| 🆕 New Customers (last 30 days) | `created_at within_days 30` |
| 🏙️ Mumbai Shoppers | `city eq Mumbai` |

---

## Appendix B: Risk Register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Groq API rate limits during demo | Low | High | Groq free tier is generous; cache common copilot queries; have fallback static responses |
| Channel Service overwhelmed by large campaign | Medium | Medium | Add asyncio.Semaphore (max 50 concurrent simulations) |
| Neon cold start latency | Low | Medium | Use connection pooling; keep-alive queries on startup |
| Database seed takes too long | Low | Low | Use SQLAlchemy bulk_insert_mappings; import in < 5s |
| LLM generates incorrect segment rules | Medium | Medium | Validate rules via Pydantic model against known field names/operators before executing |
| Callback ordering issues | Medium | Low | Forward-only status advancement; idempotent handler |

---

*This PRD was prepared by a Staff PM to enable a 1-day full-stack implementation. Every design decision optimizes for **demonstrable depth over breadth** — the submission should feel like a polished product with genuine AI integration, not a feature checklist.*
