# 🚀 Luna Quick Start Guide

Get Luna up and running in 5 minutes!

## Prerequisites

- Python 3.11 or higher
- pip package manager
- (Optional) Anthropic or OpenAI API key

## Installation

### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/Python-Project-Luna.git
cd Python-Project-Luna
```

### Step 2: Set Up Virtual Environment

**Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Luna

```bash
pip install -e .
```

### Step 4: Configure

```bash
# Copy the example configuration
cp .env.example .env

# Edit .env with your settings
# At minimum, set your LAM API key:
# LUNA_LAM_API_KEY=sk-ant-your-key-here
```

### Step 5: Verify Installation

```bash
luna doctor
```

## First Run

### Interactive Mode (Recommended for First Time)

```bash
luna run
```

This will:
1. Show the Luna overlay window
2. Wait for your commands
3. Execute actions based on your input

### Basic Usage

Try these commands in the Luna overlay:

```
"search for Python tutorials"
"what time is it?"
"tell me about artificial intelligence"
"play some jazz music"
```

### Using Hotkey

1. Start Luna: `luna run`
2. Press `Ctrl+Shift+L` to summon the overlay
3. Type or speak your command
4. Press `ESC` to dismiss

## Common Tasks

### Enable/Disable Features

Edit `.env`:

```bash
# Enable hotword detection (requires microphone)
LUNA_HOTWORD_ENABLED=true

# Enable email (requires SMTP credentials)
LUNA_EMAIL_ENABLED=true
LUNA_EMAIL_USERNAME=your-email@gmail.com
LUNA_EMAIL_PASSWORD=your-app-password

# Adjust permissions
LUNA_ALLOW_FILE_WRITE=true
LUNA_ALLOW_FILE_DELETE=false
```

### Change Hotkey

```bash
# In .env
LUNA_HOTKEY_COMBINATION=ctrl+alt+l
# or
LUNA_HOTKEY_COMBINATION=cmd+space  # macOS
```

### Test Individual Actions

```bash
# List all actions
luna test-action

# Test web search
luna test-action web_search query="OpenAI"

# Test getting time
luna test-action get_current_time

# Test file listing
luna test-action list_directory path="."
```

## Troubleshooting

### "Module not found" Error

```bash
# Make sure you installed Luna
pip install -e .

# Verify installation
python -c "import luna; print(luna.__version__)"
```

### "API key not configured" Error

```bash
# Check your .env file
cat .env | grep LAM_API_KEY

# Make sure it's set correctly
LUNA_LAM_API_KEY=sk-ant-your-actual-key
```

### Hotkey Not Working

```bash
# On Linux, may need to run with sudo for global hotkey
sudo luna run

# Or disable hotkey and use hotword only
# In .env:
LUNA_HOTKEY_ENABLED=false
LUNA_HOTWORD_ENABLED=true
```

### Microphone Access

**Windows:**
- Settings → Privacy → Microphone → Allow apps

**macOS:**
- System Preferences → Security & Privacy → Microphone

**Linux:**
```bash
# Check audio devices
arecord -l

# Test microphone
arecord -d 3 test.wav && aplay test.wav
```

## Next Steps

1. **Read the full documentation**: See [README.md](README.md)
2. **Customize actions**: Check [CONTRIBUTING.md](CONTRIBUTING.md)
3. **Run in daemon mode**: `luna daemon` for background operation
4. **Join the community**: [GitHub Discussions](https://github.com/yourusername/Python-Project-Luna/discussions)

## Getting Help

- **Check logs**: `~/.luna/logs/luna.log`
- **Run diagnostics**: `luna doctor`
- **Report issues**: [GitHub Issues](https://github.com/yourusername/Python-Project-Luna/issues)

---

**Need more help?** See the full [README.md](README.md) or ask in [Discussions](https://github.com/yourusername/Python-Project-Luna/discussions)!

