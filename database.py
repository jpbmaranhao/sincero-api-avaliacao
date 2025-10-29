from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from typing import AsyncGenerator

# 1. String de Conexão (AJUSTE AQUI!)
ASYNC_DATABASE_URL = "postgresql+asyncpg://neondb_owner:npg_N6j9tIzfLSkX@ep-dry-glade-adlt7j24-pooler.c-2.us-east-1.aws.neon.tech/sincero"

# 2. Cria o Engine Assíncrono
async_engine = create_async_engine(
    ASYNC_DATABASE_URL, 
    echo=False # Mude para True se quiser ver as queries SQL no terminal
)

# 3. Base Declarativa (Onde seus modelos herdarão)
Base = declarative_base()

# 4. Define a Sessão Assíncrona (fábrica de sessões)
AsyncLocalSession = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# 5. Função para Criar as Tabelas no Banco
async def init_db():
    async with async_engine.begin() as conn:
        # Cria todas as tabelas (Base.metadata) no banco de dados
        await conn.run_sync(Base.metadata.create_all)

# 6. Função de Dependência (usada no FastAPI para obter uma sessão)
# Garante que a sessão seja fechada após a requisição.
async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncLocalSession() as session:
        yield session