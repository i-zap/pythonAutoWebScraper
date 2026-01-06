# 🚀 The Master Plan: Hybrid News App with MongoDB
### For BBC Scraper + NewsData.io + Android APK

This guide explains exactly how to handle your **two different news sources** (BBC & NewsData.io) when moving to a professional Cloud Database (MongoDB) for your App.

---

## 🧠 The "Golden Rule" for this Architecture
**The App should never fetching news directly from the source.** 
The App should only fetch news from **Your Database**.

### The Flow
1.  **The Workers (Backend Script):** Every 1-2 hours, a script wakes up, scrapes BBC, fetches NewsData.io, and **saves everything to MongoDB**.
2.  **The Database (MongoDB):** It holds all the articles safely in the cloud.
3.  **The App (Frontend):** When a user opens it, it just asks MongoDB: *"Give me the latest 20 articles."* It loads instantly.

---

## ✅ DO'S (Must Follow)

### 1. DO separate your data in MongoDB
Treat MongoDB like a file cabinet. Use two separate drawers (Collections):
*   `collection_bbc`: Only for articles scraped from BBC.
*   `collection_newsdata`: Only for articles from the API.
*   *Why?* If one source breaks or changes format, it won't break the other one.

### 2. DO use "Upsert" (Update/Insert)
When your scraper runs, it will see the same articles again (e.g., a major story stays on BBC for 2 days).
*   **Do not** just `.insert()`. You will get duplicates.
*   **DO** use `.update_one(..., upsert=True)`. This means: *"If this headline exists, do nothing (or update it). If it's new, add it."*

### 3. DO "Cache" the NewsData.io API
NewsData.io has a limit (e.g., 200 requests/day).
*   **DO NOT** call the NewsData API every time a user opens the app.
*   **DO** call it once per hour from your server, save the results to MongoDB, and let your users read from MongoDB 1,000 times for free.

### 4. DO use Environment Variables
*   **Never** write your MongoDB password directly in the code (e.g., `client = "mongodb+srv://user:password..."`).
*   **DO** use `os.environ.get("MONGO_URI")`.
*   *Why?* If you put the password in the code and upload it to GitHub, hackers can steal your database in seconds.

---

## ❌ DON'TS (Critical Mistakes)

### 1. DON'T Scrape on "Page Load"
*   **Bad:** User opens App -> Python Script starts scraping BBC -> User waits 10 seconds -> News appears.
*   **Result:** The user deletes your app because it's slow. BBC blocks your IP for spamming them.

### 2. DON'T mix formats blindly
*   BBC might have `summary`. NewsData has `description`.
*   **Don't** save them with different names in the DB.
*   **Do** standardize them before saving. Ensure every entry in MongoDB has exactly: `headline`, `image_url`, `source`, `published_at`.

### 3. DON'T rely on your laptop
*   For the APK to work 24/7, the database must be online (MongoDB Atlas) and the API must be online (Render).
*   **Don't** think the app will work if you just run `python run.py` on your laptop and turn the laptop off.

---

## 🛠️ The Roadmap: What to do next

If you are ready, here is the order of operations:

1.  **Account Setup:** Create a free account on [MongoDB Atlas](https://www.mongodb.com/atlas).
2.  **Connection:** Get your "Connection String" (it looks like a URL).
3.  **Code Upgrade:**
    *   Install `pymongo` and `dnspython`.
    *   Rewrite `article.py` (your model) to talk to MongoDB instead of SQLite.
    *   Update `scraper_service.py` to "Upsert" data to MongoDB.
4.  **Deploy:** Push code to Render.
5.  **Build APK:** Use WebIntoApp to turn the Render URL into an APK.

**Ready to write the MongoDB code? Just say "Start coding".**
