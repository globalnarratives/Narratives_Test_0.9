from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
from database.models import Base, Narrative, Actor, Institution, Event, RawEvent, create_database, get_session
import os
import sys
import pandas as pd
import uuid

# Add the current directory to path so we can import our models
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-for-production'

# Initialize database
engine = create_database("sqlite:///narratives.db")

@app.route('/')
def dashboard():
    """Main dashboard showing all narratives"""
    session = get_session(engine)
    try:
        narratives = session.query(Narrative).all()
        actors = session.query(Actor).all()
        institutions = session.query(Institution).all()
        events = session.query(Event).all()
        
        stats = {
            'narrative_count': len(narratives),
            'actor_count': len(actors),
            'institution_count': len(institutions),
            'event_count': len(events)
        }
        
        return render_template('dashboard.html', 
                             narratives=narratives, 
                             stats=stats)
    finally:
        session.close()

@app.route('/narratives')
def list_narratives():
    """List all narratives"""
    session = get_session(engine)
    try:
        narratives = session.query(Narrative).all()
        return render_template('narratives.html', narratives=narratives)
    finally:
        session.close()

@app.route('/actor/<int:id>')
def view_actor(id):
    """View details of a specific actor"""
    session = get_session(engine)
    try:
        actor = session.query(Actor).get(id)
        if not actor:
            flash('Actor not found', 'error')
            return redirect(url_for('list_actors'))
        return render_template('actor_detail.html', actor=actor)
    finally:
        session.close()

@app.route('/institution/<int:id>')
def view_institution(id):
    """View details of a specific institution"""
    session = get_session(engine)
    try:
        institution = session.query(Institution).get(id)
        if not institution:
            flash('Institution not found', 'error')
            return redirect(url_for('list_institutions'))
        return render_template('institution_detail.html', institution=institution)
    finally:
        session.close()

@app.route('/api/check-narrative-code/<region>/<type>')
def check_narrative_code(region, type):
    """API endpoint to get next available narrative code for region/type"""
    session = get_session(engine)
    try:
        # Find all narratives with this region/type combination
        existing_narratives = session.query(Narrative).filter(
            Narrative.region == region,
            Narrative.type == type
        ).all()
        
        # Extract the numeric parts and find the highest
        max_number = 0
        for narrative in existing_narratives:
            code_parts = narrative.code.split('.')
            if len(code_parts) == 4:  # N.REGION.TYPE.NUMBER
                try:
                    number = int(code_parts[3])
                    max_number = max(max_number, number)
                except ValueError:
                    continue
        
        # Return the next available number
        next_number = max_number + 1
        next_code = f"N.{region}.{type}.{next_number:03d}"
        
        return {'next_code': next_code, 'next_number': next_number}
    finally:
        session.close()

@app.route('/narrative/<int:id>')
def view_narrative(id):
    """View details of a specific narrative"""
    session = get_session(engine)
    try:
        narrative = session.query(Narrative).get(id)
        if not narrative:
            flash('Narrative not found', 'error')
            return redirect(url_for('list_narratives'))
        return render_template('narrative_detail.html', narrative=narrative)
    finally:
        session.close()

@app.route('/narrative/<int:id>/edit', methods=['GET', 'POST'])
def edit_narrative(id):
    """Edit an existing narrative"""
    session = get_session(engine)
    try:
        narrative = session.query(Narrative).get(id)
        if not narrative:
            flash('Narrative not found', 'error')
            return redirect(url_for('list_narratives'))
        
        if request.method == 'POST':
            # Update narrative fields
            narrative.name = request.form['name']
            narrative.code = request.form['code']
            narrative.region = request.form['region']
            narrative.type = request.form['type']
            narrative.objective_category_tier1 = request.form['objective_category_tier1']
            narrative.objective_category_tier2 = request.form.get('objective_category_tier2', '')
            narrative.description = request.form.get('description', '')
            narrative.date_started = datetime.strptime(request.form['date_started'], '%Y-%m-%d') if request.form.get('date_started') else None
            
            # Update principal actors
            actor_ids = request.form.getlist('principal_actors')
            narrative.principal_actors.clear()  # Remove all current associations
            if actor_ids:
                actors = session.query(Actor).filter(Actor.id.in_(actor_ids)).all()
                narrative.principal_actors.extend(actors)
            
            session.commit()
            flash('Narrative updated successfully!', 'success')
            return redirect(url_for('view_narrative', id=narrative.id))
        
        # GET request - show the form pre-populated
        actors = session.query(Actor).order_by(Actor.last_name, Actor.first_name).all()
        return render_template('edit_narrative.html', narrative=narrative, actors=actors)
    except Exception as e:
        session.rollback()
        flash(f'Error updating narrative: {str(e)}', 'error')
        return redirect(url_for('view_narrative', id=id))
    finally:
        session.close()

