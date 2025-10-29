from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

# Importa as configurações do banco e os modelos
from database import init_db, get_async_session
from models import Product, City, State, Place, Review, User

# --------------------------
# Schemas Pydantic (Para API)
# --------------------------

# Schema de CRIAÇÃO (Dados que o usuário envia no POST)
class ProductCreate(BaseModel):
    name: str
    description: str
    price: float
    in_stock: bool = True

# Schema de LEITURA (Dados que a API retorna)
class ProductRead(ProductCreate):
    id: int # Adiciona o ID gerado pelo banco
    
    class Config:
        # Necessário para que o Pydantic leia diretamente objetos do SQLAlchemy
        from_attributes = True 

class StateCreation(BaseModel):
    name: str
    abbreviation: str

class StateRead(StateCreation):
    id: int

    class Config:
        from_attributes = True

class CityCreation(BaseModel):
    name: str
    state_id: int

class CityRead(CityCreation):
    id: int
    state: StateRead 

    class Config:
        from_attributes = True

class PlaceCreation(BaseModel):
    badge_title: str
    name: str
    address_street: str
    address_number: str
    address_neighborhood: str
    open_hour: str
    close_hour: str
    working_days: str
    address_url: str
    instagram_url: str
    facebook_url: str
    cardápio_url: str
    eligable_payment: str
    facilities: str
    city_id: int    

class PlaceRead(PlaceCreation):
    id: int
    city: CityRead

    class Config:
        from_attributes = True

class ReviewCreation(BaseModel):
    user_id: int
    place_id: int
    grade_good_food: int
    grade_fair_price: int
    grade_family_friendly: int
    grade_lazy: int
    total_grade: float
    amount_billing: int
    people_quantity: int
    meeting_type: str
    visited_period: str
    visited_on: str
    waiting_time: str

class ReviewRead(ReviewCreation):
    id: int

    class Config:
        from_attributes = True

class UserCreation(BaseModel):
    id: int
    email: str
    name: str

class UserRead(UserCreation):
    id: int
    name: str

    class Config:
        from_attributes = True    

# --------------------------
# Inicialização do FastAPI
# --------------------------
app = FastAPI(title="FastAPI PostgreSQL Sincero")

# O EVENTO 'startup' garante que as tabelas sejam criadas ao iniciar a API
@app.on_event("startup")
async def startup_event():
    print("Inicializando o banco de dados e criando tabelas...")
    await init_db()
    print("Banco de dados pronto.")


# --------------------------
# Rotas da API (Endpoints)
# --------------------------

# Rota POST: Criar Produto
@app.post("/products/", response_model=ProductRead)
async def create_product(
    product: ProductCreate, 
    db: AsyncSession = Depends(get_async_session) # Injeta a sessão do DB
):
    # 1. Cria o objeto SQLAlchemy
    db_product = Product(**product.model_dump())
    
    # 2. Adiciona, commita e atualiza o objeto para obter o ID do DB
    db.add(db_product)
    await db.commit()
    await db.refresh(db_product) 
    
    return db_product

# Rota GET: Ler Todos os Produtos
@app.get("/products/", response_model=list[ProductRead])
async def read_products(db: AsyncSession = Depends(get_async_session)):
    # 1. Monta a query para selecionar todos os produtos
    stmt = select(Product)
    
    # 2. Executa a query de forma assíncrona
    result = await db.execute(stmt)
    
    # 3. Retorna os objetos (scalars) encontrados
    products = result.scalars().all()
    
    return products

# Rota GET: Ler Produto por ID
@app.get("/products/{product_id}", response_model=ProductRead)
async def read_product(
    product_id: int, 
    db: AsyncSession = Depends(get_async_session)
):
    # Busca um produto pelo ID
    stmt = select(Product).where(Product.id == product_id)
    result = await db.execute(stmt)
    product = result.scalar_one_or_none()
    
    # Trata caso o produto não seja encontrado
    if product is None:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
        
    return product

@app.post("/states/", response_model=StateRead)
async def create_state(
    state: StateCreation,
    db: AsyncSession = Depends(get_async_session)
):
    db_state = State(**state.model_dump())
    db.add(db_state)
    await db.commit()
    await db.refresh(db_state)
    return db_state

@app.get("/states/", response_model=list[StateRead])
async def read_states(db: AsyncSession = Depends(get_async_session)):
    stmt = select(State)
    result = await db.execute(stmt)
    states = result.scalars().all()
    return states

@app.post("/cities/", response_model=CityRead)
async def create_city(
    city: CityCreation,
    db: AsyncSession = Depends(get_async_session)
):
    db_city = City(**city.model_dump())
    db.add(db_city)
    await db.commit()
    await db.refresh(db_city)
    return db_city

@app.get("/cities/", response_model=list[CityRead])
async def read_cities(db: AsyncSession = Depends(get_async_session)):
    stmt = (select(City).options(selectinload(City.state)))
    result = await db.execute(stmt)
    cities = result.scalars().all()
    return cities
    

@app.post("/places/", response_model=PlaceRead)
async def create_place(
    place: PlaceCreation,
    db: AsyncSession = Depends(get_async_session)
):
    db_places = Place(**place.model_dump())
    db.add(db_places)
    await db.commit()
    await db.refresh(db_places)
    stmt = (
        select(Place)
        .where(Place.id == db_places.id)
        .options(selectinload(Place.city)
            .selectinload(City.state) 
        )
    )
    result = await db.execute(stmt)
    db_places_loaded = result.scalar_one_or_none()
    
    if db_places_loaded is None:
        # Se por algum motivo não encontrou, lança um erro interno
        raise HTTPException(status_code=500, detail="Local criado, mas falha ao carregar relações.")

    return db_places_loaded

@app.get("/places/", response_model=list[PlaceRead])
async def read_place(db: AsyncSession = Depends(get_async_session)):
    stmt =(select(Place)
            .options(selectinload(Place.city)
            .selectinload(City.state) 
        )
    )
    result = await db.execute(stmt)
    places = result.scalars().all()
    return places

@app.get("/places/{places_id}", response_model=PlaceRead)
async def read_place(
    place_id: int, 
    db: AsyncSession = Depends(get_async_session)
):
    stmt = (
        select(Place)
        .where(Place.id == place_id)
        .options(selectinload(Place.city)
            .selectinload(City.state) 
        )
    )
    result = await db.execute(stmt)
    places = result.scalar_one_or_none()
    
    if places is None:
        raise HTTPException(status_code=404, detail="Local não encontrado")
    
    return places

@app.post("/reviews/", response_model=ReviewRead)
async def create_review(
    review: ReviewCreation,
    db: AsyncSession = Depends(get_async_session)
):
    db_reviews = Review(**review.model_dump())
    db.add(db_reviews)
    await db.commit()
    await db.refresh(db_reviews)
    return db_reviews

@app.get("/reviews/", response_model=list[ReviewRead])
async def read_review(db: AsyncSession = Depends(get_async_session)):
    stmt= select(Review)
    result = await db.execute(stmt)
    review = result.scalars().all()
    return review

@app.post("/users/", response_model=UserRead)
async def create_user(
    user: UserCreation,
    db: AsyncSession = Depends(get_async_session)
):
    db_users = User(**user.model_dump())
    db.add(db_users)
    await db.commit()
    await db.refresh(db_users)
    return db_users

@app.get("/users/", response_model=list[UserRead])
async def read_users(db: AsyncSession = Depends(get_async_session)):
    stmt = select(User)
    result = await db.execute(stmt)
    users = result.scalars().all()
    return users