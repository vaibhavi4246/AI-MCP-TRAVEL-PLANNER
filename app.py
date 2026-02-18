import re
import asyncio
from textwrap import dedent
from agno.agent import Agent
from agno.run.agent import RunOutput
from agno.tools.mcp import MultiMCPTools
from agno.tools.websearch import WebSearchTools
from agno.models.openai import OpenAIChat
from agno.models.groq import Groq
from icalendar import Calendar, Event
from datetime import datetime, timedelta
import streamlit as st
from datetime import date
import os
import plotly.graph_objects as go
import plotly.express as px
import folium
from streamlit_folium import st_folium
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from io import BytesIO
import sqlite3
import requests
import json
from geopy.geocoders import Nominatim

# ==================== CONFIGURATION ====================
# Get your FREE Groq API key from: https://console.groq.com/keys
# Then paste it below (or enter in the app if you uncomment the sidebar)
DEFAULT_GROQ_API_KEY = ""  # Leave empty for security - users get their own key
DEFAULT_AI_PROVIDER = "Groq (FREE Forever)"
# =======================================================

def generate_ics_content(plan_text: str, start_date: datetime = None) -> bytes:
    """
    Generate an ICS calendar file from a travel itinerary text.

    Args:
        plan_text: The travel itinerary text
        start_date: Optional start date for the itinerary (defaults to today)

    Returns:
        bytes: The ICS file content as bytes
    """
    cal = Calendar()
    cal.add('prodid','-//AI Travel Planner//github.com//')
    cal.add('version', '2.0')

    if start_date is None:
        start_date = datetime.today()

    # Split the plan into days
    day_pattern = re.compile(r'Day (\d+)[:\s]+(.*?)(?=Day \d+|$)', re.DOTALL)
    days = day_pattern.findall(plan_text)

    if not days:  # If no day pattern found, create a single all-day event with the entire content
        event = Event()
        event.add('summary', "Travel Itinerary")
        event.add('description', plan_text)
        event.add('dtstart', start_date.date())
        event.add('dtend', start_date.date())
        event.add("dtstamp", datetime.now())
        cal.add_component(event)
    else:
        # Process each day
        for day_num, day_content in days:
            day_num = int(day_num)
            current_date = start_date + timedelta(days=day_num - 1)

            # Create a single event for the entire day
            event = Event()
            event.add('summary', f"Day {day_num} Itinerary")
            event.add('description', day_content.strip())

            # Make it an all-day event
            event.add('dtstart', current_date.date())
            event.add('dtend', current_date.date())
            event.add("dtstamp", datetime.now())
            cal.add_component(event)

    return cal.to_ical()

