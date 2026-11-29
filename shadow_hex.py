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
from rich.prompt import Prompt
from rich.align import Align

console = Console()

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
        console.print(f"[bold red]❌ Error opening image: {e}[/bold red]")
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
        "Raw Exif": {}
    }

    exif = img.getexif()
    if not exif:
        return data

    for tag_id, value in exif.items():
        tag = TAGS.get(tag_id, tag_id)
        if tag == "GPSInfo":
            gps_data = {}
            # FIX: Check if value is a dict before calling .items()
            if isinstance(value, dict):
                for gps_id, gps_val in value.items():
                    gps_tag = GPSTAGS.get(gps_id, gps_id)
                    gps_data[gps_tag] = str(gps_val)
                data["GPS Data"] = gps_data
                
                coords = get_gps_coords(value)
                if coords:
                    data["GPS Data"]["Decimal Coordinates"] = f"{coords[0]}, {coords[1]}"
        else:
            data["EXIF Data"][tag] = str(value)
            data["Raw Exif"][tag_id] = str(value)
            
    return data

def display_metadata(meta):
    console.print()
    
    # File Info Table
    table_file = Table(title="[bold green]📁 File Information[/bold green]", show_header=True, header_style="bold cyan")
    table_file.add_column("Property", style="dim")
    table_file.add_column("Value", style="bold white")
    for k, v in meta["File Info"].items():
        table_file.add_row(k, v)
    console.print(table_file)
    console.print()

    if not meta["EXIF Data"] and not meta["GPS Data"]:
        console.print(Panel("[bold yellow]⚠️ No EXIF or GPS metadata found in this image.[/bold yellow]", border_style="yellow"))
        return

    # EXIF Table
    if meta["EXIF Data"]:
        table_exif = Table(title="[bold green]📸 EXIF Metadata[/bold green]", show_header=True, header_style="bold magenta")
        table_exif.add_column("Tag", style="dim", width=30)
        table_exif.add_column("Value", style="bold white")
        for k, v in meta["EXIF Data"].items():
            table_exif.add_row(k, v)
        console.print(table_exif)
        console.print()

    # GPS Table
    if meta["GPS Data"]:
        table_gps = Table(title="[bold green]📍 GPS Metadata[/bold green]", show_header=True, header_style="bold red")
        table_gps.add_column("Property", style="dim", width=30)
        table_gps.add_column("Value", style="bold white")
        for k, v in meta["GPS Data"].items():
            table_gps.add_row(k, v)
        console.print(table_gps)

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
            
        console.print(f"[bold green]✅ Metadata stripped successfully![/bold green]")
        console.print(f"[dim]Saved to: {output_path}[/dim]")
    except Exception as e:
        console.print(f"[bold red]❌ Error cleaning image: {e}[/bold red]")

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
            console.print(f"[bold green]✅ Successfully updated {key} to '{value}'![/bold green]")
            console.print(f"[dim]Saved to: {output_path}[/dim]")
        else:
            console.print(f"[bold red]❌ Tag '{key}' not found in standard EXIF dictionary.[/bold red]")
    except Exception as e:
        console.print(f"[bold red]❌ Error editing image: {e}[/bold red]")

def main():
    parser = argparse.ArgumentParser(description="SHADOW HEX - Image Metadata Tool")
    parser.add_argument("image", help="Path to the image file")
    parser.add_argument("--clean", action="store_true", help="Remove all metadata")
    parser.add_argument("--out", help="Output filename (for clean/edit)")
    parser.add_argument("--json", action="store_true", help="Export metadata as JSON")
    parser.add_argument("--edit", nargs=2, metavar=("TAG", "VALUE"), help="Edit specific EXIF tag (e.g., Artist 'Kanha')")
    
    args = parser.parse_args()

    if not os.path.exists(args.image):
        console.print(f"[bold red]❌ File not found: {args.image}[/bold red]")
        sys.exit(1)

    print_banner()

    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
        task = progress.add_task("[cyan]Processing image...", total=None)
        
        if args.clean:
            out = args.out or f"clean_{os.path.basename(args.image)}"
            progress.stop()
            clean_metadata(args.image, out)
            
        elif args.edit:
            out = args.out or f"edited_{os.path.basename(args.image)}"
            tag, value = args.edit
            progress.stop()
            edit_metadata(args.image, out, tag, value)
            
        elif args.json:
            out = args.out or f"{os.path.splitext(os.path.basename(args.image))[0]}.json"
            meta = extract_metadata(args.image)
            with open(out, 'w') as f:
                json.dump(meta, f, indent=4)
            progress.stop()
            console.print(f"[bold green]✅ Metadata exported to {out}[/bold green]")
            
        else:
            meta = extract_metadata(args.image)
            progress.stop()
            display_metadata(meta)

if __name__ == "__main__":
    main()
