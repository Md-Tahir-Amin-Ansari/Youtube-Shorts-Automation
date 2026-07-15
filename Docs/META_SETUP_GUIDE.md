# 📘 Meta (Facebook) Automation Setup Guide

To automate posting Reels to your Facebook Page, we need two things: **Page ID** and a **Permanent Page Access Token**. Follow these steps to get them:

---

### Step 1: Create a Meta Developer App
1.  Go to the [Meta Developers Portal](https://developers.facebook.com/).
2.  Click **My Apps** > **Create App**.
3.  Select **Other** > **Business** (or "Business" if it's a newer interface).
4.  Give it a name (e.g., "Omnissiah Video Autoposter").

### Step 2: Get your Page ID
1.  Go to your Facebook Page.
2.  Click **About** > **Page Transparency** (or just look in the URL). 
3.  It's usually a long number. Save this.

### Step 3: Generate the Permanent Token (The "Secret Sauce")
Facebook tokens usually expire in 2 hours. We need one that lasts forever.
1.  Go to the [Graph API Explorer](https://developers.facebook.com/tools/explorer/).
2.  Select your **App** in the dropdown.
3.  Under **Permissions**, add these:
    - `pages_show_list`
    - `pages_read_engagement`
    - `pages_manage_posts`
    - `pages_manage_metadata`
    - `instagram_basic` (optional, for future IG use)
4.  Click **Generate Access Token**. Log in and select your Page.
5.  Copy this "Short-lived" token.

### Step 4: Upgrade to a Long-Lived Token
1.  Go to the [Access Token Tool](https://developers.facebook.com/tools/accesstoken/).
2.  Find your app and click **Debug** next to the token you just made.
3.  Click **Extend Access Token**. This gives you a 60-day token.
4.  To make it **Permanent**:
    - Use that 60-day token to query `/me/accounts` in the Graph Explorer.
    - The response will contain a `access_token` for your specific Page. **This token never expires.**

---

### Step 5: Save Credentials
Once you have the **Page ID** and the **Permanent Token**, put them in your `.env` file or tell me:
```env
FB_PAGE_ID=your_id_here
FB_PAGE_ACCESS_TOKEN=your_permanent_token_here
```

**I will then build the `fb_publisher.py` to handle the uploads!**
