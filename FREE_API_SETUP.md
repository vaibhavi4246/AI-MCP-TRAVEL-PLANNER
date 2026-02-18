# 🎉 100% FREE FOREVER - Quick Setup (30 seconds)

This app uses **FREE APIs** - just get your Groq API key and start planning! 🚀

## ✨ Quick Setup (30 seconds)

**Get your FREE Groq API key:**
1. Go to https://console.groq.com/keys
2. Sign up with Google/GitHub (no credit card!)
3. Click "Create API Key"
4. Copy the key
5. Paste in app sidebar when you run it

**That's it!** Start planning trips immediately.

---

## 🔧 Optional: Use Your Own API Key

If you want to use your own Groq API key (optional):

### Option 1: Update Code (Recommended)

1. Open `app.py`
2. Find line 29: `DEFAULT_GROQ_API_KEY = "gsk_..."`
3. Replace with your own Groq API key
4. Save and restart the app

### Option 2: Alternative AI Providers

Want to try different AI models? You can modify the code to use:

---

## 🤖 Available AI Providers

### Option A: Groq (Current Default) ⭐

**Why Groq?**
- ✅ 100% Free forever
- ✅ No credit card required
- ✅ Extremely fast (10x faster than OpenAI!)
- ✅ Generous rate limits
- ✅ Models: Llama 3.3 70B, Mixtral, Gemma
- ✅ **Already configured in app.py!**

**Get Your Own Key (Optional):**

1. **Go to:** https://console.groq.com/
2. **Sign up** with Google/GitHub (takes 30 seconds)
3. **Go to API Keys:** https://console.groq.com/keys
4. **Click "Create API Key"**
5. **Copy the key** (starts with `gsk_...`)
6. **Update `app.py` line 29** with your key

---

### Option B: Google Gemini (FREE)

**Why Gemini?**
- ✅ Free forever
- ✅ No credit card required
- ✅ 60 requests per minute
- ✅ Google's latest AI model
- ✅ High quality responses

**Setup to Use Gemini:**

1. **Go to:** https://ai.google.dev/
2. **Click "Get API Key in Google AI Studio"**
3. **Sign in with Google account**
4. **Click "Get API Key"** → **"Create API key in new project"**
5. **Copy the key**
6. **Modify `app.py` line 710** to select Gemini by default

---

### Option C: OpenAI GPT-4 (Paid - Not Recommended)

Only use if you already have OpenAI credits or want to pay.

1. **Go to:** https://platform.openai.com/api-keys
2. **Sign up** and add payment method
3. **Create API key**
4. **Note:** $5 free credits for new users, then pay-as-you-go

---

## 🗺️ Maps Configuration (OPTIONAL)

### FREE Option (Default): OpenStreetMap
- ✅ Already included - **NO API KEY NEEDED**
- ✅ 100% Free forever
- ✅ Works automatically with the app
- ✅ Shows destination on map

**No setup required!** Just uncheck "Use Google Maps MCP" in the sidebar.

---

### Paid Option: Google Maps (Optional)

**Only needed if you want:**
- Advanced route planning with MCP
- Real-time traffic data
- Detailed place information

**Setup:**
1. **Go to:** https://console.cloud.google.com/google/maps-apis/start
2. **Create project** and **enable APIs**
3. **Create credentials** → **API Key**
4. **Note:** $200/month free credits (usually more than enough)

---

## 🌤️ Weather (Built-in FREE)

**Open-Meteo API:**
- ✅ Already integrated
- ✅ No API key needed
- ✅ 100% Free forever
- ✅ Real-time weather data

**No setup required!** Weather forecast shows automatically.

---

## 📊 Complete FREE Setup Summary

| Feature | Service | API Key Needed? | Setup Required? | Cost |
|---------|---------|----------------|-----------------|------|
| **AI Planning** | Groq | ✅ Pre-loaded | ❌ No | $0 Forever |
| **Maps** | OpenStreetMap | ❌ No | ❌ No | $0 Forever |
| **Weather** | Open-Meteo | ❌ No | ❌ No | $0 Forever |
| **Geocoding** | Nominatim | ❌ No | ❌ No | $0 Forever |

**Total Setup Time: 0 minutes** ✅
**Total Cost: $0/month forever** 💰

---

## 🚀 Start Planning Immediately

### No Setup Required!
```bash
pip install -r requirements.txt
streamlit run app.py
```

**That's it!** Start generating travel itineraries instantly. ✨

---

## 🔧 Advanced: Customize Your Setup

### Want Your Own API Key?

**Step 1: Get Groq API Key**
- Groq: https://console.groq.com/keys

**Step 2: Update Code**
- Open `app.py`
- Line 29: Replace `DEFAULT_GROQ_API_KEY` value
- Save and restart

**Step 3: Enjoy!**
- Your custom key is now being used

---

## 💡 Pro Tips

### Best Free Combination:
- **AI:** Groq (fast + unlimited)
- **Maps:** OpenStreetMap (free)
- **Weather:** Open-Meteo (free)
- **Total Cost:** $0/month forever

### Rate Limits:
- **Groq:** Very generous, 14,400+ requests/day
- **Gemini:** 60 requests/minute (3,600+/hour)
- **More than enough for personal use!**

### If You Hit Limits:
- Create multiple Groq accounts (free)
- Switch between Groq and Gemini
- Both support unlimited accounts

---

## � Troubleshooting

### "Error generating itinerary"
- Check your internet connection
- Groq servers may be busy - wait 10 seconds and retry
- If persistent, get your own Groq key (https://console.groq.com/keys)

### "Invalid API Key" (If using custom key)
- Double-check you copied the entire key
- Make sure there are no extra spaces
- Verify the key is active on Groq console

---

## 📈 Cost Comparison

| Provider | Initial Credits | After Credits | Monthly Cost |
|----------|----------------|---------------|--------------|
| **Groq** | FREE Forever | FREE Forever | **$0** |
| **Gemini** | FREE Forever | FREE Forever | **$0** |
| **OpenAI** | $5 (3 months) | Pay per use | $10-50+ |

**Recommendation:** Use Groq or Gemini and pay **$0 forever**! 🎉

---

## 🎓 Why This Is Better

### Traditional Setup:
- ❌ OpenAI: Need credit card, $10-50/month
- ❌ Google Maps: Need credit card (but free tier)
- ❌ API configuration: 10-15 minutes
- 💰 Total: $10-50+/month + 15 min setup

### Our Zero-Setup Approach:
- ✅ Groq: Pre-configured, $0/month
- ✅ OpenStreetMap: Pre-configured, $0/month
- ✅ Open-Meteo: Pre-configured, $0/month
- ✅ Setup time: **0 minutes**
- 💰 **Total: $0/month FOREVER + INSTANT USE**

---

## 🎉 You're Already Set!

With the pre-configured Groq API, you can generate **unlimited travel itineraries** for **$0 cost** starting **right now**.

**Just run the app and start planning!** ✈️🌍

---

**Last Updated:** February 2026  
**Pre-Configured & Ready** | **Zero Setup** | **$0 Forever** | **Instant Use**
