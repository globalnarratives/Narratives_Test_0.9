#!/usr/bin/env python3
"""
Test script for Global Narratives database models
Creates sample data to verify the database structure works
"""

import sys
import os
from datetime import datetime

from database.models import Base, Narrative, Actor, Institution, Event, create_database, get_session

def test_database():
    """Test the database by creating sample data"""
    
    print("Creating database and tables...")
    engine = create_database("sqlite:///test_narratives.db")
    session = get_session(engine)
    
    try:
        # Create sample institutions
        print("\nCreating sample institutions...")
        fed = Institution(
            name="Federal Reserve System",
            description="The central banking system of the United States"
        )
        
        treasury = Institution(
            name="U.S. Department of Treasury", 
            description="Executive department responsible for promoting economic prosperity"
        )
        
        session.add_all([fed, treasury])
        session.commit()
        print(f"Created institutions: {fed.name}, {treasury.name}")
        
        # Create sample actors
        print("\nCreating sample actors...")
        powell = Actor(
            name="Jerome Powell",
            title="Chairman of the Board",
            affiliation=fed
        )
        
        yellen = Actor(
            name="Janet Yellen",
            title="Secretary of the Treasury",
            affiliation=treasury
        )
        
        session.add_all([powell, yellen])
        session.commit()
        print(f"Created actors: {powell.name} ({powell.title}), {yellen.name} ({yellen.title})")
        
        # Create sample narrative
        print("\nCreating sample narrative...")
        narrative = Narrative(
            name="Federal Reserve Interest Rate Policy 2024",
            code="NAM.ECO.001",
            region="NAM",
            type="ECO", 
            objective_category_tier1="Monetary Policy",
            objective_category_tier2="Interest Rate Management",
            description="Ongoing narrative about Federal Reserve interest rate decisions and their economic impacts",
            date_started=datetime(2024, 1, 1)
        )
        
        # Add principal actors to the narrative
        narrative.principal_actors.extend([powell, yellen])
        
        session.add(narrative)
        session.commit()
        print(f"Created narrative: {narrative.name} (Code: {narrative.code})")
        
        # Create sample event
        print("\nCreating sample event...")
        event = Event(
            date_occurred=datetime(2024, 3, 20),
            headline="Fed Holds Interest Rates Steady at 5.25%-5.5%",
            core_action="Interest rate decision",
            description="Federal Reserve maintains current interest rate range, citing inflation concerns",
            source_url="https://example.com/fed-rate-decision"
        )
        
        # Associate event with narrative and actors
        event.narratives.append(narrative)
        event.actors.append(powell)
        
        session.add(event)
        session.commit()
        
        # Update narrative event count
        narrative.event_count = 1
        session.commit()
        
        print(f"Created event: {event.headline}")
        
        # Test queries
        print("\n" + "="*50)
        print("TESTING QUERIES")
        print("="*50)
        
        # Query all narratives
        print("\nAll Narratives:")
        narratives = session.query(Narrative).all()
        for n in narratives:
            print(f"  - {n.name} ({n.code})")
            print(f"    Principal Actors: {[a.name for a in n.principal_actors]}")
            print(f"    Event Count: {n.event_count}")
        
        # Query all actors with affiliations
        print("\nAll Actors:")
        actors = session.query(Actor).all()
        for a in actors:
            print(f"  - {a.name}, {a.title}")
            print(f"    Affiliation: {a.affiliation.name if a.affiliation else 'None'}")
        
        # Query all events
        print("\nAll Events:")
        events = session.query(Event).all()
        for e in events:
            print(f"  - {e.headline}")
            print(f"    Date: {e.date_occurred}")
            print(f"    Narratives: {[n.name for n in e.narratives]}")
            print(f"    Actors: {[a.name for a in e.actors]}")
        
        # Query events by institution (through actors)
        print(f"\nEvents involving Federal Reserve actors:")
        fed_actors = session.query(Actor).filter(Actor.affiliation == fed).all()
        for actor in fed_actors:
            for event in actor.events:
                print(f"  - {event.headline} (involving {actor.name})")
        
        print("\n" + "="*50)
        print("DATABASE TEST COMPLETED SUCCESSFULLY!")
        print("="*50)
        
    except Exception as e:
        print(f"Error during testing: {e}")
        session.rollback()
        raise
    finally:
        session.close()

if __name__ == "__main__":
    test_database()