# ✈️ AI MCP Travel Planner

An intelligent travel planning application powered by AI and Model Context Protocol (MCP) servers. Generate comprehensive, personalized travel itineraries with real-time data from Airbnb and web searches - **100% FREE FOREVER** with Groq API!

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.0+-red.svg)
![Groq](https://img.shields.io/badge/Groq-FREE-green.svg)
![Open-Meteo](https://img.shields.io/badge/Weather-Open--Meteo-blue.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🌟 Key Features

### 🤖 AI-Powered Planning
- **FREE Forever AI** - Pre-configured Groq Llama 3.3 70B (no credit card required)
- **Real-time Data** via MCP servers (Airbnb, OpenStreetMap)
- **Personalized Recommendations** based on preferences and budget
- **Multi-Currency Support** - Plan trips in USD ($) or INR (₹)

### 📊 Data Visualization
- **Interactive Budget Charts** - Colorful pie charts with Plotly
- **Location Maps** - FREE OpenStreetMap with Folium integration
- **Visual Budget Breakdown** - Automatically normalized to your budget
- **Professional PDF Export** - Colored headers, tables, and visual design

### 💾 Trip Management
- **SQLite Database** for persistent storage
- **Trip History** with load/delete functionality
- **Auto-save** all generated itineraries

### 📥 Export Options
- **📅 Calendar (.ics)** - Import to Google Calendar/Outlook
- **📄 Visual PDF** - Professional design with colored sections, tables, and icons
- **💾 Database** - Persistent local storage with multi-currency support

### 🌤️ Smart Features
- **Real Weather Forecasts** - FREE Open-Meteo API (no key required)
- **Budget Normalization** - Breakdown always matches your exact budget
- **Day-by-Day Schedules** with detailed timing
- **Transportation Planning** with FREE OpenStreetMap
- **Zero Configuration** - Pre-loaded API keys, ready to use instantly

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- **FREE Groq API Key** - Get yours at https://console.groq.com/keys (30 seconds, no credit card!)

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd MCP_travel_Planner
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the application**
```bash
streamlit run app.py
```

4. **Open in browser**
- The app will automatically open at `http://localhost:8501`
- If not, navigate to the URL shown in terminal

### First-Time Setup

**Get your FREE Groq API key (30 seconds):**
1. Go to https://console.groq.com/keys
2. Sign up with Google/GitHub (free, no credit card)
3. Click "Create API Key"
4. Copy the key
5. Paste in the app sidebar when you run it

**Then start planning:**
1. Enter destination, dates, budget
2. Choose currency (USD or INR)
3. Add preferences (adventure, relaxation, culture, etc.)
4. Click "Generate Itinerary"
5. Download PDF or Calendar file

## 📖 User Guide

### Planning a New Trip

1. Navigate to **"📝 Plan New Trip"** tab
2. Fill in trip details:
   - **Destination**: City or country name
   - **Number of Days**: 1-30 days
   - **Budget Currency**: USD ($) or INR (₹)
   - **Budget Amount**: Based on selected currency
   - **Start Date**: Trip start date
3. Add **Preferences**:
   - Type custom preferences (e.g., "adventure activities, cultural sites, local food")
   - Or click quick preference tags (Beach, Sightseeing, Food & Dining, etc.)
4. View **Real Weather Forecast** for your destination
5. Click **"🎯 Generate Itinerary"**
6. Wait for AI to create your personalized plan (typically 10-30 seconds)

### Viewing Your Itinerary

After generation, you'll see:
- **Budget Breakdown Chart** - Colorful pie chart with 5 categories (Accommodation, Food & Dining, Transportation, Activities, Other)
- **Interactive Map** - OpenStreetMap showing destination location
- **Detailed Budget Table** - Exact costs and percentages (always totaling your specified budget)
- **Complete Day-by-Day Itinerary** - Clean formatting without markdown symbols

### Exporting Your Trip

Three export options available:
1. **📅 Calendar** - Download .ics file for Google Calendar, Outlook, Apple Calendar
2. **📄 Visual PDF** - Professional PDF with:
   - Blue header with trip details
   - Green/gray colored section boxes
   - Budget breakdown table
   - Day-by-day itinerary with icons
   - Footer with generation date
3. **💾 Auto-saved** - Automatically saved to database with currency info

### Managing Trip History

1. Go to **"📚 Trip History"** tab
2. Browse all saved trips
3. **Expand** trip cards to see details
4. **Load** previous trips to view again
5. **Delete** trips you no longer need

## 🛠️ Technology Stack

| Component | Technology | Cost |
|-----------|-----------|------|
| **Backend** | Python 3.8+ | FREE |
| **Web Framework** | Streamlit | FREE |
| **AI Model** | Groq Llama 3.3 70B | **FREE Forever** |
| **Alternative AI** | Google Gemini 2.0, OpenAI GPT-4o | FREE/Paid |
| **Data Sources** | MCP Servers (Airbnb, OpenStreetMap) | FREE |
| **Weather API** | Open-Meteo | **FREE (no key)** |
| **Database** | SQLite3 | FREE |
| **Visualizations** | Plotly (charts), Folium (maps) | FREE |
| **PDF Generation** | ReportLab | FREE |
| **Geocoding** | Geopy + Nominatim | FREE |

## 📁 Project Structure

```
MCP_travel_Planner/
├── app.py                  # Main application file
├── requirements.txt        # Python dependencies
├── FEATURES.md            # Detailed feature documentation
├── README.md              # This file
└── trip_history.db        # SQLite database (auto-created)
```

## 🎯 Use Cases

- **Solo Travelers** - Get personalized itineraries
- **Families** - Plan family-friendly vacations
- **Budget Travelers** - Optimize spending
- **Adventure Seekers** - Find exciting activities
- **Business Trips** - Mix work with exploration
- **Group Travel** - Share PDF itineraries with friends

## 🔒 Privacy & Security

- **Pre-configured API** - Groq API key included in code (free tier, no abuse risk)
- **Trip data** stored locally in SQLite database
- **No cloud storage** - your data stays on your machine
- **No tracking** - complete privacy
- **Multi-currency data** - Currency preferences saved with each trip

## 🐛 Troubleshooting

### Common Issues

**"Error generating itinerary"**
- Check internet connection (required for Groq API and MCP servers)
- Try again with simpler preferences
- Ensure destination name is spelled correctly

**"Map not available"**
- Destination name may be misspelled
- Try using full city/country name (e.g., "Paris, France" instead of "Paris")
- Internet connection required for OpenStreetMap geocoding

**"Budget breakdown doesn't match my budget"**
- This has been fixed! Budget now automatically normalizes to your exact amount
- If issue persists, try regenerating the itinerary

**Database errors**
- Delete `trip_history.db` file
- Restart the application (will create new database)

## 📊 Sample Output

A typical itinerary includes:

### 1. Trip Overview
- Summary of destination
- Total estimated cost
- Weather forecast
- Best time to visit

### 2. Accommodation Options
- 3 Airbnb listings with real prices
- Addresses and amenities
- Distance from city center

### 3. Day-by-Day Schedule
- Specific timing for each activity
- Distances and travel times
- Opening hours and ticket prices
- Estimated costs

### 4. Dining Recommendations
- Restaurant names and addresses
- Price ranges and cuisine types
- Distance from accommodation

### 5. Practical Information
- Currency exchange
- Local transportation
- Safety tips
- Cultural norms
- Packing recommendations

## 🚀 Advanced Features

### Budget Optimization
The AI automatically:
- Distributes budget across categories
- Suggests budget-friendly alternatives
- Balances cost and experience
- Provides detailed cost breakdown

### Smart Scheduling
Itineraries include:
- Optimal activity timing
- Buffer time between locations
- Travel time calculations
- Best visiting hours for attractions

### Real-Time Data
Uses MCP servers for:
- Current Airbnb prices and availability
- Accurate distances (Google Maps)
- Up-to-date attraction information
- Current reviews and ratings

## 📝 Development

### Adding New Features

The codebase is modular and easy to extend:

1. **Helper Functions** - Add to top section
2. **UI Components** - Modify Streamlit sections
3. **Database Schema** - Update `init_database()`
4. **Export Formats** - Add new generation functions

### Testing

```bash
# Run the app locally
streamlit run app.py

# Test with different API keys
# Try various destinations and budgets
# Check database persistence
```

## 🤝 Contributing

Contributions welcome! Areas for improvement:

- ✅ ~~Real weather API integration~~ (Done: Open-Meteo)
- ✅ ~~Multi-currency support~~ (Done: USD, INR)
- ✅ ~~Visual PDF design~~ (Done: Colored sections, tables)
- Email sending functionality
- User authentication
- Trip comparison features
- Social sharing capabilities
- Mobile responsive design
- Additional currencies (EUR, GBP, JPY, etc.)
- Flight price integration

## 📄 License

MIT License - feel free to use this project for your portfolio!

## 🎓 Perfect for Portfolio

This project demonstrates:
- ✅ Full-stack web development with Streamlit
- ✅ AI/ML integration (Groq, Gemini, OpenAI)
- ✅ API consumption (multiple free services)
- ✅ Database design and SQL (SQLite with normalization)
- ✅ Data visualization (Plotly charts, Folium maps)
- ✅ Document generation (Visual PDF with ReportLab, ICS files)
- ✅ Multi-currency support
- ✅ Budget normalization algorithms
- ✅ User interface design (clean, professional)
- ✅ Async programming with MCP servers
- ✅ Error handling and data validation
- ✅ Real-world application with zero setup cost
- ✅ Cost optimization (100% free API usage)

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the detailed documentation in FEATURES.md
3. Ensure all dependencies are installed correctly

---

## 💰 Cost Analysis

| Service | Monthly Cost | Notes |
|---------|-------------|-------|
| Groq API | **$0** | Free forever, unlimited for personal use |
| Open-Meteo | **$0** | No API key required |
| OpenStreetMap | **$0** | Community-driven, no limits |
| Google Gemini | **$0** | 60 requests/min free tier |
| **TOTAL** | **$0/month** | 100% FREE! |

**Built with Python 🐍 | Powered by FREE AI 🤖 | Made with ❤️**

*Last Updated: February 2026*