@app.route('/narrative/new', methods=['GET', 'POST'])
def create_narrative():
    """Create a new narrative"""
    session = get_session(engine)
    try:
        if request.method == 'POST':
            narrative = Narrative(
                name=request.form['name'],
                code=request.form['code'],
                region=request.form['region'],
                type=request.form['type'],
                objective_category_tier1=request.form['objective_category_tier1'],
                objective_category_tier2=request.form.get('objective_category_tier2', ''),
                description=request.form.get('description', ''),
                date_started=datetime.strptime(request.form['date_started'], '%Y-%m-%d') if request.form.get('date_started') else None
            )
            
            # Add selected principal actors
            actor_ids = request.form.getlist('principal_actors')
            if actor_ids:
                actors = session.query(Actor).filter(Actor.id.in_(actor_ids)).all()
                narrative.principal_actors.extend(actors)
            
            session.add(narrative)
            session.commit()
            flash('Narrative created successfully!', 'success')
            return redirect(url_for('list_narratives'))
        
        # GET request - show the form with available actors
        actors = session.query(Actor).order_by(Actor.last_name, Actor.first_name).all()
        return render_template('create_narrative.html', actors=actors)
        
    except Exception as e:
        session.rollback()
        flash(f'Error creating narrative: {str(e)}', 'error')
        return redirect(url_for('list_narratives'))
    finally:
        session.close()
    
@app.route('/actors')
def list_actors():
    """List all actors"""
    session = get_session(engine)
    try:
        actors = session.query(Actor).order_by(Actor.last_name, Actor.first_name).all()
        return render_template('actors.html', actors=actors)
    finally:
        session.close()

@app.route('/actor/new', methods=['GET', 'POST'])
def create_actor():
    """Create a new actor"""
    session = get_session(engine)
    try:
        if request.method == 'POST':
            # Get the institution if specified
            institution = None
            if request.form.get('institution_id'):
                institution = session.query(Institution).get(request.form['institution_id'])
            
            actor = Actor(
                first_name=request.form['first_name'],
                last_name=request.form['last_name'],
                title=request.form.get('title', ''),
                affiliation=institution,
                description=request.form.get('description', '')
            )
            
            session.add(actor)
            session.commit()
            flash('Actor created successfully!', 'success')
            return redirect(url_for('list_actors'))
        
        # GET request - show the form
        institutions = session.query(Institution).all()
        return render_template('create_actor.html', institutions=institutions)
    except Exception as e:
        session.rollback()
        flash(f'Error creating actor: {str(e)}', 'error')
        return redirect(url_for('list_actors'))
    finally:
        session.close()

@app.route('/institutions')
def list_institutions():
    """List all institutions"""
    session = get_session(engine)
    try:
        institutions = session.query(Institution).all()
        return render_template('institutions.html', institutions=institutions)
    finally:
        session.close()

@app.route('/institution/new', methods=['GET', 'POST'])
def create_institution():
    """Create a new institution"""
    if request.method == 'POST':
        session = get_session(engine)
        try:
            institution = Institution(
                name=request.form['name'],
                description=request.form.get('description', '')
            )
            
            session.add(institution)
            session.commit()
            flash('Institution created successfully!', 'success')
            return redirect(url_for('list_institutions'))
        except Exception as e:
            session.rollback()
            flash(f'Error creating institution: {str(e)}', 'error')
        finally:
            session.close()
    
    return render_template('create_institution.html')

@app.route('/events')
def list_events():
    """List all events"""
    session = get_session(engine)
    try:
        events = session.query(Event).all()
        return render_template('events.html', events=events)
    finally:
        session.close()

