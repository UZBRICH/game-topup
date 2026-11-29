from app.config import Settings
def test_settings_validate_language():
    settings=Settings(_env_file=None,app_secret_key='local-test-secret-key',database_url='postgresql+asyncpg://u:p@localhost/db',default_language='uz')
    assert settings.default_language=='uz'
