```
┌─────────────────────────────────────────────────────────────┐
│                    USER INPUT                               │
│              (Product/Store URL)                            │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              MODULE 1: WEB SCRAPING                         │
│  • Extract product data (title, description, price, images) │
│  • Detect page type (store vs. product)                     │
│  • Parse structured data                                    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         MODULE 2: PRODUCT SELECTION (if store)              │
│  • Display product list                                     │
│  • User selects specific product                            │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         MODULE 3: AI PRODUCT ANALYSIS                       │
│  • Category identification                                  │
│  • Target audience profiling                                │
│  • USP extraction                                           │
│  • Competitive positioning                                  │
│  • Marketing angle recommendations                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         MODULE 4: SCRIPT GENERATION                         │
│  • Generate 3 unique ad scripts (30-45 seconds)             │
│  • Apply AIDA framework                                     │
│  • Optimize for platform (TikTok, Instagram, YouTube)       │
│  • Include hooks, benefits, CTAs                            │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         MODULE 5: SCRIPT SELECTION & REVIEW                 │
│  • User reviews scripts                                     │
│  • Selects preferred script                                 │
│  • Optional: Edit/customize                                 │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         MODULE 6: VOICE GENERATION                          │
│  • Convert script to speech (ElevenLabs)                    │
│  • Voice selection options                                  │
│  • Tone/speed customization                                 │
│  • Download audio file                                      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         MODULE 7: AVATAR VIDEO GENERATION                   │
│  • Integrate audio with AI avatar (HeyGen)                  │
│  • Avatar selection                                         │
│  • Background customization                                 │
│  • Video rendering (9:16 format)                            │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              FINAL OUTPUT                                   │
│  • Publication-ready video                                  │
│  • Campaign analytics data                                  │
│  • Export options (MP4, social media direct upload)         │
└─────────────────────────────────────────────────────────────┘
```

### DFD 

```
┌──────────┐
│   USER   │
└────┬─────┘
     │ 1. Product URL
     ▼
┌─────────────────┐
│  WEB SCRAPER    │◄────── E-commerce Website
└────┬────────────┘
     │ 2. Product Data (JSON)
     ▼
┌─────────────────┐
│  LangChain      │
│  + OpenAI GPT-4 │◄────── Prompt Templates
└────┬────────────┘
     │ 3. Analysis + Scripts
     ▼
┌─────────────────┐
│  USER REVIEW    │
└────┬────────────┘
     │ 4. Selected Script
     ▼
┌─────────────────┐
│  ElevenLabs     │◄────── Voice Settings
│  TTS API        │
└────┬────────────┘
     │ 5. Audio File (MP3)
     ▼
┌─────────────────┐
│  File Storage   │
│  (Local/Cloud)  │
└────┬────────────┘
     │ 6. Audio URL
     ▼
┌─────────────────┐
│  HeyGen API     │◄────── Avatar Config
└────┬────────────┘
     │ 7. Video URL
     ▼
┌─────────────────┐
│  Final Output   │
│  (MP4 Video)    │
└─────────────────┘
```
