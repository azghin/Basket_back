from database import engine
from sqlalchemy import text

with engine.connect() as conn:
    result = conn.execute(text("SELECT enumlabel FROM pg_enum WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'eventtype') ORDER BY enumsortorder"))
    values = [r[0] for r in result]
    print("PostgreSQL ENUM values:")
    for v in values:
        print(f"  - '{v}'")
    print(f"\nTotal: {len(values)} values")
