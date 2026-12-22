from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "sqlite:///./raizes.db"
    jwt_secret: str = "troque-este-segredo-longo-antes-de-publicar-a-api"
    jwt_expire_minutes: int = 60
    jwt_refresh_expire_minutes: int = 10080
    seed_on_startup: bool = True
    app_name: str = "Raízes do Nordeste API"
    app_version: str = "1.9"
    aluno_nome: str = "Priscila Pereira Lima Costa"
    aluno_ru: str = "5327111"


settings = Settings()
