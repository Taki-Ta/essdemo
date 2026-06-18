from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "ESS Demo API"
    app_version: str = "1.0.0"
    api_prefix: str = "/api"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    database_url: str = "sqlite:///./essdemo.db"


settings = Settings()
