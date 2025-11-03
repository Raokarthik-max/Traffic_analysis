# AI Traffic Simulation Dashboard - Web Canvas Mode

Watch **two traffic simulations run side-by-side directly in your browser**!

- **Normal (Fixed Timer)**: Uses fixed green light timers with manual override capability
- **AI (Adaptive)**: Uses machine learning to adaptively adjust signal timings

## ✨ Features

- ✅ **Live simulations in browser** - No separate pygame windows needed
- ✅ Side-by-side comparison canvas
- ✅ Manual override controls for normal simulation
- ✅ Real-time metrics and performance tracking
- ✅ Original `main.py` remains untouched

## 🚀 Quick Start

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Start the dashboard:**
```bash
python app.py
```

3. **Open browser:**
Navigate to **http://localhost:5000**

4. **Click "▶ Start Simulations"** and watch both simulations run live in your browser!

## 🎮 How It Works

### Headless Rendering
- Both simulations run in **headless mode** (no pygame windows)
- Each simulation renders frames and exports them as PNG every frame
- Flask serves these frames to the web browser
- JavaScript draws frames to HTML5 canvas elements (~10 FPS)

### File Structure
```
project/
├── app.py                      # Flask server with frame streaming
├── main.py                     # ORIGINAL (untouched)
├── main_normal_web.py          # Headless with frame export
├── main_ai_web.py              # Headless AI with frame export
├── frames/
│   ├── frame_normal.png        # Latest normal sim frame
│   └── frame_ai.png            # Latest AI sim frame
├── static/
│   ├── index.html              # Dashboard with dual canvas
│   └── js/controller.js        # Canvas rendering logic
└── images/                     # Pygame assets
```

## 📊 Performance

- Frame export: ~30 FPS (simulation side)
- Web display: ~10 FPS (bandwidth optimized)
- Metrics update: 1 Hz
- No pygame windows required!

## 🎯 Manual Override

Use the control panel to force signals on the **Normal** simulation:
- **GREEN** - Force leg to green immediately
- **RED** - Force leg to red
- **YELLOW** - Transition to yellow
- **RELEASE** - Return to automatic control

## 📝 Notes

- Simulations run in **headless mode** using `SDL_VIDEODRIVER=dummy`
- Frames are scaled to 700x400 for web display
- Original `main.py` is never modified
- Works on all platforms (Windows, macOS, Linux)

## 🐛 Troubleshooting

**Simulations not appearing:**
- Wait 2-3 seconds after clicking Start
- Check browser console for errors
- Verify `frames/` directory is created

**Low frame rate:**
- Normal - this reduces bandwidth usage
- Increase `framesInterval` in controller.js for faster updates

**Images not loading:**
- Ensure `images/` folder contains all assets
- Check file permissions on `frames/` directory

Enjoy watching AI optimize traffic in real-time! 🚦✨