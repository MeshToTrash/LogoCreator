<p align="center">
  <img src="assets/icon.png" alt="MeshToTrash Grid Animator" width="120"/>
</p>

<h1 align="center">MeshToTrash Grid Animator</h1>

<p align="center">
  A grid-based animation tool for creating pixel art animations, logo reveals, and visual effects.
  <br/>
  Built for creators by <a href="http://www.meshtotrash.com">MeshToTrash</a>.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-1.0--alpha-blue"/>
  <img src="https://img.shields.io/badge/license-MIT-green"/>
  <img src="https://img.shields.io/badge/python-3.11%2B-blue"/>
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey"/>
</p>

---

## What is this?

MeshToTrash Grid Animator is a desktop tool for designing grid-based animations using circles and squares. Paint a pattern, pick an animation mode, export — done.

Originally built to animate the MeshToTrash pixel logo. Released free because pricing it would have been more work than building it.

---

## Download

**Just want the app?** Grab the latest release — no Python required.

→ [Download MeshToTrashAnimator.exe](https://github.com/MeshToTrash/GridAnimator/releases/latest)

> Note: The standalone release does not include MP4 export. Use PNG/JPG sequence and bring it into your editor of choice. If you need MP4, run from source and install MoviePy.

---

## Features

- **Grid canvas** — paint circles and squares on grids up to 64×64, with drag support
- **9 animation modes** — Left to Right, Right to Left, Top to Bottom, Spiral, Explosion, Meteor, and more
- **Animation preview** — play/pause the animation directly on the canvas before exporting
- **Image import** — load any image, auto-crop to square, convert to pixel art grid with colour quantization
- **Export formats** — PNG sequence, JPG sequence, MP4 video (source only), SVG static
- **Transparent background** — for compositing in After Effects, Premiere, DaVinci Resolve
- **Custom background colour** — pick any colour as canvas background
- **Color palette** — colours accumulate as you work
- **Frameless UI** — custom title bar, draggable window
- **English / Turkish** — more languages easy to add via JSON
- **Free** — personal and commercial use, no activation required

---

## Running from Source

### Requirements

- Python 3.11 or higher
- pip

### Steps

```bash
# 1. Clone
git clone https://github.com/MeshToTrash/GridAnimator.git
cd GridAnimator

# 2. Virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run
python main.py
```

### MP4 export

MP4 requires MoviePy, which is not in the default requirements due to its size:

```bash
pip install moviepy
```

---

## How to use

1. Open **Settings → Project Settings** to set grid size, cell size, FPS and duration
2. Pick a tool — circle `○`, square `■`, or eraser `⌫`
3. Pick a colour and paint on the canvas. Right-click to erase
4. Select an animation mode from the toolbar
5. Hit **▶** to preview the animation on canvas
6. Go to **Export** and choose your format
7. Import the sequence or video into your editor

### Image Import

Go to **File → Import Image** to convert any photo or graphic into a pixel art grid. The image is centre-cropped to a square, resized to your grid dimensions, and quantized to a limited colour palette. Use the sliders to control colour count and background threshold.

---

## Building the Executable

```bash
pip install pyinstaller
python build.py
```

Produces `dist/MeshToTrashAnimator.exe`. See `build.py` for details.

---

## Project File Format

Projects are saved as `.mtt` files — JSON under the hood, safe to version-control.

---

## Contributing

Pull requests are welcome. For major changes, open an issue first.

---

## License

MIT — free for personal and commercial use.

---

<p align="center">
  Made by <a href="http://www.meshtotrash.com">MeshToTrash</a>
  &nbsp;·&nbsp;
  <a href="https://ko-fi.com/meshtotrash">Ko-fi</a>
  &nbsp;·&nbsp;
  This application was built without employing, disturbing, or notifying any software developers.
</p>