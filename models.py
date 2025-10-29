import enum
from sqlalchemy import Column, Integer, String, Float, Boolean, Enum, ForeignKey
from sqlalchemy.orm import relationship
from database import Base # Importa a Base que definimos

class Product(Base):
    __tablename__ = "products" # Nome da tabela no PostgreSQL
    
    # Definição das colunas
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String)
    price = Column(Float) # Usando Float para preços
    in_stock = Column(Boolean, default=True)
# class FacilitiesType(enum.Enum):
    # accessible_entry="accessible_entry"
    # own_parking="own_parking"
    # street_parking="street_parking"
    # valet_parking="valet_parking"
    # bike_parking="bike_parking"
    # outdoor_seating="outdoor_seating"
    # pet_friendly="pet_friendly"
    # wifi="wifi"
    # live_music="live_music"
    # tv="tv"
    # air_conditioning="air_conditioning"
    # heating="heating"
    # smoking_area="smoking_area"
    # restroom="restroom"
    # changing_table="changing_table"
    # vegan_options="vegan_options"
    # vegetarian_options="vegetarian_options"
    # gluten_free_options="gluten_free_options"
    # lactose_free_options="lactose_free_options"
    # homeoffice_friendly="homeoffice_friendly"
    # kids_zone="kids_zone"

class MeetingType(enum.Enum):
    family="family"
    friends="friends"
    work="work"
    other="other"
    dating="dating"

class PeriodType(enum.Enum):
    morning="morning"
    afternoon="afternoon"
    evening="evening"
    night="night"

class WaitingType(enum.Enum):
    no_wait="no_wait"
    short_wait="short_wait" #<10min
    medium_wait="medium_wait" #10-30min
    long_wait="long_wait" #>30min

class Facilities(Base): 
    __tablename__ = "facilities"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    description = Column(String, nullable=False, index=True)

    place_facilities = relationship("PlaceFacilities", back_populates="facility")

class Tags(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    tag_text = Column(String, nullable=False, unique=True)

    tag_comments = relationship("CommentsTags", back_populates="tag")

class User(Base): 
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)

    reviews = relationship("Review", back_populates="user")

class PlaceFacilities(Base):
    __tablename__ = "place_facilities"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    place_id = Column(Integer, ForeignKey("places.id"), primary_key=True)
    facility_id = Column(Integer, ForeignKey("facilities.id"), primary_key=True)

    place = relationship("Place", back_populates="place_facilities")
    facility = relationship("Facilities", back_populates="place_facilities")

class Place(Base):
    __tablename__ = "places"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    badge_title = Column(String, nullable=False, index=True)
    name = Column(String, index=True, nullable=False)
    address_street = Column(String, nullable=False)
    address_number = Column(String, nullable=False)
    address_neighborhood = Column(String, nullable=False)
    open_hour = Column(String, nullable=False) #10:00
    close_hour = Column(String, nullable=False) #12:00
    working_days = Column(String, nullable=False) #Seg-Ter-Qua-Qui-Sex-Sab-Dom - Seg-Dom - Sex-Dom
    address_url = Column(String, nullable=False)
    instagram_url = Column(String)
    facebook_url = Column(String)
    cardápio_url = Column(String)
    eligable_payment = Column(String, nullable=False)
    facilities = Column(String) #lista de strings separadas por vírgula/pode ser entidade
    city_id = Column(Integer, ForeignKey("cities.id"))

    city = relationship("City", back_populates="places")

    place_facilities = relationship("PlaceFacilities", back_populates="place")

    reviews = relationship("Review", back_populates="place")

class Review(Base): 
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    grade_good_food = Column(Integer, nullable=False) #2.3=23
    grade_fair_price = Column(Integer, nullable=False) #2.3=23
    grade_family_friendly = Column(Integer, nullable=False) #2.3=23
    grade_lazy = Column(Integer, nullable=False) #2.3=23
    total_grade = Column(Float, nullable=False) #2.3
    amount_billing = Column(Integer, nullable=False)
    people_quantity = Column(Integer, nullable=False)
    meeting_type = Column(Enum(MeetingType), nullable=True)
    visited_period = Column(Enum(PeriodType), nullable=True)
    visited_on = Column(String, nullable=True)
    waiting_time = Column(Enum(WaitingType), nullable=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="reviews")

    place_id = Column(Integer, ForeignKey("places.id"), nullable=False)
    place = relationship("Place", back_populates="reviews")

    comments = relationship("Comments", back_populates="review")
    
class Comments(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    comment_text = Column(String, nullable=False)

    review_id = Column(Integer, ForeignKey("reviews.id"), nullable=False)
    review = relationship("Review", back_populates="comments")

    comments_tag = relationship("CommentsTags", back_populates="comment")

class CommentsTags(Base):
    __tablename__ = "comments_tags"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    comment_id = Column(Integer, ForeignKey("comments.id"), primary_key=True)
    tag_id = Column(Integer, ForeignKey("tags.id"), primary_key=True)

    comment = relationship("Comments", back_populates="comments_tag")
    tag = relationship("Tags", back_populates="tag_comments")

class State(Base):
    __tablename__ = "states"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False, unique=True)
    abbreviation = Column(String, nullable=False, unique=True)

    cities = relationship("City", back_populates="state")

class City(Base):
    __tablename__ = "cities"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False)
    state_id = Column(Integer, ForeignKey("states.id"), nullable=False)

    state = relationship("State", back_populates="cities")
    places = relationship("Place", back_populates="city")