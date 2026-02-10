import asyncio
from sqlalchemy import select
from database_toolkit.db_utility import init_pipeline, engine, Base, AsyncSessionLocal
from database_toolkit.orm_models.orm_models import User, Role, UserSessionHistory

async def create_tables():
    print("Initializing database...")
    try:
        # Reset database for schema changes - WARNING: This deletes data
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
            await conn.run_sync(Base.metadata.create_all)
        print("Tables created successfully.")
        
        # Seed Roles
        async with AsyncSessionLocal() as session:
            roles_to_seed = [
                {
                    "role_code": "ADO",
                    "role_name": "ADO Module",
                    "description": "Manages all Admission and Discharge Officer (ADO) related APIs and operations."
                },
                {
                    "role_code": "ADO_SUPERVISOR",
                    "role_name": "ADO Supervisor",
                    "description": "Supervisor role for ADO."
                }
            ]
            
            for role_data in roles_to_seed:
                result = await session.execute(select(Role).where(Role.role_code == role_data["role_code"]))
                if not result.scalar_one_or_none():
                    new_role = Role(**role_data)
                    session.add(new_role)
                    print(f"Seeding role: {role_data['role_code']}")
            
            await session.commit()
            print("Roles seeded successfully.")

    except Exception as e:
        print(f"Error initializing database: {e}")

if __name__ == "__main__":
    asyncio.run(create_tables())