def init_database():
    """Initialize SQLite database for storing trip history."""
    conn = sqlite3.connect('trip_history.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS trips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            destination TEXT NOT NULL,
            num_days INTEGER,
            budget INTEGER,
            preferences TEXT,
            start_date TEXT,
            itinerary TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            currency TEXT DEFAULT 'USD'
        )
    ''')
    conn.commit()
    conn.close()

def save_trip(destination: str, num_days: int, budget: int, preferences: str, start_date: str, itinerary: str, currency: str = "USD"):
    """Save a trip to the database."""
    conn = sqlite3.connect('trip_history.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO trips (destination, num_days, budget, preferences, start_date, itinerary, currency)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (destination, num_days, budget, preferences, start_date, itinerary, currency))
    conn.commit()
    conn.close()

def get_all_trips():
    """Get all saved trips from the database."""
    conn = sqlite3.connect('trip_history.db')
    c = conn.cursor()
    c.execute('SELECT * FROM trips ORDER BY created_at DESC')
    trips = c.fetchall()
    conn.close()
    return trips

def delete_trip(trip_id: int):
    """Delete a trip from the database."""
    conn = sqlite3.connect('trip_history.db')
    c = conn.cursor()
    c.execute('DELETE FROM trips WHERE id = ?', (trip_id,))
    conn.commit()
    conn.close()

def extract_budget_breakdown(itinerary_text: str, total_budget: int = 0) -> dict:
    """Extract budget information from itinerary text using regex patterns."""
    budget_data = {
        'Accommodation': 0,
        'Transportation': 0,
        'Food & Dining': 0,
        'Activities': 0,
        'Other': 0
    }
    
    # Try to find budget breakdown in the text
    lines = itinerary_text.lower().split('\n')
    for line in lines:
        if 'accommodation' in line or 'lodging' in line or 'hotel' in line or 'airbnb' in line:
            amounts = re.findall(r'[\$₹]\s*([0-9,]+)', line)
            if amounts:
                budget_data['Accommodation'] += sum([int(a.replace(',', '')) for a in amounts])
        elif 'transport' in line or 'flight' in line or 'taxi' in line or 'uber' in line:
            amounts = re.findall(r'[\$₹]\s*([0-9,]+)', line)
            if amounts:
                budget_data['Transportation'] += sum([int(a.replace(',', '')) for a in amounts])
        elif 'food' in line or 'dining' in line or 'restaurant' in line or 'meal' in line:
            amounts = re.findall(r'[\$₹]\s*([0-9,]+)', line)
            if amounts:
                budget_data['Food & Dining'] += sum([int(a.replace(',', '')) for a in amounts])
        elif 'activity' in line or 'attraction' in line or 'ticket' in line or 'entrance' in line:
            amounts = re.findall(r'[\$₹]\s*([0-9,]+)', line)
            if amounts:
                budget_data['Activities'] += sum([int(a.replace(',', '')) for a in amounts])
    
    # Check if we extracted any budget
    total = sum(budget_data.values())
    
    # If no breakdown found, create estimated distribution based on total budget
    if total == 0 and total_budget > 0:
        budget_data = {
            'Accommodation': int(total_budget * 0.40),  # 40%
            'Food & Dining': int(total_budget * 0.25),   # 25%
            'Transportation': int(total_budget * 0.15),  # 15%
            'Activities': int(total_budget * 0.15),      # 15%
            'Other': int(total_budget * 0.05)            # 5%
        }
        return budget_data
    elif total == 0:
        return None
    
    # Normalize to match total_budget if provided
    if total_budget > 0 and total != total_budget:
        ratio = total_budget / total
        budget_data = {k: int(v * ratio) for k, v in budget_data.items()}
        # Adjust for rounding errors
        adjusted_total = sum(budget_data.values())
        if adjusted_total != total_budget:
            # Add/subtract difference to largest category
            max_category = max(budget_data, key=budget_data.get)
            budget_data[max_category] += (total_budget - adjusted_total)
    
    return budget_data

def create_budget_chart(budget_data: dict):
    """Create a pie chart for budget breakdown."""
    if not budget_data or sum(budget_data.values()) == 0:
        return None
    
    # Filter out zero values
    filtered_data = {k: v for k, v in budget_data.items() if v > 0}
    
    fig = go.Figure(data=[go.Pie(
        labels=list(filtered_data.keys()),
        values=list(filtered_data.values()),
        hole=0.3,
        marker=dict(colors=['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8'])
    )])
    
    fig.update_layout(
        title="Budget Breakdown",
        showlegend=True,
        height=400,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    return fig

def get_weather_forecast(destination: str, start_date: date) -> dict:
    """Get weather forecast for destination using Open-Meteo (FREE forever, no API key)."""
    try:
        # Get coordinates for the destination
        geolocator = Nominatim(user_agent="travel_planner")
        location = geolocator.geocode(destination)
        
        if location:
            # Open-Meteo API (FREE - No API key needed)
            url = f"https://api.open-meteo.com/v1/forecast?latitude={location.latitude}&longitude={location.longitude}&current_weather=true&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=auto"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                current = data.get('current_weather', {})
                daily = data.get('daily', {})
                
                temp_min = daily.get('temperature_2m_min', [0])[0] if daily.get('temperature_2m_min') else 0
                temp_max = daily.get('temperature_2m_max', [0])[0] if daily.get('temperature_2m_max') else 0
                precipitation = daily.get('precipitation_probability_max', [0])[0] if daily.get('precipitation_probability_max') else 0
                
                # Weather code to condition mapping
                weather_codes = {
                    0: 'Clear Sky', 1: 'Mainly Clear', 2: 'Partly Cloudy', 3: 'Overcast',
                    45: 'Foggy', 48: 'Foggy', 51: 'Light Drizzle', 53: 'Drizzle',
                    55: 'Heavy Drizzle', 61: 'Light Rain', 63: 'Rain', 65: 'Heavy Rain',
                    71: 'Light Snow', 73: 'Snow', 75: 'Heavy Snow', 80: 'Rain Showers',
                    81: 'Rain Showers', 82: 'Heavy Rain Showers', 95: 'Thunderstorm'
                }
                
                condition = weather_codes.get(current.get('weathercode', 0), 'Partly Cloudy')
                
                return {
                    'temperature': f"{int(temp_min)}-{int(temp_max)}°C",
                    'condition': condition,
                    'humidity': 'N/A',
                    'precipitation': f"{int(precipitation)}%"
                }
    except Exception as e:
        pass
    
    # Fallback to estimated data
    return {
        'temperature': '20-28°C',
        'condition': 'Partly Cloudy',
        'humidity': 'N/A',
        'precipitation': '20%'
    }

def create_location_map(destination: str):
    """Create an interactive map centered on the destination."""
    try:
        # Use geopy to get coordinates
        geolocator = Nominatim(user_agent="travel_planner")
        location = geolocator.geocode(destination)
        
        if location:
            # Create map centered on destination
            m = folium.Map(location=[location.latitude, location.longitude], zoom_start=12)
            
            # Add marker for destination
            folium.Marker(
                [location.latitude, location.longitude],
                popup=destination,
                tooltip=destination,
                icon=folium.Icon(color='red', icon='info-sign')
            ).add_to(m)
            
            return m
        else:
            return None
    except Exception as e:
        return None

def generate_pdf(itinerary_text: str, destination: str, num_days: int, budget: int, currency_code: str = "USD", currency_symbol: str = "$", budget_breakdown: dict = None) -> bytes:
    """Generate a visually appealing PDF version of the itinerary."""
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY, TA_CENTER
    from reportlab.platypus import Table, TableStyle, PageBreak, HRFlowable
    from reportlab.lib.colors import HexColor
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    styles = getSampleStyleSheet()
    story = []
    
    # Define custom colors
    primary_color = HexColor('#3498db')
    secondary_color = HexColor('#2ecc71')
    accent_color = HexColor('#e74c3c')
    dark_gray = HexColor('#2c3e50')
    light_gray = HexColor('#ecf0f1')
    
    # Header with colored background
    header_data = [[f"✈ TRAVEL ITINERARY: {destination.upper()}"]]
    header_table = Table(header_data, colWidths=[7*inch])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), primary_color),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 18),
        ('TOPPADDING', (0, 0), (-1, -1), 15),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 15),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Trip summary box
    summary_data = [
        ['⏱ Duration', f'{num_days} days'],
        ['💰 Budget', f'{currency_symbol}{budget:,} {currency_code}'],
        ['📅 Trip Type', 'Custom AI-Generated Itinerary']
    ]
    summary_table = Table(summary_data, colWidths=[2*inch, 5*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), light_gray),
        ('BACKGROUND', (1, 0), (1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Add Budget Breakdown Table (matching interface)
    if budget_breakdown:
        budget_header = [["💰 BUDGET BREAKDOWN"]]
        budget_header_table = Table(budget_header, colWidths=[7*inch])
        budget_header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), secondary_color),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(budget_header_table)
        story.append(Spacer(1, 0.1*inch))
        
        # Create budget breakdown data
        breakdown_data = [['Category', 'Amount', 'Percentage']]
        total = sum(budget_breakdown.values())
        for category, amount in budget_breakdown.items():
            if amount > 0:
                percentage = (amount / total * 100) if total > 0 else 0
                breakdown_data.append([
                    category,
                    f'{currency_symbol}{amount:,}',
                    f'{percentage:.1f}%'
                ])
        breakdown_data.append(['TOTAL', f'{currency_symbol}{total:,}', '100%'])
        
        breakdown_table = Table(breakdown_data, colWidths=[3*inch, 2.5*inch, 1.5*inch])
        breakdown_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), light_gray),
            ('BACKGROUND', (0, -1), (-1, -1), light_gray),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(breakdown_table)
        story.append(Spacer(1, 0.3*inch))
    
    # Styles
    section_style = ParagraphStyle(
        'Section',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=primary_color,
        spaceAfter=10,
        spaceBefore=15,
        fontName='Helvetica-Bold'
    )
    
    content_style = ParagraphStyle(
        'Content',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        alignment=TA_JUSTIFY,
        spaceAfter=8
    )
    
    highlight_style = ParagraphStyle(
        'Highlight',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        leftIndent=20,
        spaceAfter=6,
        textColor=dark_gray
    )
    
    # Clean text
    clean_text = itinerary_text.replace('**', '').replace('*', '').replace('###', '').replace('##', '')
    clean_text = clean_text.replace('₹', 'INR ').replace('●', '-').replace('•', '-')
    clean_text = clean_text.replace('–', '-').replace('—', '-')
    clean_text = clean_text.replace('"', '"').replace('"', '"')
    clean_text = clean_text.replace(''', "'").replace(''', "'")
    
    lines = clean_text.split('\n')
    current_section = None
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Detect section headings
        is_heading = False
        if (line.isupper() and len(line) > 3 and len(line) < 80) or \
           any(line.startswith(prefix) for prefix in ['DAY ', 'Day ', 'TRIP ', 'ACCOMMODATION', 
                                                       'TRANSPORT', 'DINING', 'PRACTICAL', 
                                                       'OVERVIEW', 'RECOMMENDATIONS']):
            is_heading = True
            
        if is_heading:
            # Add colored section header
            if current_section is not None:
                story.append(Spacer(1, 0.1*inch))
                story.append(HRFlowable(width="100%", thickness=1, color=light_gray))
                story.append(Spacer(1, 0.1*inch))
            
            current_section = line
            
            # Create colored header box
            header_box_data = [[f"📍 {line}"]]
            header_box = Table(header_box_data, colWidths=[7*inch])
            header_box.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), secondary_color if 'DAY' in line.upper() else light_gray),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.white if 'DAY' in line.upper() else dark_gray),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 12),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            story.append(header_box)
            story.append(Spacer(1, 0.1*inch))
            
        else:
            # Format content with bullet points
            if line.startswith('-') or line.startswith('•'):
                line = '  ▸ ' + line[1:].strip()
                try:
                    story.append(Paragraph(line, highlight_style))
                except:
                    safe_text = line.encode('ascii', 'ignore').decode()
                    story.append(Paragraph(safe_text, highlight_style))
            else:
                # Regular content
                try:
                    story.append(Paragraph(line, content_style))
                except:
                    safe_text = line.encode('ascii', 'ignore').decode()
                    story.append(Paragraph(safe_text, content_style))
    
    # Footer
    story.append(Spacer(1, 0.3*inch))
    story.append(HRFlowable(width="100%", thickness=2, color=primary_color))
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.grey,
        alignment=TA_CENTER
    )
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("Generated by MCP AI Travel Planner | Plan your perfect journey!", footer_style))
    
    try:
        doc.build(story)
    except Exception as e:
        # Fallback to simple version
        story = [
            header_table,
            Spacer(1, 0.2*inch),
            summary_table,
            Spacer(1, 0.3*inch),
            Paragraph(clean_text.encode('ascii', 'ignore').decode(), content_style)
        ]
        doc.build(story)
    
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes

async def run_mcp_travel_planner(destination: str, num_days: int, preferences: str, budget: int, ai_provider: str, api_key: str, google_maps_key: str, currency_code: str = "USD", currency_symbol: str = "$"):
    """Run the MCP-based travel planner agent with real-time data access."""

    try:
        # Set Google Maps API key environment variable
        os.environ["GOOGLE_MAPS_API_KEY"] = google_maps_key

        # Initialize MCPTools with Airbnb MCP
        mcp_tools = MultiMCPTools(
            [
            "npx -y @openbnb/mcp-server-airbnb --ignore-robots-txt",
            "npx @gongrzhe/server-travelplanner-mcp",
            ],      
            env={
                "GOOGLE_MAPS_API_KEY": google_maps_key,
            },
            timeout_seconds=60,
        )   

        # Connect to Airbnb MCP server
        await mcp_tools.connect()

        # Select AI model based on provider (use 'in' to handle extras like emojis)
        if "Groq" in ai_provider:
            model = Groq(id="llama-3.3-70b-versatile", api_key=api_key)
        elif "Gemini" in ai_provider:
            from agno.models.google import Gemini
            model = Gemini(id="gemini-2.0-flash-exp", api_key=api_key)
        else:  # OpenAI
            model = OpenAIChat(id="gpt-4o", api_key=api_key)

        travel_planner = Agent(
            name="Travel Planner",
            role="Creates travel itineraries using Airbnb, Google Maps, and Google Search",
            model=model,
            description=dedent(
                """\
                You are a professional travel consultant AI that creates highly detailed travel itineraries directly without asking questions.

                You have access to:
                🏨 Airbnb listings with real availability and current pricing
                🗺️ Google Maps MCP for location services, directions, distance calculations, and local navigation
                🔍 Web search capabilities for current information, reviews, and travel updates

                ALWAYS create a complete, detailed itinerary immediately without asking for clarification or additional information.
                Use Google Maps MCP extensively to calculate distances between all locations and provide precise travel times.
                If information is missing, use your best judgment and available tools to fill in the gaps.
                """
            ),
            instructions=[
                "IMPORTANT: Never ask questions or request clarification - always generate a complete itinerary",
                "Research the destination thoroughly using all available tools to gather comprehensive current information",
                "Find suitable accommodation options within the budget using Airbnb MCP with real prices and availability",
                "Create an extremely detailed day-by-day itinerary with specific activities, locations, exact timing, and distances",
                "Use Google Maps MCP extensively to calculate distances between ALL locations and provide travel times",
                "Include detailed transportation options and turn-by-turn navigation tips using Google Maps MCP",
                "Research dining options with specific restaurant names, addresses, price ranges, and distance from accommodation",
                "Check current weather conditions, seasonal factors, and provide detailed packing recommendations",
                "Calculate precise estimated costs for EVERY aspect of the trip and ensure recommendations fit within budget",
                "Include detailed information about each attraction: opening hours, ticket prices, best visiting times, and distance from accommodation",
                "Add practical information including local transportation costs, currency exchange, safety tips, and cultural norms",
                "Structure the itinerary with clear sections, detailed timing for each activity, and include buffer time between activities",
                "Use all available tools proactively without asking for permission",
                "Generate the complete, detailed itinerary in one response without follow-up questions"
            ],
            tools=[mcp_tools, WebSearchTools()],
            add_datetime_to_context=True,
            markdown=True,
            debug_mode=False,
        )

        # Create the planning prompt
        prompt = f"""
        IMMEDIATELY create an extremely detailed and comprehensive travel itinerary for:

        Destination: {destination}
        Duration: {num_days} days
        Budget: {currency_symbol}{budget} {currency_code} total
        Preferences: {preferences}

        DO NOT ask any questions. Generate a complete, highly detailed itinerary now using all available tools.

        CRITICAL REQUIREMENTS:
        - Use Google Maps MCP to calculate distances and travel times between ALL locations
        - Include specific addresses for every location, restaurant, and attraction
        - Provide detailed timing for each activity with buffer time between locations
        - Calculate precise costs for transportation between each location
        - ALL COSTS MUST BE IN {currency_code} ({currency_symbol}) - Use current exchange rates if needed
        - Include opening hours, ticket prices, and best visiting times for all attractions
        - Provide detailed weather information and specific packing recommendations

        FORMATTING INSTRUCTIONS - IMPORTANT:
        - DO NOT use markdown headers with # symbols
        - Use clear section titles in BOLD or CAPS
        - Use bullet points (- or •) for lists
        - Use numbered lists (1., 2., 3.) for sequential items
        - Separate sections with blank lines
        - Make the output clean, professional, and easy to read
        - Use simple, clear paragraph formatting

        REQUIRED SECTIONS TO INCLUDE:

        TRIP OVERVIEW
        Provide a summary of the destination, total estimated cost breakdown, and detailed weather forecast.

        ACCOMMODATION OPTIONS
        List 3 specific Airbnb options with real prices, addresses, amenities, and distance from city center.

        TRANSPORTATION OVERVIEW
        Detail transportation options, costs, and recommendations for getting around.

        DAY-BY-DAY ITINERARY
        For each day, provide an extremely detailed schedule including:
        - Specific start/end times for each activity
        - Exact distances and travel times between locations (use Google Maps MCP)
        - Detailed descriptions of each location with addresses
        - Opening hours, ticket prices, and best visiting times
        - Estimated costs for each activity and transportation
        - Buffer time between activities for unexpected delays

        DINING RECOMMENDATIONS
        List specific restaurants with addresses, price ranges, cuisine types, and distance from accommodation.

        PRACTICAL INFORMATION
        Include:
        - Weather forecast with clothing recommendations
        - Currency exchange rates and costs
        - Local transportation options and costs
        - Safety information and emergency contacts
        - Cultural norms and etiquette tips
        - Communication options (SIM cards, WiFi, etc.)
        - Health and medical considerations
        - Shopping and souvenir recommendations

        Use Airbnb MCP for real accommodation data, Google Maps MCP for ALL distance calculations and location services, and web search for current information.
        Make reasonable assumptions and fill in any gaps with your knowledge.
        Generate the complete, highly detailed itinerary in one response without asking for clarification.
        Use clean, professional formatting WITHOUT # markdown headers.
        """

        response: RunOutput = await travel_planner.arun(prompt)
        return response.content

    finally:
        await mcp_tools.close()

def run_travel_planner(destination: str, num_days: int, preferences: str, budget: int, ai_provider: str, api_key: str, google_maps_key: str, currency_code: str = "USD", currency_symbol: str = "$"):
    """Synchronous wrapper for the async MCP travel planner."""
    return asyncio.run(run_mcp_travel_planner(destination, num_days, preferences, budget, ai_provider, api_key, google_maps_key, currency_code, currency_symbol))
    
# -------------------- Streamlit App --------------------
    
# Configure the page
st.set_page_config(
    page_title="MCP AI Travel Planner",
    page_icon="✈️",
    layout="wide"
)

# Initialize database
init_database()

# Initialize session state
if 'itinerary' not in st.session_state:
    st.session_state.itinerary = None
if 'current_destination' not in st.session_state:
    st.session_state.current_destination = None
if 'current_num_days' not in st.session_state:
    st.session_state.current_num_days = 0
if 'current_budget' not in st.session_state:
    st.session_state.current_budget = 0
if 'current_start_date' not in st.session_state:
    st.session_state.current_start_date = None
if 'current_currency' not in st.session_state:
    st.session_state.current_currency = "USD"
if 'current_currency_symbol' not in st.session_state:
    st.session_state.current_currency_symbol = "$"
if 'current_budget_breakdown' not in st.session_state:
    st.session_state.current_budget_breakdown = None

# Title and description
st.title("✈️ AI MCP Travel Planner")
st.caption("Plan your next adventure with AI Travel Planner using MCP servers for real-time data access")

# Create tabs for different sections
tab1, tab2 = st.tabs(["📝 Plan New Trip", "📚 Trip History"])

# Sidebar for API Key (shown if no default key)
with st.sidebar:
    st.header("🔑 Setup Required")
    
    if DEFAULT_GROQ_API_KEY == "":
        st.warning("⚠️ Please add your FREE Groq API key to get started!")
        st.info("""
        **Get your FREE API key (30 seconds):**
        1. Go to: https://console.groq.com/keys
        2. Sign up with Google/GitHub
        3. Create API key
        4. Paste below ⬇️
        """)
        ai_api_key = st.text_input("Groq API Key", type="password", help="100% Free forever - No credit card!")
        ai_provider = "Groq (FREE Forever)"
        google_maps_key = ""
    else:
        st.success("✅ API Key Configured")
        ai_api_key = DEFAULT_GROQ_API_KEY
        ai_provider = "Groq (FREE Forever)"
        google_maps_key = ""
    
    api_keys_provided = bool(ai_api_key)

# Main content (only shown if API keys are provided)
if api_keys_provided:
    # Tab 1: Plan New Trip
    with tab1:
        # Main input section
        st.header("🌍 Trip Details")

        col1, col2 = st.columns(2)

        with col1:
            destination = st.text_input("Destination", placeholder="e.g., Paris, Tokyo, New York")
            num_days = st.number_input("Number of Days", min_value=1, max_value=30, value=7)

        with col2:
            # Currency selector
            currency = st.selectbox(
                "Budget Currency",
                ["USD ($)", "INR (₹)"],
                help="Select your preferred currency"
            )
            
            # Extract currency code and symbol
            currency_code = currency.split()[0]  # USD or INR
            currency_symbol = "₹" if currency_code == "INR" else "$"
            
            # Set budget range based on currency
            if currency_code == "INR":
                min_budget = 8000
                max_budget = 800000
                default_budget = 150000
                step_budget = 5000
            else:  # USD
                min_budget = 100
                max_budget = 10000
                default_budget = 2000
                step_budget = 100
            
            budget = st.number_input(
                f"Budget ({currency_code})",
                min_value=min_budget,
                max_value=max_budget,
                step=step_budget,
                value=default_budget,
                help=f"Enter your total budget in {currency_code}"
            )
            start_date = st.date_input("Start Date", min_value=date.today(), value=date.today())

        # Preferences section
        st.subheader("🎯 Travel Preferences")
        preferences_input = st.text_area(
            "Describe your travel preferences",
            placeholder="e.g., adventure activities, cultural sites, food, relaxation, nightlife...",
            height=100
        )

        # Quick preference buttons
        quick_prefs = st.multiselect(
            "Quick Preferences (optional)",
            ["Adventure", "Relaxation", "Sightseeing", "Cultural Experiences",
             "Beach", "Mountain", "Luxury", "Budget-Friendly", "Food & Dining",
             "Shopping", "Nightlife", "Family-Friendly"],
            help="Select multiple preferences or describe in detail above"
        )

        # Combine preferences
        all_preferences = []
        if preferences_input:
            all_preferences.append(preferences_input)
        if quick_prefs:
            all_preferences.extend(quick_prefs)

        preferences = ", ".join(all_preferences) if all_preferences else "General sightseeing"

        # Weather widget
        if destination:
            st.subheader("🌤️ Weather Forecast")
            weather_data = get_weather_forecast(destination, start_date)
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Temperature", weather_data['temperature'])
            with col2:
                st.metric("Condition", weather_data['condition'])
            with col3:
                st.metric("Humidity", weather_data['humidity'])
            with col4:
                st.metric("Precipitation", weather_data['precipitation'])

        # Generate button
        col1, col2, col3 = st.columns([1, 1, 1])

        with col1:
            if st.button("🎯 Generate Itinerary", type="primary"):
                if not destination:
                    st.error("Please enter a destination.")
                elif not preferences:
                    st.warning("Please describe your preferences or select quick preferences.")
                else:
                    with st.spinner("🎯 Creating your personalized itinerary..."):
                        try:
                            # Calculate number of days from start date
                            response = run_travel_planner(
                                destination=destination,
                                num_days=num_days,
                                preferences=preferences,
                                budget=budget,
                                ai_provider=ai_provider,
                                api_key=ai_api_key,
                                google_maps_key=google_maps_key or "",
                                currency_code=currency_code,
                                currency_symbol=currency_symbol
                            )

                            # Store the response in session state
                            st.session_state.itinerary = response
                            st.session_state.current_destination = destination
                            st.session_state.current_num_days = num_days
                            st.session_state.current_budget = budget
                            st.session_state.current_start_date = start_date
                            st.session_state.current_currency = currency_code
                            st.session_state.current_currency_symbol = currency_symbol

                            # Save to database
                            save_trip(destination, num_days, budget, preferences, str(start_date), response, currency_code)

                            # Show MCP connection status
                            if "Airbnb" in response and ("listing" in response.lower() or "accommodation" in response.lower()):
                                st.success("✅ Your travel itinerary is ready with Airbnb data!")
                                st.info("🏨 Used real Airbnb listings for accommodation recommendations")
                            else:
                                st.success("✅ Your travel itinerary is ready!")
                                st.info("📝 Used general knowledge for accommodation suggestions (Airbnb MCP may have failed to connect)")

                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                            st.info("Please try again or check your internet connection.")

        with col2:
            if st.session_state.itinerary:
                # Generate the ICS file
                ics_content = generate_ics_content(
                    st.session_state.itinerary, 
                    datetime.combine(st.session_state.current_start_date, datetime.min.time())
                )

                # Provide the file for download
                st.download_button(
                    label="📅 Download Calendar",
                    data=ics_content,
                    file_name="travel_itinerary.ics",
                    mime="text/calendar"
                )

        with col3:
            if st.session_state.itinerary:
                # Generate PDF
                pdf_content = generate_pdf(
                    st.session_state.itinerary,
                    st.session_state.current_destination,
                    st.session_state.current_num_days,
                    st.session_state.current_budget,
                    st.session_state.current_currency,
                    st.session_state.current_currency_symbol,
                    budget_breakdown=st.session_state.get('current_budget_breakdown')
                )

                st.download_button(
                    label="📄 Download PDF",
                    data=pdf_content,
                    file_name=f"{st.session_state.current_destination}_itinerary.pdf",
                    mime="application/pdf"
                )

        # Display itinerary with visualizations
        if st.session_state.itinerary:
            st.header("📋 Your Travel Itinerary")
            
            # Create two columns for visualizations
            viz_col1, viz_col2 = st.columns(2)
            
            with viz_col1:
                # Budget breakdown chart
                budget_data = extract_budget_breakdown(
                    st.session_state.itinerary, 
                    st.session_state.current_budget
                )
                # Store in session state for PDF consistency
                st.session_state.current_budget_breakdown = budget_data
                if budget_data:
                    chart = create_budget_chart(budget_data)
                    if chart:
                        st.plotly_chart(chart, use_container_width=True)
                    
                    # Display budget table
                    st.subheader("💰 Budget Details")
                    total = sum(budget_data.values())
                    currency_sym = st.session_state.current_currency_symbol
                    for category, amount in budget_data.items():
                        if amount > 0:
                            percentage = (amount / total * 100) if total > 0 else 0
                            st.write(f"**{category}:** {currency_sym}{amount:,.0f} ({percentage:.1f}%)")
                    st.write(f"**Total Estimated:** {currency_sym}{total:,.0f}")
                    
                    # Show note if it's an estimated breakdown
                    if total == st.session_state.current_budget:
                        st.caption("📊 Standard budget distribution (40% accommodation, 25% food, 15% transport, 15% activities, 5% other)")
            
            with viz_col2:
                # Interactive map
                if st.session_state.current_destination:
                    st.subheader("🗺️ Location Map")
                    location_map = create_location_map(st.session_state.current_destination)
                    if location_map:
                        st_folium(location_map, width=500, height=400)
                    else:
                        st.info("Map not available for this location")
            
            # Display the full itinerary
            st.markdown("---")
            st.markdown(st.session_state.itinerary)
    
    # Tab 2: Trip History
    with tab2:
        st.header("📚 Your Saved Trips")
        
        trips = get_all_trips()
        
        if trips:
            st.write(f"**Total Trips:** {len(trips)}")
            st.markdown("---")
            
            for trip in trips:
                trip_id, destination, num_days, budget, preferences, start_date, itinerary, created_at = trip
                
                # Extract currency from saved data (default to USD if not saved)
                currency_display = "$" if len(trip) < 9 else trip[8] if trip[8] in ["USD", "INR"] else "USD"
                currency_sym = "₹" if currency_display == "INR" else "$"
                
                with st.expander(f"✈️ {destination} - {num_days} days (Budget: {currency_sym}{budget} {currency_display})"):
                    col1, col2, col3 = st.columns([2, 2, 1])
                    
                    with col1:
                        st.write(f"**Start Date:** {start_date}")
                        st.write(f"**Preferences:** {preferences}")
                        st.write(f"**Saved:** {created_at}")
                    
                    with col2:
                        if st.button(f"📖 Load This Trip", key=f"load_{trip_id}"):
                            st.session_state.itinerary = itinerary
                            st.session_state.current_destination = destination
                            st.session_state.current_num_days = num_days
                            st.session_state.current_budget = budget
                            st.session_state.current_start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
                            # Load currency (default to USD if not in old records)
                            saved_currency = currency_display if len(trip) >= 9 else "USD"
                            st.session_state.current_currency = saved_currency
                            st.session_state.current_currency_symbol = "₹" if saved_currency == "INR" else "$"
                            # Extract and store budget breakdown
                            st.session_state.current_budget_breakdown = extract_budget_breakdown(itinerary, budget)
                            st.success(f"Loaded trip to {destination}!")
                            st.rerun()
                    
                    with col3:
                        if st.button(f"🗑️ Delete", key=f"delete_{trip_id}"):
                            delete_trip(trip_id)
                            st.success("Trip deleted!")
                            st.rerun()
                    
                    # Show preview of itinerary
                    with st.container():
                        st.markdown("**Preview:**")
                        preview = itinerary[:500] + "..." if len(itinerary) > 500 else itinerary
                        st.text(preview)
        else:
            st.info("No saved trips yet. Create your first trip in the 'Plan New Trip' tab!")
            st.image("https://via.placeholder.com/600x300?text=Start+Planning+Your+Adventure", use_container_width=True)