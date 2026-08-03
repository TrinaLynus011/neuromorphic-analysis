import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=True, env="DEBUG")
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    API_V1_PREFIX: str = "/api/v1"
    
    # CORS Origins (Comma separated strings converted to list)
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    # Postgres configuration
    POSTGRES_USER: str = Field(default="admin", env="POSTGRES_USER")
    POSTGRES_PASSWORD: str = Field(default="supersecretpassword", env="POSTGRES_PASSWORD")
    POSTGRES_HOST: str = Field(default="localhost", env="POSTGRES_HOST")
    POSTGRES_PORT: int = Field(default=5432, env="POSTGRES_PORT")
    POSTGRES_DB: str = Field(default="neucareflow_db", env="POSTGRES_DB")
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://admin:supersecretpassword@localhost:5432/neucareflow_db",
        env="DATABASE_URL"
    )
    
    # Neo4j configuration
    NEO4J_URI: str = Field(default="bolt://localhost:7687", env="NEO4J_URI")
    NEO4J_USER: str = Field(default="neo4j", env="NEO4J_USER")
    NEO4J_PASSWORD: str = Field(default="supersecretpassword", env="NEO4J_PASSWORD")
    
    # Kafka configuration
    KAFKA_BROKERS: str = Field(default="localhost:29092", env="KAFKA_BROKERS")
    KAFKA_TOPIC_TELEMETRY: str = "patient-telemetry"
    KAFKA_TOPIC_PREDICTIONS: str = "patient-predictions"
    KAFKA_TOPIC_RECOMMENDATIONS: str = "patient-recommendations"

settings = Settings()
