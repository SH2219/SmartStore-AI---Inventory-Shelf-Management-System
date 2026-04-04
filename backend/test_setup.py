from app.db.session import engine
from app.core.redis import redis_client

# DB test
try:
    with engine.connect() as conn:
        print("✅ DB Connected")
except Exception as e:
    print("❌ DB Error:", e)

# Redis test
try:
    redis_client.set("test", "ok")
    print("✅ Redis:", redis_client.get("test"))
except Exception as e:
    print("❌ Redis Error:", e)