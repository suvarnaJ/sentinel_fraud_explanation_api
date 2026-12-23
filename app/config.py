from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SENTINEL Fraud Explanation API"
    demo_mode: bool = True

    supabase_url: str = ""
    supabase_key: str = ""
    supabase_transactions_table: str = "transactions"
    supabase_features_table: str = "features"

    neo4j_uri: str = ""
    neo4j_username: str = "neo4j"
    neo4j_password: str = ""
    neo4j_database: str = "neo4j"

    qdrant_url: str = ""
    qdrant_api_key: str = ""
    qdrant_collection: str = "sentinel_documents"

    embedding_url: str = ""
    embedding_api_key: str = ""
    embedding_model: str = "gemini-embedding-2"
    embedding_dimensions: int = 3072

    llm_base_url: str = ""
    llm_api_key: str = ""
    llm_model: str = ""
    llm_timeout_seconds: int = 45

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
