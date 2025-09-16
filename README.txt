# Global Narratives - Event Tracking System

A Flask-based web application for categorizing, tracking, and analyzing international events across society, politics, and economics through a structured narrative framework.

## Overview

This system implements an event tracking assignation workflow that processes raw external news data and assigns events to predefined narratives and actors. The core concept is that global developments can be understood through persistent "narratives" - ongoing stories that span multiple events and involve various actors over time.

## Key Features

- **Excel Import Pipeline**: Import raw event data from spreadsheets into staging area
- **Manual Review & Assignment**: Web interface for assigning events to narratives and actors
- **Many-to-Many Relationships**: Events can be assigned to multiple narratives and involve multiple actors
- **Structured Taxonomy**: Hierarchical narrative coding system (N.REGION.DOMAIN.NUMBER)
- **Audit Trail**: Complete processing history from raw import to final event
- **NATO Date Format Batching**: Timestamp-based batch tracking (DDMMYYYY-HHhMMmSS)

## Architecture

### Database Models
- **Narrative**: Core analytical framework (N.NEA.ECO.001 - "Asian Wheezle Shortage")
- **Actor**: Individual people involved in events
- **Institution**: Organizations that actors are affiliated with
- **Event**: Finalized events with core actions and relationships
- **RawEvent**: Staging table for imported events awaiting processing

### Workflow
1. **Import**: Excel files → RawEvent staging table
2. **Processing**: Manual review and assignment via web interface
3. **Assignment**: Link events to narratives and actors (many-to-many)
4. **Finalization**: Create Event records with full relationships

## Installation

### Prerequisites
- Python 3.8+
- pip package manager

### Setup
1. Clone the repository
2. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   python app.py
   ```
5. Open browser to `http://localhost:5000`

### Dependencies
- Flask - Web framework
- SQLAlchemy - Database ORM
- pandas - Excel file processing
- openpyxl - Excel file reading

## Usage

### Importing Events
1. Place Excel file with columns (Date, Headline, Description, Source) in `uploads/events.xlsx`
2. Navigate to Import page
3. Click "Import Excel File"
4. Events appear in Raw Events queue

### Processing Events
1. Go to Raw Events page
2. Click "Process" on any pending event
3. Fill in Core Action (required)
4. Select relevant Narratives from dropdown
5. Select involved Actors from dropdown
6. Add processing notes (optional)
7. Choose "Save as Draft" or "Create Final Event"

### Viewing Results
- **Events**: View all finalized events with assignments
- **Narratives**: See narrative details with associated events and actors
- **Actors**: View actor profiles with their event involvement

## File Structure

```
NARRATIVES-V0.9/
├── database/
│   ├── models.py          # SQLAlchemy database models
│   └── __init__.py
├── templates/             # HTML templates
│   ├── dashboard.html
│   ├── events.html
│   ├── event_detail.html
│   ├── raw_events.html
│   ├── raw_event_detail.html
│   ├── import.html
│   └── ...
├── static/css/
│   └── style.css          # Application styling
├── uploads/               # Import files (gitignored)
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
└── .gitignore
```

## Data Model

### Narrative Taxonomy
- **Format**: N.REGION.DOMAIN.NUMBER
- **Regions**: NEA (Northeast Asia), SEA (Southeast Asia), SAM (South America)
- **Domains**: ECO (Economics), POL (Politics), HYC (Hydrocarbons)
- **Example**: N.NEA.ECO.001 - Asian Wheezle Shortage

### Actor Format
- **Display**: LASTNAME, Firstname - Institution / Title
- **Example**: SIMPLETONE, Dorge - Board of Wheezles / Seat Member

## Development Status

This represents the initial event tracking assignation component of a larger Global Narratives analytical framework. The system successfully demonstrates:
- Structured data import and processing workflows
- Complex many-to-many relationship management
- User-friendly assignment interfaces
- Comprehensive audit trails

## Future Development

Potential enhancements include:
- Automated narrative suggestion algorithms
- Timeline visualization tools
- Search and filtering capabilities
- API endpoints for external integration
- Batch processing tools
- Advanced analytics and reporting

## License

© 2025 Mondium. All rights reserved.

This software and associated documentation files (the "Software") are proprietary and confidential. No part of this Software may be reproduced, distributed, or transmitted in any form or by any means, including photocopying, recording, or other electronic or mechanical methods, without the prior written permission of the copyright holder, except in the case of brief quotations embodied in critical reviews and certain other noncommercial uses permitted by copyright law.

For permission requests, contact editor@mondium.org