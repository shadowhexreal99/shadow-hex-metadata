# 🔥 SHADOW HEX

**SHADOW HEX** is a premium, advanced CLI tool for extracting, cleaning, and editing image metadata (EXIF/GPS). Built for Termux and Linux with a stunning terminal UI, deep extraction algorithms, and smooth animations.

## ✨ Features
- **Deep EXIF Extraction**: Grabs full EXIF data (camera model, settings, timestamps, maker notes).
- **Reliable GPS Parsing**: Uses low-level IFD parsing to ensure GPS coordinates are extracted even from stubborn images.
- **A to Z Image Info**: Dumps raw image info, ICC profiles, DPI, and software comments.
- **JSON Export**: Export all metadata into a clean, structured JSON file.
- **Metadata Cleaner**: 100% removes all EXIF and GPS data from images (Privacy Protection).
- **Metadata Editor**: Modify specific tags (like `Artist`, `Copyright`) safely.
- **Premium UI**: High-end terminal theme, smooth animated loading spinners, and beautiful panel tables.

---

## 🚀 Installation (Termux & Linux)

**1. Update packages and install Python:**
```bash
pkg update && pkg upgrade -y
pkg install python git -y
```

**2. Clone the repository:**
```bash
git clone https://github.com/shadowhexreal99/shadow-hex-metadata.git
cd shadow-hex-metadata
```

**3. Install dependencies:**
*(Note: If you get a `Pillow` error in Termux, run `pkg install python-pillow -y` first, then run the pip command)*
```bash
pip install -r requirements.txt
```

**4. Make the tool executable:**
```bash
chmod +x shadow_hex.py
```

---

## 📖 Usage Guide

The tool is built with a simple syntax: `python shadow_hex.py <image_file> [options]`

### 1. View Metadata (Premium Output)
Displays File Info, A to Z Image Info, EXIF Data, and GPS Data in beautifully formatted animated tables.
```bash
python shadow_hex.py photo.jpg
```
* *Explanation*: This is the default mode. It reads the image, extracts all hidden data (including deep GPS IFD), and prints it to your screen.

### 2. Export Metadata to JSON
Export all extracted data into a structured `.json` file for programmatic use.
```bash
python shadow_hex.py photo.jpg --json
```
* *Explanation*: Creates `photo.json` in the same directory.
* *Custom Output*: 
```bash
python shadow_hex.py photo.jpg --json --out my_data.json
```

### 3. Clean Metadata (Privacy Protection)
Removes **ALL** EXIF, GPS, and hidden data from the image. Perfect for protecting your privacy before sharing photos online.
```bash
python shadow_hex.py photo.jpg --clean
```
* *Explanation*: Creates a new, clean image named `clean_photo.jpg`. The original image remains untouched.
* *Custom Output*: 
```bash
python shadow_hex.py photo.jpg --clean --out safe_photo.jpg
```

### 4. Edit Metadata (Advanced)
Modifies specific EXIF tags (like changing the Artist name or Copyright) without destroying the rest of the data.
```bash
python shadow_hex.py photo.jpg --edit Artist "Kanha"
```
* *Explanation*: Creates `edited_photo.jpg` with the `Artist` tag changed to "Kanha".
* *Custom Output*: 
```bash
python shadow_hex.py photo.jpg --edit Artist "Kanha" --out watermarked.jpg
```
* *Other editable tags*: `Copyright`, `ImageDescription`, `Software`, etc.

---

### 🔍 Flags Reference

| Flag | Description |
|------|-------------|
| `<image>` | **(Required)** Path to your image file (JPEG, PNG, WEBP, etc.) |
| `--json` | Exports all extracted data into a JSON file. |
| `--clean` | Strips all metadata and saves a clean copy. |
| `--edit <TAG> <VALUE>` | Changes a specific EXIF tag to a new value. |
| `--out <filename>` | Specifies a custom output filename for `--json`, `--clean`, or `--edit`. |
| `--help` | Shows the help menu with all available commands. |

---

## 🛡️ License
MIT License - Created by **Kanha**
