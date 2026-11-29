#!/usr/bin/env python3
import os
import sys
import json
import argparse
from datetime import datetime
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.align import Align
from rich.tree import Tree
from rich.text import Text
from rich.theme import Theme

custom_theme = Theme({
    "info": "dim cyan",
    "warning": "magenta",
    "danger": "bold red",
    "success": "bold green",
    "title": "bold yellow",
    "value": "bold white"
})
console = Console(theme=custom_theme)

BANNER = r"""
[bold cyan]
   ▄████████    ▄█    █▄       ▄██████▄     ▄█     █▄     ▄████████    ▄████████ ███▄▄▄▄      ▄█     █▄     ▄████████ ███▄▄▄▄   
  ███    ███   ███    ███     ███    ███   ███     ███   ███    ███   ███    ███ ███▀▀▀██▄   ███     ███   ███    ███ ███▀▀▀██▄ 
  ███    █▀    ███    ███     ███    ███   ███     ███   ███    █▀    ███    ███ ███   ███   ███     ███   ███    █▀  ███   ███ 
  ███          ███    ███     ███    ███   ███     ███  ▄███▄▄▄▄       ███    ███ ███   ███   ███     ███  ▄███▄▄▄▄     ███   ███ 
▀███████████   ███    ███     ███    ███   ███     ███ ▀▀███▀▀▀▀     ▀███████████ ███   ███   ███     ███ ▀▀███▀▀▀▀     ███   ███ 
         ███   ███    ███     ███    ███   ███     ███   ███    █▄    ███    ███ ███   ███   ███     ███   ███    █▄    ███   ███ 
   ▄█    ███   ███    ███     ███    ███   ███     ███   ███    ███   ███    ███ ███   ███   ███     ███   ███    ███   ███   ███ 
 ▄████████▀    ████████▀       ▀██████▀    ████████▀    ██████████   ███    █▀   ▀█   █▀    ████████▀    ██████████   ███   ███ 
[/bold cyan]
[bold magenta]                [ Image Metadata Inspector & Modifier ] v1.0 [/bold magenta]
[dim white]                     Created for Termux & Linux by Kanha[/dim white]
"""

def print_banner():
    console.print(BANNER)

def get_gps_coords(gps_info):
    def to_decimal(values):
        d, m, s = values
        return float(d) + (float(m) / 60.0) + (float(s) / 3600.0)
    try:
        lat = to_decimal(gps_info[2])
        lat_ref = gps_info[1]
        lon = to_decimal(gps_info[4])
        lon_ref = gps_info[3]
        if lat_ref != "N": lat = -lat
        if lon_ref != "E": lon = -lon
        return lat, lon
    except Exception:
        return None

def extract_metadata(filepath):
    try:
        img = Image.open(filepath)
    except Exception as e:
        console.print(f"[danger]❌ Error opening image: {e}[/danger]")
        sys.exit(1)

    data = {
        "File Info": {
            "Filename": os.path.basename(filepath),
            "Directory": os.path.abspath(filepath),
            "Format": img.format,
            "Mode": img.mode,
            "Size": f"{img.width}x{img.height}",
            "File Size": f"{os.path.getsize(filepath) / 1024:.2f} KB"
        },
        "EXIF Data": {},
        "GPS Data": {},
        "Image Info (A to Z)": {}
    }

    # Extract standard info from img.info
    if img.info:
        for k, v in img.info.items():
            if isinstance(v, (str, int, float, bool)):
                data["Image Info (A to Z)"][k] = str(v)
            elif isinstance(v, bytes):
                data["Image Info (A to Z)"][k] = f"<bytes: {len(v)} length>"
            else:
                data["Image Info (A to Z)"][k] = str(type(v).__name__)

    exif = img.getexif()
    if not exif:
        return data

    # Standard EXIF loop
    for tag_id, value in exif.items():
        tag = TAGS.get(tag_id, tag_id)
        if tag == "GPSInfo":
            # FIX: Use get_ifd for reliable GPS data extraction
            gps_ifd = exif.get_ifd(34853) 
            if gps_ifd:
                gps_data = {}
                for gps_id, gps_val in gps_ifd.items():
                    gps_tag = GPSTAGS.get(gps_id, gps_id)
                    gps_data[gps_tag] = str(gps_val)
                data["GPS Data"] = gps_data
                
                coords = get_gps_coords(gps_ifd)
                if coords:
                    data["GPS Data"]["Decimal Coordinates"] = f"{coords[0]}, {coords[1]}"
        else:
            # Filter out giant binary blobs like MakerNote to prevent terminal crash
            if isinstance(value, bytes):
                data["EXIF Data"][tag] = f"<bytes: {len(value)} length>"
            else:
                data["EXIF Data"][tag] = str(value)
            
    return data

