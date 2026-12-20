"""
Configurações centrais do sistema.
Carrega variáveis de ambiente e define padrões.
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Configurações do sistema carregadas do .env"""

    # ============================================
    # APIs de LLM
    # ============================================
    openai_api_key: Optional[str] = Field(default=None)
    openai_api_base: str = Field(default="https://api.openai.com/v1")
    groq_api_key: Optional[str] = Field(default=None)
    huggingface_api_key: Optional[str] = Field(default=None)

    # ============================================
    # Coleta de Dados
    # ============================================
    twitter_bearer_token: Optional[str] = Field(default=None)
    twitter_api_key: Optional[str] = Field(default=None)
    twitter_api_secret: Optional[str] = Field(default=None)
    google_api_key: Optional[str] = Field(default=None)
    google_cx: Optional[str] = Field(default=None)

    # ============================================
    # Banco de Dados
    # ============================================
    database_url: str = Field(
        default="sqlite:///./sentimentos.db",
        env="DATABASE_URL"
    )

    # ============================================
    # Redis
    # ============================================
    redis_url: str = Field(default="redis://localhost:6379/0")

    # ============================================
    # Configurações da API
    # ============================================
    api_host: str = "127.0.0.1"
    api_port: int = Field(default=8000)
    debug: bool = Field(default=False)
    secret_key: str = Field(default="secret-key-change-in-production")

    # JWT
    jwt_secret_key: Optional[str] = None
    jwt_algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=30)

    # ============================================
    # Configurações de Modelos
    # ============================================
    default_model: str = Field(default="vader")
    use_model_cache: bool = Field(default=True)
    model_cache_dir: str = Field(default="./models/cache")
    use_quantization: bool = Field(default=False)

    # ============================================
    # Processamento
    # ============================================
    max_batch_size: int = Field(default=100)
    max_text_length: int = Field(default=512)
    enable_async_processing: bool = Field(default=True)

    # ============================================
    # Logging
    # ============================================
    log_level: str = Field(default="INFO")
    log_file: str = Field(default="./logs/sistema.log")

    # ============================================
    # Dashboard
    # ============================================
    dashboard_host: str = "127.0.0.1"
    dashboard_port: int = Field(default=8050)

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
        "extra": "ignore",
    }


# Instância global das configurações
settings = Settings()


def get_settings() -> Settings:
    """Retorna as configurações do sistema (útil para injeção de dependência)"""
    return settings