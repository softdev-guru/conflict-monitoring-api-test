from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    database_url: str = 'sqlite:///./app.db'

    jwt_secret_key: str = 'change-me'
    jwt_algorithm: str = 'HS256'
    jwt_access_token_expire_minutes: int = 60

    first_admin_email: str = 'admin@test.com'
    first_admin_password: str = 'superadmin123'

    csv_path: str = './data/sample_data.csv'

    celery_broker_url: str = 'redis://localhost:6379/0'
    celery_result_backend: str = 'redis://localhost:6379/0'


settings = Settings()