def display_metadata(meta):
    console.print()
    
    # File Info Table
    table_file = Table(title="[title]📁 File Information[/title]", show_header=True, header_style="bold cyan", box=None)
    table_file.add_column("Property", style="info", width=20)
    table_file.add_column("Value", style="value")
    for k, v in meta["File Info"].items():
        table_file.add_row(k, v)
    
    console.print(Panel(table_file, border_style="cyan", padding=(1, 2)))
    console.print()

    has_meta = False

    # EXIF Table
    if meta["EXIF Data"]:
        has_meta = True
        table_exif = Table(title="[title]📸 EXIF Metadata (Detailed)[/title]", show_header=True, header_style="bold magenta", box=None)
        table_exif.add_column("Tag", style="info", width=25)
        table_exif.add_column("Value", style="value")
        for k, v in meta["EXIF Data"].items():
            table_exif.add_row(k, v)
        console.print(Panel(table_exif, border_style="magenta", padding=(1, 2)))
        console.print()

    # GPS Table
    if meta["GPS Data"]:
        has_meta = True
        table_gps = Table(title="[title]📍 GPS Metadata[/title]", show_header=True, header_style="bold red", box=None)
        table_gps.add_column("Property", style="info", width=25)
        table_gps.add_column("Value", style="value")
        for k, v in meta["GPS Data"].items():
            table_gps.add_row(k, v)
        console.print(Panel(table_gps, border_style="red", padding=(1, 2)))
        console.print()

    # Image Info Table
    if meta["Image Info (A to Z)"]:
        has_meta = True
        table_info = Table(title="[title]🔍 Image Info (Raw / A to Z)[/title]", show_header=True, header_style="bold green", box=None)
        table_info.add_column("Key", style="info", width=25)
        table_info.add_column("Value", style="value")
        for k, v in meta["Image Info (A to Z)"].items():
            table_info.add_row(k, v)
        console.print(Panel(table_info, border_style="green", padding=(1, 2)))
        console.print()

    if not has_meta:
        console.print(Panel("[warning]⚠️ No EXIF, GPS, or Image Info found in this image.[/warning]", border_style="yellow", padding=(1, 2)))

def clean_metadata(filepath, output_path):
    try:
        img = Image.open(filepath)
        data = list(img.getdata())
        clean_img = Image.new(img.mode, img.size)
        clean_img.putdata(data)
        
        # Handle transparency for PNG
        if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
            clean_img.save(output_path, format=img.format, **img.info)
        else:
            clean_img.save(output_path, format=img.format)
            
        console.print(f"[success]✅ Metadata stripped successfully![/success]")
        console.print(f"[info]Saved to: {output_path}[/info]")
    except Exception as e:
        console.print(f"[danger]❌ Error cleaning image: {e}[/danger]")

def edit_metadata(filepath, output_path, key, value):
    try:
        img = Image.open(filepath)
        exif = img.getexif()
        
        # Find matching tag id for key (case-insensitive)
        target_id = None
        for tag_id, tag_name in TAGS.items():
            if tag_name.lower() == key.lower():
                target_id = tag_id
                break
                
        if target_id:
            exif[target_id] = value
            img.save(output_path, exif=exif)
            console.print(f"[success]✅ Successfully updated {key} to '{value}'![/success]")
            console.print(f"[info]Saved to: {output_path}[/info]")
        else:
            console.print(f"[danger]❌ Tag '{key}' not found in standard EXIF dictionary.[/danger]")
    except Exception as e:
        console.print(f"[danger]❌ Error editing image: {e}[/danger]")

def main():
    parser = argparse.ArgumentParser(description="SHADOW HEX - Image Metadata Tool")
    parser.add_argument("image", help="Path to the image file")
    parser.add_argument("--clean", action="store_true", help="Remove all metadata")
    parser.add_argument("--out", help="Output filename (for clean/edit)")
    parser.add_argument("--json", action="store_true", help="Export metadata as JSON")
    parser.add_argument("--edit", nargs=2, metavar=("TAG", "VALUE"), help="Edit specific EXIF tag (e.g., Artist 'Kanha')")
    
    args = parser.parse_args()

    if not os.path.exists(args.image):
        console.print(f"[danger]❌ File not found: {args.image}[/danger]")
        sys.exit(1)

    print_banner()

    with Progress(
        SpinnerColumn(spinner_name="dots12", style="bold cyan"),
        TextColumn("[progress.description]{task.description}"),
        transient=True
    ) as progress:
        task = progress.add_task("[bold yellow]Parsing Image Matrix & Extracting Metadata...", total=None)
        
        if args.clean:
            out = args.out or f"clean_{os.path.basename(args.image)}"
            progress.update(task, description="[bold red]Cleaning Metadata...")
            progress.stop()
            clean_metadata(args.image, out)
            
        elif args.edit:
            out = args.out or f"edited_{os.path.basename(args.image)}"
            tag, value = args.edit
            progress.update(task, description="[bold magenta]Editing EXIF Tags...")
            progress.stop()
            edit_metadata(args.image, out, tag, value)
            
        elif args.json:
            out = args.out or f"{os.path.splitext(os.path.basename(args.image))[0]}.json"
            meta = extract_metadata(args.image)
            with open(out, 'w') as f:
                json.dump(meta, f, indent=4)
            progress.stop()
            console.print(f"[success]✅ Metadata exported to {out}[/success]")
            
        else:
            meta = extract_metadata(args.image)
            progress.stop()
            display_metadata(meta)

if __name__ == "__main__":
    main()
