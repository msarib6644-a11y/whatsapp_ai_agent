import os
# ISOLATED TEST ENVIRONMENT
os.environ.update({
    "APP_ENV": "test",
    "DEBUG": "false",
    "DATABASE_URL":
        "postgresql+psycopg://test:test@127.0.0.1:1/test_db",
    "SECRET_KEY":
        "isolated-test-secret-key-not-for-production-123456789",
    "JWT_ALGORITHM": "HS256",
    "ACCESS_TOKEN_EXPIRE_MINUTES": "30",
    "OPENAI_API_KEY": ""
})
