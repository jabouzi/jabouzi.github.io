#!/usr/bin/env python3
import json
import os
import re

def split_camel_case(name):
    """Split camelCase into space-separated words."""
    # Insert space before uppercase letters that follow lowercase letters
    name = re.sub(r'([a-z])([A-Z])', r'\1 \2', name)
    # Insert space before uppercase letters that follow uppercase letters followed by lowercase
    name = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1 \2', name)
    return name

def clean_name(filename, is_fajr=False):
    """Clean the filename to extract the caller name."""
    # Remove .mp3 extension
    name = filename.replace('.mp3', '')

    # Remove number prefixes like "1-", "10-"
    name = re.sub(r'^\d+-', '', name)

    # For fajr files, remove Adhan-Al-Fajr and related suffixes
    if is_fajr:
        # Remove patterns like -Adhan-Al-Fajr-Misr, -Adhan-Fajr-Al-Kuwait, etc.
        name = re.sub(r'-?Adhan-?Al-?Fajr.*$', '', name, flags=re.IGNORECASE)
        name = re.sub(r'-?Adhan-?Fajr.*$', '', name, flags=re.IGNORECASE)
        name = re.sub(r'-?Fajr.*$', '', name, flags=re.IGNORECASE)

    # For location-based files starting with "Adhan"
    if name.startswith('Adhan'):
        # Remove "Adhan" prefix and extract location
        name = re.sub(r'^Adhan-?', '', name, flags=re.IGNORECASE)
        # Remove "From" prefix if present
        name = re.sub(r'^From-?', '', name, flags=re.IGNORECASE)
        # Remove "With" prefix if present
        name = re.sub(r'^With-?', '', name, flags=re.IGNORECASE)

    # Remove descriptive suffixes (location, year, makam info)
    suffixes_to_remove = [
        r'-sultanahmetMosque.*$',
        r'-mescidiEmevi.*$',
        r'-mescidiEzher.*$',
        r'-mescidiNebevi.*$',
        r'-mescidiAksa.*$',
        r'-turkiye.*$',
        r'-suriye.*$',
        r'-syria.*$',
        r'-bornovaMerkez.*$',
        r'-19\d{2}.*$',
        r'-20\d{2}.*$',
        r'-cut$',
        r'-sonundakiEzan.*$',
        r'-baghdadRadio.*$',
        r'-nihavendMakami.*$',
        r'-rastMakami.*$',
        r'-acemMakami.*$',
        r'-sabaMakami.*$',
        r'-sigaMakami.*$',
        r'-bayatMakami.*$',
        r'-hicazMakami.*$',
        r'-hicazMakam.*$',
        r'-kurdiMakami.*$',
        r'-veSela.*$',
        r'-libya.*$',
        r'-iraq.*$',
        r'-jazaer.*$',
        r'-kuwait.*$',
        r'-qahera.*$',
        r'-ummAlQuwain.*$',
        r'-doaa$',
        r'-withDoaa$',
        r'Ezan$',
        r'Ezan_.*$',
        r'Adhan$',
    ]

    for pattern in suffixes_to_remove:
        name = re.sub(pattern, '', name, flags=re.IGNORECASE)

    # Remove remaining hyphens and replace with spaces
    name = name.replace('-', ' ')
    # Remove underscores and replace with spaces
    name = name.replace('_', ' ')

    # Split camelCase
    name = split_camel_case(name)

    # Clean up multiple spaces
    name = re.sub(r'\s+', ' ', name).strip()

    # Remove trailing numbers that might have been left
    name = re.sub(r'\s+\d+$', '', name)

    # Fix common issues
    # Fix "mustafaIsmail" -> "Mustafa Ismail"
    name = re.sub(r'mustafaIsmail', 'Mustafa Ismail', name, flags=re.IGNORECASE)
    # Fix "Abdussamedfrom" -> "Abdussamed"
    name = re.sub(r'Abdussamedfrom.*', 'Abdussamed', name)
    # Fix "MuhammedSeyyidHasaneynfather" -> "Muhammed Seyyid Hasaneyn"
    name = re.sub(r'MuhammedSeyyidHasaneynfather.*', 'Muhammed Seyyid Hasaneyn', name)
    # Fix "Muhammmed" -> "Muhammed"
    name = name.replace('Muhammmed', 'Muhammed')
    # Fix "Albaniaarnavut" -> "Albania"
    name = re.sub(r'Albaniaarnavut.*', 'Albania', name)
    # Fix "Algeria Adhan" -> "Algeria"
    name = re.sub(r'Algeria Adhan', 'Algeria', name)
    # Fix "Jerusalem Adhan" -> "Jerusalem"
    name = re.sub(r'Jerusalem Adhan', 'Jerusalem', name)
    # Fix "Malaysia Adhan" -> "Malaysia"
    name = re.sub(r'Malaysia Adhan', 'Malaysia', name)
    # Fix "Syria Adhan" -> "Syria"
    name = re.sub(r'Syria Adhan', 'Syria', name)
    # Fix "Iran Ezan" -> "Iran"
    name = re.sub(r'Iran Ezan', 'Iran', name)
    # Fix "Turk Ezan" -> "Turk"
    name = re.sub(r'Turk Ezan', 'Turk', name)
    # Fix "Birecik Ezanfevzi Polat" -> "Birecik Fevzi Polat"
    name = re.sub(r'Birecik Ezanfevzi Polat', 'Birecik Fevzi Polat', name)
    # Fix "Ahmed Naina_ishak Dan_ezan" -> "Ahmed Naina"
    name = re.sub(r'Ahmed Naina.*', 'Ahmed Naina', name)
    # Fix "Ahmed abdu Rahman Darar" -> "Ahmed Abdurahman Darar"
    name = name.replace('Ahmed abdu Rahman Darar', 'Ahmed Abdurahman Darar')
    # Fix "Ibraheem jabr Abu Raheq" -> "Ibraheem Jabr Abu Raheq"
    name = name.replace('Ibraheem jabr Abu Raheq', 'Ibraheem Jabr Abu Raheq')
    # Fix "Muhammed Imran sabah" -> "Muhammed Imran"
    name = re.sub(r'Muhammed Imran sabah.*', 'Muhammed Imran', name)
    # Fix "With Ney" -> "Ney"
    name = re.sub(r'With Ney', 'Ney', name)
    # Fix "Ney.mp3" -> "Ney.mp3"
    name = re.sub(r'^Ney$', 'Ney', name)

    # Handle location-based files that start with "Al" or "Umm" etc.
    # These should keep the location name
    if name.startswith('Al') or name.startswith('Umm'):
        # Keep as is
        pass

    # Handle empty names - use the original filename
    if not name or name == '.' or name.startswith('-'):
        # Use the original filename without extension
        name = filename.replace('.mp3', '')
        # Remove number prefixes
        name = re.sub(r'^\d+-', '', name)
        # Replace hyphens with spaces
        name = name.replace('-', ' ')
        # Split camelCase
        name = split_camel_case(name)

    # Hosted filenames use underscores instead of spaces so URLs stay valid
    name = re.sub(r'\s+', '_', name.strip())

    return name

