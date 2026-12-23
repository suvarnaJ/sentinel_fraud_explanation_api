from app.config import settings

DEMO_TRANSACTION = {
    "transaction_id": "TX98231",
    "customer_id": "C1023",
    "merchant_id": "M205",
    "amount": 45000,
    "payment_mode": "UPI",
    "new_device": True,
    "velocity_1h": 8,
    "distance_km": 650,
}


async def get_transaction_context(transaction_id: str) -> dict | None:
    if settings.demo_mode:
        if transaction_id != DEMO_TRANSACTION["transaction_id"]:
            return None
        # Deliberately excludes fraud labels and label-availability timestamps.
        return dict(DEMO_TRANSACTION)

    if not settings.supabase_url or not settings.supabase_key:
        raise RuntimeError("Supabase credentials are not configured")

    from supabase import create_client
    client = create_client(settings.supabase_url, settings.supabase_key)

    tx_result = (
        client.table(settings.supabase_transactions_table)
        .select("*")
        .eq("transaction_id", transaction_id)
        .limit(1)
        .execute()
    )
    if not tx_result.data:
        return None

    tx = tx_result.data[0]
    feature_result = (
        client.table(settings.supabase_features_table)
        .select("*")
        .eq("transaction_id", transaction_id)
        .limit(1)
        .execute()
    )
    features = feature_result.data[0] if feature_result.data else {}
    # Explicitly strip target/label columns to avoid leakage.
    for key in ("fraud_label", "label", "investigator_verdict", "label_available_at"):
        tx.pop(key, None)
        features.pop(key, None)
    return {**tx, **features}