@app.route('/event/new', methods=['GET', 'POST'])
def create_event():
    """Create a new event"""
    session = get_session(engine)
    try:
        if request.method == 'POST':
            event = Event(
                date_occurred=datetime.strptime(request.form['date_occurred'], '%Y-%m-%d'),
                headline=request.form['headline'],
                core_action=request.form['core_action'],
                description=request.form.get('description', ''),
                source_url=request.form.get('source_url', '')
            )
            
            session.add(event)
            session.commit()
            flash('Event created successfully!', 'success')
            return redirect(url_for('list_events'))
        
        # GET request - show the form
        narratives = session.query(Narrative).all()
        actors = session.query(Actor).all()
        return render_template('create_event.html', narratives=narratives, actors=actors)
    except Exception as e:
        session.rollback()
        flash(f'Error creating event: {str(e)}', 'error')
        return redirect(url_for('list_events'))
    finally:
        session.close()

@app.route('/import')
def import_page():
    """Show import interface"""
    session = get_session(engine)
    try:
        # Get pending raw events to show status
        pending_events = session.query(RawEvent).filter(
            RawEvent.processing_status == 'pending'
        ).count()
        
        recent_batches = session.query(RawEvent.import_batch).distinct().limit(5).all()
        batches = [batch[0] for batch in recent_batches if batch[0]]
        
        return render_template('import.html', 
                             pending_count=pending_events,
                             recent_batches=batches)
    finally:
        session.close()

@app.route('/import/excel', methods=['POST'])
def import_excel():
    """Import events from Excel file"""
    session = get_session(engine)
    try:
        # Read the Excel file
        file_path = "uploads/events.xlsx"
        df = pd.read_excel(file_path)
        
        # Generate batch ID for this import
        batch_id = f"batch_{datetime.now().strftime('%d%m%Y-%Hh%Mm%S')}"
        imported_count = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # Convert date if it's not already a datetime
                if pd.isna(row['Date']):
                    errors.append(f"Row {index + 2}: Date is missing")
                    continue
                    
                event_date = pd.to_datetime(row['Date'])
                
                # Create RawEvent
                raw_event = RawEvent(
                    date_occurred=event_date,
                    headline=str(row['Headline']) if not pd.isna(row['Headline']) else '',
                    description=str(row['Description']) if not pd.isna(row['Description']) else '',
                    source=str(row['Source']) if not pd.isna(row['Source']) else '',
                    import_batch=batch_id,
                    processing_status='pending'
                )
                
                session.add(raw_event)
                imported_count += 1
                
            except Exception as e:
                errors.append(f"Row {index + 2}: {str(e)}")
                
        session.commit()
        
        if imported_count > 0:
            flash(f'Successfully imported {imported_count} events in batch {batch_id}', 'success')
        else:
            flash('No events were imported', 'warning')
            
        if errors:
            flash(f'Errors encountered: {"; ".join(errors[:3])}', 'warning')
            
        return redirect(url_for('import_page'))
        
    except FileNotFoundError:
        flash('Excel file not found. Make sure events.xlsx is in the uploads folder.', 'error')
        return redirect(url_for('import_page'))
    except Exception as e:
        session.rollback()
        flash(f'Import failed: {str(e)}', 'error')
        return redirect(url_for('import_page'))
    finally:
        session.close()

@app.route('/raw-events')
def list_raw_events():
    """List all imported raw events for processing"""
    session = get_session(engine)
    try:
        raw_events = session.query(RawEvent).order_by(
            RawEvent.date_imported.desc()
        ).all()
        return render_template('raw_events.html', raw_events=raw_events)
    finally:
        session.close()

@app.route('/raw-event/<int:id>')
def view_raw_event(id):
    """View details of a specific raw event for processing"""
    session = get_session(engine)
    try:
        raw_event = session.query(RawEvent).get(id)
        if not raw_event:
            flash('Raw event not found', 'error')
            return redirect(url_for('list_raw_events'))
            
        # Get available narratives and actors for assignment
        narratives = session.query(Narrative).all()
        actors = session.query(Actor).all()
        
        return render_template('raw_event_detail.html', 
                             raw_event=raw_event,
                             narratives=narratives,
                             actors=actors)
    finally:
        session.close()

@app.route('/clear-raw-events', methods=['POST'])
def clear_raw_events():
    """Clear all raw events (for testing only)"""
    session = get_session(engine)
    try:
        deleted_count = session.query(RawEvent).delete()
        session.commit()
        flash(f'Deleted {deleted_count} raw events', 'success')
        return redirect(url_for('list_raw_events'))
    except Exception as e:
        session.rollback()
        flash(f'Error clearing events: {str(e)}', 'error')
        return redirect(url_for('list_raw_events'))
    finally:
        session.close()

