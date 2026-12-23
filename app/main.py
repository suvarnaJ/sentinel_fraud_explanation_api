from fastapi import FastAPI, HTTPException
from app.schemas.explanation import ExplainRequest, ExplainResponse
from app.services.transaction_service import get_transaction_context
from app.services.neo4j_service import get_customer_neighbourhood
from app.services.qdrant_service import retrieve_policy_chunks
from app.services.llm_service import generate_explanation
from app.config import settings

app = FastAPI(title=settings.app_name, version="1.0.0")


@app.get("/")
def health():
    return {"status": "healthy", "service": settings.app_name}


@app.post("/explain", response_model=ExplainResponse)
async def explain(request: ExplainRequest):
    try:
        transaction = await get_transaction_context(request.transaction_id)
        if not transaction:
            raise HTTPException(status_code=404, detail="Transaction not found")

        customer_id = transaction.get("customer_id")
        graph = await get_customer_neighbourhood(customer_id) if customer_id else {}
        policies = await retrieve_policy_chunks(transaction, top_k=5)

        result = await generate_explanation(
            transaction=transaction,
            graph_context=graph,
            policy_chunks=policies,
        )
        result["transaction_id"] = request.transaction_id
        result["graph_evidence"] = graph
        result["policy_citations"] = [
            {
                "document_id": p.get("document_id"),
                "document": p.get("document_name"),
                "chunk_id": p.get("chunk_id"),
                "relevance_score": p.get("score"),
            }
            for p in policies
        ]
        return result
    except HTTPException:
        raise
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Explanation service failed") from exc
