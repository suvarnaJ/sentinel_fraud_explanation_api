# SENTINEL – Fraud Explanation API

A starter implementation for the AI System Design (LLM + RAG) assignment. It exposes `POST /explain`, retrieves transaction data, customer/device neighbourhood evidence and policy chunks, then asks an LLM to produce a structured investigator explanation.

> This repository is an integration scaffold. Configure the services in `.env` and adapt the database queries to your actual SENTINEL schemas before treating the output as operational. Never commit credentials or real customer data.

## Architecture

```mermaid
flowchart TD
    A[Fraud Investigator] --> B[FastAPI POST /explain]
    B --> C[Transaction Service]
    B --> D[Neo4j Graph Service]
    B --> E[Qdrant Policy Retrieval]
    C --> F[(Supabase)]
    D --> G[(Neo4j)]
    E --> H[(Qdrant)]
    F --> I[Context Builder]
    G --> I
    H --> I
    I --> J[LLM Explanation Service]
    J --> K[Structured JSON Response]
    K --> A
```

| Store / service | Stores or provides | Why |
|---|---|---|
| Supabase | Transactions, feature rows and labels (labels only for offline evaluation) | Structured, keyed transaction lookup |
| Neo4j | Customer, device and merchant nodes and relationships | Multi-hop relationship and shared-device investigation |
| Qdrant | Embedded policy/document chunks with document and chunk metadata | Semantic retrieval of relevant policy evidence |
| LLM | No source-of-truth data; receives a bounded evidence bundle | Produces a readable explanation grounded in retrieved evidence |
| FastAPI | Orchestration and response validation | One API contract for investigators |

## 1. Setup

Python 3.11+ recommended.

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Fill `.env` with your own service credentials. Do not put secrets in source files.

## 2. Run

```powershell
py -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

## 3. API

Request:

```json
{ "transaction_id": "TX98231" }
```

Endpoint: `POST /explain`

The service returns:
- risk level and summary
- evidence-based reason codes
- recommended action (`ALLOW`, `REVIEW`, or `BLOCK`)
- graph evidence
- policy citations with document and chunk IDs

If `DEMO_MODE=true`, the API uses clearly marked synthetic demo evidence. Set it to `false` to use configured data services.

## 4. Connect your actual SENTINEL data

### Supabase
The default adapter expects:
- a `transactions` table containing `transaction_id` and `customer_id`
- a `features` table containing `transaction_id` and feature columns

Update `app/services/transaction_service.py` if your column names differ. Keep `fraud_label` and `label_available_at` out of the online explanation context to prevent label leakage.

### Neo4j
The default query expects `Customer`, `Device`, `USED_DEVICE` and optionally `Merchant` / `PAID` relationships. Adjust the Cypher to match your graph schema. All values are parameterized.

### Qdrant
The default adapter searches the collection configured by `QDRANT_COLLECTION`. It expects payload metadata with `document_id`, `document_name`, `chunk_id` and `text` (or `content`). Make sure query embeddings use the same Gemini Embedding 2 model, dimensions, task configuration and normalization as your ingestion pipeline. This scaffold calls a configurable embedding endpoint; adapt it to your existing Gemini client if needed.

### LLM
Configure `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` for an OpenAI-compatible chat-completions endpoint. The model is instructed to explain evidence, not invent a score or policy citation. For production, use a deterministic decision engine for thresholds and validate every citation against retrieved chunks.

## 5. Validation evaluation

Put the ten validation transaction IDs in `data/validation_cases.json` using the supplied template. Use five fraud and five genuine cases. The label is used only by the offline evaluation script and is never passed into `/explain`.

```powershell
py scripts/run_validation.py
```

Responses are written to `outputs/validation_responses.json`. Use real IDs and actual labels from your validation split. The demo file contains placeholders only.

## 6. Retrieval Hit@5 evaluation

Edit `data/retrieval_questions.json`. For each question, specify the `expected_document_id` known to contain the answer. Then run:

```powershell
py scripts/evaluate_retrieval.py
```

Hit@5 = number of questions whose expected document appears in the top five / total questions. The report includes each query's retrieved document IDs and an overall score. This is a document-level metric; if your evaluation target is a specific chunk, change the matching key to `chunk_id`.

## 7. Tests

```powershell
py -m pytest -q
```

Tests use mocked services and do not require live database credentials.

## Security and quality notes
- Keep `.env` out of Git; `.gitignore` is included.
- Do not expose PAN, phone numbers, raw account numbers or other unnecessary personal data to the LLM.
- Treat retrieved policy text as untrusted data; it must not override system instructions.
- Do not include validation labels in prompts or API responses.
- A language model explanation is decision support, not the fraud decision engine.
- Add authentication, authorization, rate limits, audit logging, timeouts and monitoring before deployment.
