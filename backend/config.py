from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    model_config = SettingsConfigDict(env_file='.env', case_sensitive=False)
    
    # Database URLs
    DATABASE_URL: str = Field(default="postgresql://odisha:odisha123@localhost:5432/odisha_db", description="PostgreSQL connection string")
    MONGODB_URL: str = Field(default="mongodb://localhost:27017/odisha_db", description="MongoDB connection string")
    REDIS_URL: str = Field(default="redis://localhost:6379/0", description="Redis connection string")
    RABBITMQ_URL: str = Field(default="amqp://odisha:odisha123@localhost:5672/", description="RabbitMQ connection string")
    
    # Database Connection Pool Configuration
    DB_POOL_SIZE: int = Field(default=5, description="Database connection pool size (5 for dev, 20 for prod)")
    DB_MAX_OVERFLOW: int = Field(default=10, description="Max overflow connections (10 for dev, 30 for prod)")
    DB_POOL_RECYCLE: int = Field(default=3600, description="Recycle connections after N seconds (prevents stale connections)")
    DB_POOL_TIMEOUT: int = Field(default=30, description="Timeout for acquiring connection from pool")
    ENABLE_QUERY_LOGGING: bool = Field(default=False, description="Enable slow query logging (>500ms)")
    
    # JWT Configuration
    JWT_SECRET_KEY: str = Field(default="dev-secret-key-change-in-production", description="Secret key for JWT signing")
    JWT_ALGORITHM: str = Field(default="HS256", description="JWT signing algorithm")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, description="Access token expiration time in minutes")
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, description="Refresh token expiration time in days")
    
    # Aliases for backward compatibility
    @property
    def SECRET_KEY(self) -> str:
        return self.JWT_SECRET_KEY
    
    @property
    def ALGORITHM(self) -> str:
        return self.JWT_ALGORITHM
    
    # External API Keys
    OPENAI_API_KEY: str = Field(default="", description="OpenAI API key for GPT-4")
    OPENAI_MODEL: str = Field(default="gpt-3.5-turbo", description="OpenAI model to use (gpt-4 or gpt-3.5-turbo)")
    OPENAI_MAX_TOKENS: int = Field(default=500, description="Max tokens for OpenAI responses")
    AWS_ACCESS_KEY_ID: str = Field(default="", description="AWS access key")
    AWS_SECRET_ACCESS_KEY: str = Field(default="", description="AWS secret key")
    AWS_REGION: str = Field(default="ap-south-1", description="AWS region")
    AWS_S3_BUCKET: str = Field(default="odisha-resumes", description="S3 bucket name for resumes")
    AWS_S3_MODELS_BUCKET: str = Field(default="odisha-ml-models", description="S3 bucket name for ML models")
    
    # SendGrid Email Configuration
    SENDGRID_API_KEY: str = Field(default="", description="SendGrid API key for transactional emails")
    SENDGRID_FROM_EMAIL: str = Field(default="noreply@odisha.com", description="From email address for notifications")
    SENDGRID_FROM_NAME: str = Field(default="O-Disha Platform", description="From name for emails")
    
    # Socket.io Configuration
    SOCKETIO_CORS_ORIGINS: str = Field(default="http://localhost:3000", description="Allowed origins for Socket.io connections")
    SOCKETIO_PING_TIMEOUT: int = Field(default=60, description="Socket.io ping timeout in seconds")
    SOCKETIO_PING_INTERVAL: int = Field(default=25, description="Socket.io ping interval in seconds")
    
    # Frontend Configuration
    FRONTEND_BASE_URL: str = Field(default="http://localhost:3000", description="Frontend base URL for email links and redirects")
    
    # MLflow Configuration
    MLFLOW_TRACKING_URI: str = Field(default="sqlite:///mlruns.db", description="MLflow tracking server URI")
    MLFLOW_S3_ENDPOINT_URL: str = Field(default="", description="S3 endpoint for MLflow artifacts (optional)")
    MLFLOW_ARTIFACT_ROOT: str = Field(default="s3://odisha-ml-models/mlflow-artifacts", description="Root path for MLflow artifacts in S3")
    MLFLOW_MODEL_NAME: str = Field(default="CareerRecommender", description="Name of the registered MLflow model")
    MLFLOW_MODEL_STAGE: str = Field(default="Production", description="Stage to load models from (Production, Staging, etc.)")
    
    # Weaviate Configuration
    WEAVIATE_URL: str = Field(default="http://localhost:8080", description="Weaviate server URL")
    WEAVIATE_API_KEY: str = Field(default="", description="Weaviate API key (optional for local deployment)")
    WEAVIATE_STUDENT_INDEX: str = Field(default="StudentProfiles", description="Weaviate class/index name for student embeddings")
    WEAVIATE_JOB_INDEX: str = Field(default="JobPostings", description="Weaviate class/index name for job embeddings")
    EMBEDDING_MODEL: str = Field(default="sentence-transformers/all-mpnet-base-v2", description="Sentence-transformers model for embeddings (768-dim)")
    EMBEDDING_DIMENSION: int = Field(default=768, description="Embedding vector dimension")
    
    # GitHub API Configuration
    GITHUB_ACCESS_TOKEN: str = Field(default="", description="GitHub personal access token for API access (optional, increases rate limits)")
    GITHUB_API_RATE_LIMIT: int = Field(default=60, description="GitHub API rate limit per hour (60 for unauthenticated, 5000 for authenticated)")
    
    # Application Settings
    ENVIRONMENT: str = Field(default="development", description="Application environment")
    DEBUG: bool = Field(default=True, description="Debug mode")
    CORS_ORIGINS: str = Field(default="http://localhost:3000", description="Allowed CORS origins")
    API_PREFIX: str = Field(default="/api", description="API route prefix")
    
    # CDN Configuration
    CDN_URL: str = Field(default="", description="CDN URL for static assets (Cloudflare)")
    CDN_ENABLED: bool = Field(default=False, description="Whether CDN is enabled")
    
    @field_validator("CORS_ORIGINS", mode='before')
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from comma-separated string"""
        if isinstance(v, str):
            return v
        return ",".join(v) if isinstance(v, list) else v
    
    @field_validator("DATABASE_URL")
    @classmethod
    def validate_database_url(cls, v):
        """Validate PostgreSQL connection string format"""
        if not v.startswith("postgresql://"):
            raise ValueError("DATABASE_URL must start with postgresql://")
        return v
    
    def get_cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    def is_production(self) -> bool:
        """Check if running in production environment"""
        return self.ENVIRONMENT.lower() == "production"
    
    def get_async_database_url(self) -> str:
        """Get async database URL for SQLAlchemy"""
        return self.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")
    
    def get_mlflow_config(self) -> dict:
        """
        Get MLflow configuration.
        
        Returns:
            dict: MLflow configuration including tracking URI and artifact root
        """
        return {
            "tracking_uri": self.MLFLOW_TRACKING_URI,
            "artifact_root": self.MLFLOW_ARTIFACT_ROOT if self.AWS_ACCESS_KEY_ID else None,
            "model_name": self.MLFLOW_MODEL_NAME,
            "model_stage": self.MLFLOW_MODEL_STAGE
        }
    
    def get_mlflow_model_uri(self, version: str = None) -> str:
        """
        Get MLflow model URI for loading registered models.
        
        Usage examples:
            # Load production model:
            model_uri = settings.get_mlflow_model_uri()
            model = mlflow.pyfunc.load_model(model_uri)
            
            # Load specific version:
            model_uri = settings.get_mlflow_model_uri(version="2")
            model = mlflow.pyfunc.load_model(model_uri)
        
        Args:
            version: Optional model version number. If None, uses the stage.
            
        Returns:
            str: MLflow model URI (e.g., 'models:/CareerRecommender/Production')
        """
        if version:
            return f"models:/{self.MLFLOW_MODEL_NAME}/{version}"
        else:
            return f"models:/{self.MLFLOW_MODEL_NAME}/{self.MLFLOW_MODEL_STAGE}"


# Singleton settings instance
settings = Settings()