@app.route('/raw-event/<int:id>/process', methods=['POST'])
def process_raw_event(id):
    """Process a raw event - either save as draft or create final event"""
    session = get_session(engine)
    try:
        raw_event = session.query(RawEvent).get(id)
        if not raw_event:
            flash('Raw event not found', 'error')
            return redirect(url_for('list_raw_events'))
        
        # Get form data
        core_action = request.form.get('core_action', '').strip()
        assigned_narrative_ids = request.form.getlist('assigned_narratives')
        assigned_actor_ids = request.form.getlist('assigned_actors')
        notes = request.form.get('notes', '').strip()
        action = request.form.get('action')  # 'save_draft' or 'create_event'
        
        # Update the raw event with processing info
        raw_event.suggested_core_action = core_action
        raw_event.notes = notes
        raw_event.date_processed = datetime.utcnow()
        raw_event.processed_by = 'manual'  # Could be username in future
        
        # Store narrative and actor assignments as comma-separated lists
        if assigned_narrative_ids:
            narratives = session.query(Narrative).filter(Narrative.id.in_(assigned_narrative_ids)).all()
            raw_event.suggested_narratives = ','.join([n.code for n in narratives])
        else:
            raw_event.suggested_narratives = ''
            
        if assigned_actor_ids:
            actors = session.query(Actor).filter(Actor.id.in_(assigned_actor_ids)).all()
            raw_event.suggested_actors = ','.join([f"{a.display_name}" for a in actors])
        else:
            raw_event.suggested_actors = ''
        
        if action == 'save_draft':
            # Just save the assignments without creating final event
            raw_event.processing_status = 'analyzed'
            session.commit()
            flash('Event saved as draft with assignments', 'success')
            return redirect(url_for('view_raw_event', id=raw_event.id))
            
        elif action == 'create_event':
            # Validate required fields for final event
            if not core_action:
                flash('Core Action is required to create final event', 'error')
                return redirect(url_for('view_raw_event', id=raw_event.id))
            
            # Create the final Event record
            final_event = Event(
                date_occurred=raw_event.date_occurred,
                headline=raw_event.headline,
                core_action=core_action,
                description=raw_event.description,
                source_url=''  # Raw events don't have URLs yet
            )
            
            # Add narrative relationships
            if assigned_narrative_ids:
                narratives = session.query(Narrative).filter(Narrative.id.in_(assigned_narrative_ids)).all()
                final_event.narratives.extend(narratives)
                
                # Update narrative event counts
                for narrative in narratives:
                    narrative.event_count += 1
            
            # Add actor relationships
            if assigned_actor_ids:
                actors = session.query(Actor).filter(Actor.id.in_(assigned_actor_ids)).all()
                final_event.actors.extend(actors)
            
            session.add(final_event)
            session.flush()  # Get the final_event.id
            
            # Link raw event to final event and mark as completed
            raw_event.final_event_id = final_event.id
            raw_event.processing_status = 'imported'
            
            session.commit()
            
            narrative_codes = raw_event.suggested_narratives if raw_event.suggested_narratives else 'none'
            actor_names = raw_event.suggested_actors if raw_event.suggested_actors else 'none'
            
            flash(f'Event created successfully! Assigned to narratives: {narrative_codes}, actors: {actor_names}', 'success')
            return redirect(url_for('list_raw_events'))
        
        else:
            flash('Invalid action', 'error')
            return redirect(url_for('view_raw_event', id=raw_event.id))
            
    except Exception as e:
        session.rollback()
        flash(f'Error processing event: {str(e)}', 'error')
        return redirect(url_for('view_raw_event', id=raw_event.id))
    finally:
        session.close()

@app.route('/event/<int:id>')
def view_event(id):
    """View details of a specific event"""
    session = get_session(engine)
    try:
        event = session.query(Event).get(id)
        if not event:
            flash('Event not found', 'error')
            return redirect(url_for('list_events'))
        
        # Get the related raw event for audit trail
        raw_event = None
        if hasattr(event, 'raw_event') or event.id:
            raw_event = session.query(RawEvent).filter(
                RawEvent.final_event_id == event.id
            ).first()
        
        return render_template('event_detail.html', event=event, raw_event=raw_event)
    finally:
        session.close()


if __name__ == '__main__':
    app.run(debug=True, port=5000)