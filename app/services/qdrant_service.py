from app.config import settings


async def _embed_query(text: str) -> list[float]:
    if not settings.embedding_url:
        raise RuntimeError("EMBEDDING_URL is not configured")
    import httpx
    headers = {"Content-Type": "application/json"}
    if settings.embedding_api_key:
        headers["Authorization"] = f"Bearer {settings.embedding_api_key}"
    payload = {
        "model": settings.embedding_model,
        "input": text,
        "dimensions": settings.embedding_dimensions
    }
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(settings.embedding_url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
    # Adapt this extraction to the exact response shape from your Gemini embedding gateway.
    if "data" in data and data["data"]:
        return data["data"][0]["embedding"]
    if "embedding" in data:
        return data["embedding"]
    raise RuntimeError("Embedding response did not contain an embedding vector")


async def retrieve_policy_chunks(transaction: dict, top_k: int = 5) -> list[dict]:
    query_text = (
        "Fraud investigation policy for payment transaction. "
        f"Payment mode: {transaction.get('payment_mode', 'unknown')}. "
        f"Amount: {transaction.get('amount', 'unknown')}. "
        f"New device: {transaction.get('new_device', 'unknown')}. "
        f"Velocity in one hour: {transaction.get('velocity_1h', 'unknown')}. "
        f"Distance km: {transaction.get('distance_km', 'unknown')}."
    )

    if settings.demo_mode:
        return [{
            "document_id": "DEMO_DOC_001",
            "document_name": "DEMO_POLICY_NOT_REAL",
            "chunk_id": "DEMO_CHUNK_001",
            "text": "Synthetic placeholder policy text. Replace demo mode with real Qdrant retrieval.",
            "score": 0.99
        }]

    from qdrant_client import QdrantClient
    vector = await _embed_query(query_text)
    client = QdrantClient(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key or None
    )
    results = client.query_points(
        collection_name=settings.qdrant_collection,
        query=vector,
        limit=top_k,
        with_payload=True
    ).points

    chunks = []
    for point in results:
        payload = point.payload or {}
        chunks.append({
            "document_id": payload.get("document_id"),
            "document_name": payload.get("document_name") or payload.get("source"),
            "chunk_id": payload.get("chunk_id") or str(point.id),
            "text": payload.get("text") or payload.get("content") or "",
            "score": float(point.score) if point.score is not None else None
        })
    return chunks
