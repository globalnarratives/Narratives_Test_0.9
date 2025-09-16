from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime

Base = declarative_base()

# Association table for many-to-many relationship between Events and Narratives
event_narrative_association = Table(
    'event_narratives',
    Base.metadata,
    Column('event_id', Integer, ForeignKey('events.id')),
    Column('narrative_id', Integer, ForeignKey('narratives.id'))
)

# Association table for many-to-many relationship between Events and Actors
event_actor_association = Table(
    'event_actors',
    Base.metadata,
    Column('event_id', Integer, ForeignKey('events.id')),
    Column('actor_id', Integer, ForeignKey('actors.id'))
)

# Association table for many-to-many relationship between Narratives and Principal Actors
narrative_actor_association = Table(
    'narrative_actors',
    Base.metadata,
    Column('narrative_id', Integer, ForeignKey('narratives.id')),
    Column('actor_id', Integer, ForeignKey('actors.id'))
)

class Institution(Base):
    __tablename__ = 'institutions'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    date_created = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    actors = relationship("Actor", back_populates="affiliation")
    
    def __repr__(self):
        return f"<Institution(name='{self.name}')>"

class Narrative(Base):
    __tablename__ = 'narratives'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    code = Column(String(50), unique=True, nullable=False)  # e.g., "NAF.POL.001"
    region = Column(String(10), nullable=False)  # extracted from code
    type = Column(String(10), nullable=False)    # extracted from code
    objective_category_tier1 = Column(String(100), nullable=False)
    objective_category_tier2 = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    date_created = Column(DateTime, default=datetime.utcnow)
    date_started = Column(DateTime, nullable=True)  # when the narrative actually began
    event_count = Column(Integer, default=0)
    
    # Relationships
    events = relationship("Event", secondary=event_narrative_association, back_populates="narratives")
    principal_actors = relationship("Actor", secondary=narrative_actor_association, back_populates="narratives")
    
    def __repr__(self):
        return f"<Narrative(code='{self.code}', name='{self.name}')>"

class Actor(Base):
    __tablename__ = 'actors'
    
    id = Column(Integer, primary_key=True)
    first_name = Column(String(255), nullable=False)
    last_name = Column(String(255), nullable=False)
    title = Column(String(255), nullable=True)
    affiliation_id = Column(Integer, ForeignKey('institutions.id'), nullable=True)
    description = Column(Text, nullable=True)
    date_created = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    affiliation = relationship("Institution", back_populates="actors")
    narratives = relationship("Narrative", secondary=narrative_actor_association, back_populates="principal_actors")
    events = relationship("Event", secondary=event_actor_association, back_populates="actors")
    
    @property
    def full_name(self):
        """Return name in 'Last, First' format"""
        return f"{self.last_name}, {self.first_name}"
    
    @property
    def display_name(self):
        """Return name in 'First Last' format for casual display"""
        return f"{self.first_name} {self.last_name}"
    
    def __repr__(self):
        return f"<Actor(name='{self.full_name}', title='{self.title}', affiliation='{self.affiliation.name if self.affiliation else None}')>"

class Event(Base):
    __tablename__ = 'events'
    
    id = Column(Integer, primary_key=True)
    date_occurred = Column(DateTime, nullable=False)
    headline = Column(String(500), nullable=False)
    core_action = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    source_url = Column(String(1000), nullable=True)  # hyperlink to original article
    date_created = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    narratives = relationship("Narrative", secondary=event_narrative_association, back_populates="events")
    actors = relationship("Actor", secondary=event_actor_association, back_populates="events")
    
    def __repr__(self):
        return f"<Event(date='{self.date_occurred}', headline='{self.headline}')>"

class RawEvent(Base):
    """Staging table for imported events before processing"""
    __tablename__ = 'raw_events'
    
    id = Column(Integer, primary_key=True)
    date_occurred = Column(DateTime, nullable=False)  # from Excel Date column
    headline = Column(String(500), nullable=False)    # from Excel Headline column
    description = Column(Text, nullable=True)         # from Excel Description column
    source = Column(String(255), nullable=True)      # from Excel Source column
    
    # Processing fields
    import_batch = Column(String(100), nullable=True)  # batch identifier for this import
    processing_status = Column(String(20), default='pending')  # pending/analyzed/assigned/imported/rejected
    suggested_core_action = Column(String(255), nullable=True)  # system-generated suggestion
    suggested_narratives = Column(Text, nullable=True)          # comma-separated narrative codes
    suggested_actors = Column(Text, nullable=True)             # comma-separated actor names
    notes = Column(Text, nullable=True)                        # reviewer notes
    
    # Audit fields
    date_imported = Column(DateTime, default=datetime.utcnow)
    date_processed = Column(DateTime, nullable=True)
    processed_by = Column(String(100), nullable=True)          # future: user who processed it
    final_event_id = Column(Integer, ForeignKey('events.id'), nullable=True)  # link to created Event
    
    def __repr__(self):
        return f"<RawEvent(date='{self.date_occurred}', headline='{self.headline[:50]}...', status='{self.processing_status}')>"

# Database setup
def create_database(db_url="sqlite:///narratives.db"):
    """Create the database and all tables"""
    engine = create_engine(db_url)
    Base.metadata.create_all(engine)
    return engine

def get_session(engine):
    """Get a database session"""
    Session = sessionmaker(bind=engine)
    return Session()