from app.config import settings


async def get_customer_neighbourhood(customer_id: str | None) -> dict:
    if not customer_id:
        return {"available": False, "reason": "No customer_id in transaction"}

    if settings.demo_mode:
        return {
            "available": True,
            "shared_device": True,
            "connected_customer_count": 4,
            "device_count": 1,
            "note": "Synthetic demo graph evidence; replace with live Neo4j results."
        }

    if not all([settings.neo4j_uri, settings.neo4j_password]):
        raise RuntimeError("Neo4j credentials are not configured")

    from neo4j import GraphDatabase
    query = '''
    MATCH (c:Customer {customer_id: $customer_id})
    OPTIONAL MATCH (c)-[:USED_DEVICE]->(d:Device)
    OPTIONAL MATCH (other:Customer)-[:USED_DEVICE]->(d)
    WHERE other.customer_id <> c.customer_id
    RETURN
      count(DISTINCT d) AS device_count,
      count(DISTINCT other) AS connected_customer_count,
      collect(DISTINCT d.device_id) AS device_ids
    '''
    driver = GraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_username, settings.neo4j_password)
    )
    try:
        with driver.session(database=settings.neo4j_database) as session:
            record = session.run(query, customer_id=customer_id).single()
            if not record:
                return {"available": True, "device_count": 0, "connected_customer_count": 0}
            count = record["connected_customer_count"] or 0
            return {
                "available": True,
                "device_count": record["device_count"] or 0,
                "connected_customer_count": count,
                "shared_device": count > 0,
                "device_ids": record["device_ids"] or []
            }
    finally:
        driver.close()
