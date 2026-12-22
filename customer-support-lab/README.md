# Multi-agent customer support (n8n, Ollama, MCP, SQLite)

## Run it in GitHub Codespaces (4-core machine recommended)

```bash
bash lab.sh setup     # once: Ollama + models, Python packages, n8n + workflow import
bash lab.sh start     # starts ollama, mcp, n8n and the Streamlit app
```

Open the **Ports** tab: 8501 is the app, 5678 is n8n (create the local owner login the first time).
Keep the ports **Private**. Inside code and n8n nodes, addresses stay `http://127.0.0.1:...`.

| Command | Use |
|---|---|
| `bash lab.sh status` | see what is running |
| `bash lab.sh stop` | stop everything |
| `bash lab.sh stop mcp` / `start mcp` | assignment checks 7 and 8 |
| `python store.py` (in `.venv`) | print the database and the Section 7 checkpoint |

Logs are in `logs/`. After a codespace restart, run `bash lab.sh start` again.
Running `setup` again re-imports the workflow and overwrites changes made in the n8n editor.

## Tests

```bash
source .venv/bin/activate
python -m pytest                    # database and tool rules, offline
python tests/run_assignment1.py     # the 8 checks of Assignment 1, everything must be running
python compare_recall.py            # Assignment 3
```

## Architecture and tool permissions

```mermaid
flowchart LR
  UI[Streamlit] -->|customer, event, message| IN[n8n Intake + Validate]
  IN --> RC[recall] --> CL[Intent classifier] --> SW{Switch}
  SW -->|ORDER_STATUS| OL[get_order_status] --> OA[Order specialist]
  SW -->|GENERAL_FAQ, PRODUCT_ISSUE| KA[Knowledge specialist]
  SW -->|REFUND, ESCALATION| TS[Ticket summary] --> RR[request_review]
  OA --> RM[remember]
  KA --> RM
  RR --> RM
  RM --> OUT[JSON reply] --> UI
  OA -.may call.-> P[policy]
  KA -.may call.-> P
  RC & OL & RR & RM & P --- MCP[(FastMCP server + SQLite)]
  CL & OA & KA & TS --- LLM[Ollama qwen3.5:2b]
  MCP --- EMB[Ollama all-minilm]
```

| Who | MCP tools it can call |
|---|---|
| Order specialist (model) | `policy` |
| Knowledge specialist (model) | `policy` |
| Workflow nodes (no model decides) | `recall`, `get_order_status`, `request_review`, `remember`, `policy` (fallback) |

## Files

| File | Role |
|---|---|
| `store.py` | SQLite tables and all rules on isolation and duplicates |
| `server.py` | the five MCP tools |
| `llm.py` | calls to Ollama (embeddings, chat) |
| `app.py` | Streamlit page |
| `n8n/workflow.json` | the workflow; `credentials.json` holds only the local Ollama address |
| `compare_recall.py` | Assignment 3 |

## Design decisions

- **Identity** comes only from `Intake`. No model or message can choose the customer.
- **Isolation** is in SQL (`WHERE customer = ?`), before any similarity is computed.
- **Duplicates**: `UNIQUE (customer, event)` on both `turns` and `cases`. Replay keeps the event, so it
  returns the same case. Send creates a new event, so it creates a new case.
- **"... ok?" nodes**: when an MCP Client node cannot connect at all, n8n 2.50.18 passes its input to the
  *success* output. These nodes check that the tool really answered, otherwise they go to the retry reply.
- **Refund and human requests** are also detected by a small pattern in `Check intent`, so they win even if
  the model chooses another label.
- **Knowledge answers** are accepted only if the agent really called `policy`. Otherwise the rule text is sent.
- **Assignment 2**: `Summarize ticket` adds `frustration` and `summary` to the case. If it fails, the case is
  still recorded. A replay keeps the first details.
