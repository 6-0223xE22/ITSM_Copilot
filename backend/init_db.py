"""
Database initialization and management utilities
"""
import asyncio
import os
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from dotenv import load_dotenv

from database import DATABASE_URL_ASYNC
from models import Base

load_dotenv()


async def create_tables():
    """Create all database tables"""
    engine = create_async_engine(DATABASE_URL_ASYNC)
    
    async with engine.begin() as conn:
        # Drop all tables (for development)
        await conn.run_sync(Base.metadata.drop_all)
        
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
        
        # Create the trigger for updating chats.updated_at
        trigger_sql = """
        CREATE OR REPLACE FUNCTION update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = CURRENT_TIMESTAMP;
            RETURN NEW;
        END;
        $$ language 'plpgsql';

        DROP TRIGGER IF EXISTS update_chats_updated_at ON chats;
        CREATE TRIGGER update_chats_updated_at 
            BEFORE UPDATE ON chats 
            FOR EACH ROW 
            EXECUTE FUNCTION update_updated_at_column();
        """
        
        await conn.execute(text(trigger_sql))
    
    await engine.dispose()
    print("Database tables created successfully!")


async def create_sample_user():
    """Create a sample user for testing"""
    from auth import get_password_hash
    from database import AsyncSessionLocal
    from models import User
    import uuid
    
    async with AsyncSessionLocal() as session:
        # Check if user already exists
        from sqlalchemy import select
        stmt = select(User).where(User.email == "admin@example.com")
        result = await session.execute(stmt)
        existing_user = result.scalar_one_or_none()
        
        if not existing_user:
            # Create sample user
            sample_user = User(
                id=uuid.uuid4(),
                email="admin@example.com",
                password_hash=get_password_hash("password123"),
                is_active=True
            )
            
            session.add(sample_user)
            await session.commit()
            print("Sample user created: admin@example.com / password123")
        else:
            print("Sample user already exists: admin@example.com / password123")


async def init_database():
    """Initialize database with tables and sample data"""
    print("Initializing database...")
    await create_tables()
    await create_sample_user()
    print("Database initialization complete!")


if __name__ == "__main__":
    asyncio.run(init_database())
