from pydantic import BaseSettings, Field


class Settings(BaseSettings):
        app_name: str = "Inventory"
        root_path: str = "/"

        db_host: str = Field("db", env="POSTGRES_HOST")
        db_port: int = Field(5432, env="POSTGRES_PORT")
        db_user: str = Field("inventory", env="POSTGRES_USER")
        db_password: str = Field("inventory", env="POSTGRES_PASSWORD")
        db_name: str = Field("inventory", env="POSTGRES_DB")
        db_url_override: str | None = Field(None, env=("INVENTORY_DB_URL", "DATABASE_URL"))

        jwt_secret_key: str = Field("change-me", env="JWT_SECRET_KEY")
        jwt_algorithm: str = Field("HS256", env="JWT_ALGORITHM")
        access_token_expire_minutes: int = Field(30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
        refresh_token_expire_minutes: int = Field(60 * 24 * 30, env="REFRESH_TOKEN_EXPIRE_MINUTES")

        admin_create_enabled: bool = Field(False, env="ADMIN_CREATE_ENABLED")
        admin_username: str = Field("", env="ADMIN_USERNAME")
        admin_password: str = Field("", env="ADMIN_PASSWORD")
        admin_email: str = Field("admin@example.com", env="ADMIN_EMAIL")
        admin_first_name: str = Field("Admin", env="ADMIN_FIRST_NAME")
        admin_last_name: str = Field("User", env="ADMIN_LAST_NAME")
        admin_phone_number: str = Field("000000000", env="ADMIN_PHONE_NUMBER")

        @property
        def db_url(self) -> str:
                if self.db_url_override:
                        return self.db_url_override
                return (
                        f"postgresql://{self.db_user}:{self.db_password}"
                        f"@{self.db_host}:{self.db_port}/{self.db_name}"
                )

        class Config:
                env_file = ".env"


# from pydantic import BaseSettings
#
# class Settings(BaseSettings):
#     app_name: str = "Todo"
#     root_path: str = "/"
#
#     db_host: str = 'db'
#     db_port: int = 5432
#     db_user: str = 'todo'
#     db_password: str = 'todo'
#     db_name: str = 'todo'
#
#     @property
#     def db_url(self):
#         return f"postgresql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"
#
#
# class Config:
#         env_prefix = 'todo_'