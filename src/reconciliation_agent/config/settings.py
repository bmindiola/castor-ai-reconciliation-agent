from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}

    # Application
    app_env: str = Field(default="development")
    log_level: str = Field(default="INFO")
    api_port: int = Field(default=8000)

    # OpenAI
    openai_api_key: str = Field(default="")

    # Azure OpenAI
    azure_openai_api_key: str = Field(default="")
    azure_openai_endpoint: str = Field(default="")
    azure_openai_deployment: str = Field(default="gpt-4o")
    azure_openai_api_version: str = Field(default="2024-10-21")

    # ChromaDB
    chroma_persist_directory: str = Field(default="./data/chroma_db")

    # Security
    max_prompt_length: int = Field(default=2000)
    rate_limit_rpm: int = Field(default=30)

    # Agent
    max_agent_iterations: int = Field(default=10)
    llm_temperature: float = Field(default=0.0)
    llm_model: str = Field(default="gpt-4o")

    @property
    def use_azure(self) -> bool:
        return bool(self.azure_openai_api_key and self.azure_openai_endpoint)


def get_settings() -> Settings:
    return Settings()