def get_files(directory):
    """Get all mp3 files in a directory."""
    files = []
    for f in os.listdir(directory):
        if f.endswith('.mp3'):
            files.append(f)
    return sorted(files)

def is_conforming(filename, base_name):
    """Return True if filename is already base_name.mp3 or base_name-N.mp3."""
    stem = filename[:-len('.mp3')]
    return stem == base_name or re.fullmatch(re.escape(base_name) + r'-\d+', stem) is not None

def rename_files(directory, is_fajr=False):
    """Rename files in a directory, leaving already-conforming names untouched."""
    files = get_files(directory)
    planned = [(filename, clean_name(filename, is_fajr)) for filename in files]
    # Reserve names that already follow the convention so reruns never shuffle duplicates
    used = {filename for filename, base_name in planned if is_conforming(filename, base_name)}
    renames = []

    for filename, base_name in planned:
        if filename in used:
            new_filename = filename
        else:
            new_filename = f"{base_name}.mp3"
            suffix = 2
            while new_filename in used:
                new_filename = f"{base_name}-{suffix}.mp3"
                suffix += 1
            used.add(new_filename)
        renames.append((filename, new_filename))

        # Rename the file
        old_path = os.path.join(directory, filename)
        new_path = os.path.join(directory, new_filename)

        if old_path != new_path:
            print(f"Renaming: {filename} -> {new_filename}")
            os.rename(old_path, new_path)
        else:
            print(f"No change: {filename}")

    return renames

