# 🧩 Embeddable Hate Speech & Content Moderation Widget

A plug-and-play, framework-agnostic UI component (HTML + CSS + JS) designed to be integrated into any existing website, blog comment section, forum, or dashboard in less than 2 minutes.

---

## 🌟 Features

- **Zero External Dependencies:** Built with pure Vanilla JavaScript, modern HTML5, and scoped CSS.
- **No Style Conflicts:** All classes are prefixed with `hs-` to prevent collisions with Bootstrap, Tailwind, or custom site styles.
- **Real-time Probability Breakdown:** Displays animated progress bars for Hate Speech, Offensive Language, and Clean content.
- **Theming Ready:** Seamless Light and Dark modes with standard CSS variables.
- **Cross-Origin (CORS) Ready:** The backend `app.py` has built-in CORS headers so this widget can be hosted on any domain.
- **Keyboard Shortcuts:** Press `Ctrl + Enter` (or `Cmd + Enter`) to quickly analyze text.

---

## 🚀 Quick Integration (3 Steps)

### 1. Include the Stylesheet
Add the CSS in the `<head>` of your website:
```html
<link rel="stylesheet" href="path/to/embeddable_widget/widget.css">
```

### 2. Add the Widget HTML
Paste the markup from [`widget.html`](widget.html) wherever you want the widget to appear:
```html
<div id="hs-moderation-widget" class="hs-widget-card">
  <!-- Content from widget.html -->
</div>
```

### 3. Initialize the Script
Include `widget.js` before the closing `</body>` tag and instantiate `HateSpeechDetector`:
```html
<script src="path/to/embeddable_widget/widget.js"></script>
<script>
  const detector = new HateSpeechDetector({
    apiEndpoint: 'http://localhost:5000/predict', // URL to your Flask API
    theme: 'auto', // 'light', 'dark', or 'auto'
    onResult: (result) => {
      console.log('Classification Result:', result);
    }
  });
</script>
```

---

## ⚙️ Configuration Options

| Option | Type | Default | Description |
|---|---|---|---|
| `apiEndpoint` | `String` | `'http://localhost:5000/predict'` | Full URL of the prediction API endpoint |
| `containerId` | `String` | `'hs-moderation-widget'` | DOM element ID of the widget card |
| `theme` | `String` | `'auto'` | Color mode: `'light'`, `'dark'`, or `'auto'` (system preference) |
| `onResult` | `Function` | `null` | Callback executed on receiving a prediction result |
| `onError` | `Function` | `null` | Callback executed if an API error occurs |

---

## 💻 Try the Live Demo
Open `demo.html` in your browser to test the widget interactively!
