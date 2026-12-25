
// {Context-Desc}
Feedback Form. For EsportBettingBot
{/Context-Desc}
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Feedback – ApexBettingBot</title>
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
      margin: 40px auto;
      background: #1e293b;
      border-radius: 16px;
      padding: 36px;
      box-shadow: 0 20px 40px rgba(0,0,0,0.4);
    }
    h1 {
      font-size: 1.6rem;
      margin-bottom: 8px;
      color: #f8fafc;
    }
    .subtitle {
      color: #94a3b8;
      margin-bottom: 28px;
    }
    label {
      display: block;
      margin-bottom: 6px;
      font-weight: 500;
      color: #cbd5e1;
    }
    input, textarea {
      width: 100%;
      padding: 12px 14px;
      margin-bottom: 20px;
      border: 1px solid #334155;
      border-radius: 8px;
      background: #0f172a;
      color: #f1f5f9;
      font-size: 1rem;
    }
    input:focus, textarea:focus {
      outline: none;
      border-color: #3b82f6;
      box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.25);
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
  </style>
</head>
<body>
  <div class="container">
    <h1>Send us Feedback</h1>
    <p class="subtitle">We read every message. Thanks for helping us improve ApexBettingBot!</p>

    <!-- Replace YOUR_FORM_ID with your real Formspree form ID -->
    <form action="https://formspree.io/f/YOUR_FORM_ID" method="POST">
      
      <label for="name">Your Name</label>
      <input type="text" id="name" name="name" required placeholder="John Doe">

      <label for="email">Email Address</label>
      <input type="email" id="email" name="email" required placeholder="you@example.com">

      <label for="feedback">Your Feedback</label>
      <textarea id="feedback" name="feedback" rows="6" required placeholder="Tell us what you think, ideas, bugs, or anything else..."></textarea>

      <button type="submit">Send Feedback</button>
    </form>
  </div>
</body>
</html>