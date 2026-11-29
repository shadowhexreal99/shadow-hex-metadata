# 🔥 SHADOW HEX

**SHADOW HEX** is a premium, advanced CLI tool for extracting, cleaning, and editing image metadata (EXIF/GPS). Built for Termux and Linux with a stunning terminal UI.

## ✨ Features
- **Extract EXIF Data**: Full EXIF extraction including camera model, settings, and timestamps.
- **GPS Location**: Extracts raw GPS data and converts it to Decimal Coordinates.
- **JSON Export**: Export all metadata to a structured JSON file.
- **Metadata Cleaner**: 100% removes all EXIF and GPS data from images (Privacy).
- **Metadata Editor**: Modify specific tags (like `Artist`, `Copyright`) without breaking the image.
- **Premium UI**: Uses the `rich` library for high-end tables, colors, and animations.

## 🚀 Installation (Termux & Linux)

```bash
# Update packages (Termux)
pkg update && pkg upgrade -y
pkg install python git -y

# Clone the repository
git clone https://github.com/shadowhexreal99/shadow-hex-metadata.git
cd shadow-hex-metadata

# Install dependencies
pip install -r requirements.txt

# Make executable
chmod +x shadow_hex.py
