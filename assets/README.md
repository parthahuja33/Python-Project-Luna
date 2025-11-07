# Luna Assets

This directory contains assets for the Luna project.

## Contents

- **Icons**: Application icons for different platforms
- **Animations**: Lottie files for UI animations
- **Screenshots**: Demo images and GIFs for documentation
- **Sounds**: (Optional) Audio feedback files

## Adding Assets

### Icons

Place platform-specific icons here:

```
assets/
  icons/
    luna-logo.png (512x512)
    luna-logo.svg (vector)
    luna-tray-icon.png (32x32)
```

### Demo GIF

To create a demo GIF:

1. Run Luna: `luna run`
2. Use screen recording tool (e.g., OBS, LICEcap)
3. Trim to ~10 seconds showing key features
4. Optimize: `gifsicle -O3 --colors 256 demo.gif -o luna-demo.gif`
5. Place in `assets/luna-demo.gif`

### Lottie Animations (Optional)

For enhanced UI animations:

1. Create animation on [LottieFiles](https://lottiefiles.com/)
2. Export as JSON
3. Place in `assets/animations/`
4. Load in `ui/overlay.py`

## Usage in Code

```python
from pathlib import Path

ASSETS_DIR = Path(__file__).parent.parent / "assets"
ICON_PATH = ASSETS_DIR / "icons" / "luna-logo.png"
```

## License

All assets should be MIT-licensed or compatible.

