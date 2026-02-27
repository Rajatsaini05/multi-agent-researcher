from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # LLM
    openai_api_key: str = Field(default="")
    anthropic_api_key: str = Field(default="")
    primary_llm_model: str = Field(default="gpt-4o")
    fallback_llm_model: str = Field(default="claude-3-5-sonnet-20241022")
    llm_temperature: float = Field(default=0.1)
    llm_max_tokens: int = Field(default=4096)

    # External APIs
    tavily_api_key: str = Field(default="")
    news_api_key: str = Field(default="")

    # Redis
    redis_url: str = Field(default="redis://localhost:6379")
    redis_job_ttl: int = Field(default=86400)

    # ChromaDB
    chroma_persist_dir: str = Field(default="./chroma_data")
    chroma_collection_name: str = Field(default="research_findings")

    # Embeddings
    embedding_model: str = Field(default="all-MiniLM-L6-v2")
    embedding_dimension: int = Field(default=384)

    # MCP Server
    mcp_server_host: str = Field(default="localhost")
    mcp_server_port: int = Field(default=8001)
    mcp_transport: str = Field(default="sse")

    # FastAPI App
    app_host: str = Field(default="0.0.0.0")
    app_port: int = Field(default=8000)
    app_debug: bool = Field(default=False)
    app_reload: bool = Field(default=False)

    # Research Config
    max_search_results: int = Field(default=10)
    max_agent_iterations: int = Field(default=15)
    chunk_size: int = Field(default=500)
    chunk_overlap: int = Field(default=50)
    reports_dir: str = Field(default="./reports")

    @property
    def mcp_server_url(self) -> str:
        return f"http://{self.mcp_server_host}:{self.mcp_server_port}"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()