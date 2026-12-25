{Context-Desc}
Formspree Endpoint to the request bot host Form on the Wiki
{/Context-Desc}

**Endpoint-Relay-wiki**
https://wikijs.apexmultitools.se/api/v2/bot-host-req.form/

**Formspree endppint**
https://formspree.io/f/xrpkoalp

**Cert**
höicboh 
to 2027:01:27 22:00 cst 

```
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Request Hosted ApexBettingBot</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #0f172a;
      color: #e2e8f0;
      line-height: 1.6;
      padding: 20px;
    }
    .container {
      max-width: 580px;
      margin: 0 auto;
      background: #1e293b;
      border-radius: 16px;
      overflow: hidden;
      box-shadow: 0 20px 40px rgba(0,0,0,0.4);
    }
    .banner {
      width: 100%;
      display: block;
    }
    .content {
      padding: 32px;
    }
    h1 {
      font-size: 1.5rem;
      margin-bottom: 8px;
      color: #f8fafc;
    }
    .subtitle {
      color: #94a3b8;
      margin-bottom: 28px;
      font-size: 0.95rem;
    }
    label {
      display: block;
      margin-bottom: 6px;
      font-weight: 500;
      color: #cbd5e1;
    }
    input, select, textarea {
      width: 100%;
      padding: 12px 14px;
      margin-bottom: 20px;
      border: 1px solid #334155;
      border-radius: 8px;
      background: #0f172a;
      color: #f1f5f9;
      font-size: 1rem;
    }
    input:focus, select:focus, textarea:focus {
      outline: none;
      border-color: #3b82f6;
      box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.25);
    }
    .radio-group {
      margin-bottom: 24px;
    }
    .radio-option {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 10px;
      cursor: pointer;
    }
    .radio-option input {
      width: auto;
      margin: 0;
    }
    button {
      width: 100%;
      padding: 14px;
      background: #3b82f6;
      color: white;
      border: none;
      border-radius: 8px;
      font-size: 1rem;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.2s;
    }
    button:hover {
      background: #2563eb;
    }
    .info-box {
      margin-top: 28px;
      padding: 16px;
      background: #0f172a;
      border-left: 4px solid #3b82f6;
      border-radius: 0 8px 8px 0;
      font-size: 0.95rem;
      color: #94a3b8;
    }
  </style>
</head>
<body>
  <div class="container">
    <img class="banner" src="https://github.com/multitools-ap-mvp/BettingBot-Media/blob/main/TwitchBettingBot-Banner.jpeg?raw=true" alt="ApexBettingBot Banner">
    
    <div class="content">
      <h1>Request Hosted ApexBettingBot</h1>
      <p class="subtitle">Fill out the form below and we’ll get your bot running on your Twitch channel.</p>

      <!-- Replace YOUR_FORM_ID with your real Formspree form ID -->
      <form action=" https://formspree.io/f/xrpkoalp  " method="POST">
        
        <label for="name">Your Name</label>
        <input type="text" id="name" name="name" required placeholder="John Doe">

        <label for="email">Email Address</label>
        <input type="email" id="email" name="email" required placeholder="you@example.com">

        <label for="twitch">Twitch Channel</label>
        <input type="text" id="twitch" name="twitch_channel" required placeholder="YourChannelName">

        <label>Bot Name Preference</label>
        <div class="radio-group">
          <label class="radio-option">
            <input type="radio" name="bot_name_choice" value="standard" checked>
            Keep the standard name: <strong>ApexBettingBot</strong>
          </label>
          <label class="radio-option">
            <input type="radio" name="bot_name_choice" value="custom">
            I want a custom bot name
          </label>
        </div>

        <label for="custom_name">Custom Bot Name (only if you selected custom)</label>
        <input type="text" id="custom_name" name="custom_bot_name" placeholder="Leave empty if using standard name">

        <button type="submit">Submit Host Request</button>
      </form>

      <div class="info-box">
        We will contact you as soon as possible.<br>
        We usually respond within <strong>24 hours</strong>.
      </div>
    </div>
  </div>
</body>
</html>
```

---