def sorted_files(directory):
    """Return the MP3 filenames in a directory in display order."""
    return sorted(get_files(directory), key=lambda f: (f[:-len('.mp3')].lower(), f))

def display_name(filename):
    """Derive a display name by dropping .mp3 and turning hyphens/underscores into spaces."""
    name = filename[:-len('.mp3')] if filename.endswith('.mp3') else filename
    return re.sub(r'\s+', ' ', re.sub(r'[-_]', ' ', name)).strip()

def files_array_literal(files, indent='            '):
    """Render a JavaScript array body containing one quoted filename per line."""
    return ',\n'.join(f'{indent}"{f}"' for f in files)

def update_html(html_path, directory=None):
    """Regenerate the const files array in index.html from the MP3s on disk."""
    if directory is None:
        directory = os.path.dirname(html_path)
    files = sorted_files(directory)

    with open(html_path, 'r') as f:
        content = f.read()

    pattern = re.compile(r'(const\s+files\s*=\s*\[)(.*?)(\n(\s*)\];)', re.DOTALL)
    match = pattern.search(content)
    if not match:
        raise ValueError(f"No const files array found in {html_path}")
    item_indent = match.group(4) + '    '
    body = '\n' + files_array_literal(files, item_indent)
    content = content[:match.start(2)] + body + content[match.end(2):]

    with open(html_path, 'w') as f:
        f.write(content)

    print(f"Updated {html_path} ({len(files)} files)")

ADHAN_DIR = os.path.dirname(os.path.abspath(__file__))
MANIFEST_PATH = os.path.join(ADHAN_DIR, 'manifest.json')
# (label, directory, is_fajr, manifest category key)
DIRECTORIES = [
    ('Shia', os.path.join(ADHAN_DIR, 'shia'), False, 'shia'),
    ('Sunnah Fajr', os.path.join(ADHAN_DIR, 'sunnah', 'fajr'), True, 'sunnah_fajr'),
    ('Sunnah Other', os.path.join(ADHAN_DIR, 'sunnah', 'other'), False, 'sunnah_other'),
]
MANIFEST_ORDER = ['sunnah_fajr', 'sunnah_other', 'shia']

def update_manifest(manifest_path=MANIFEST_PATH):
    """Write manifest.json listing every MP3 per category from the files on disk."""
    directories = {key: directory for _, directory, _, key in DIRECTORIES}
    manifest = {
        key: [
            {'fileName': f, 'name': display_name(f)}
            for f in sorted_files(directories[key])
        ]
        for key in MANIFEST_ORDER
    }
    with open(manifest_path, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write('\n')
    print(f"Updated {manifest_path}")

def main():
    counts = {}
    for label, directory, is_fajr, _ in DIRECTORIES:
        print(f"=== Processing {label} Directory ===")
        renames = rename_files(directory, is_fajr=is_fajr)
        update_html(os.path.join(directory, 'index.html'), directory)
        counts[label] = len(renames)
        print()

    update_manifest()

    print("\n=== Renaming Complete ===")
    for label, count in counts.items():
        print(f"{label}: {count} files")

if __name__ == '__main__':
    main()
