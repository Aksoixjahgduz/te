# SoundCloud Downloader

A free SoundCloud downloader using unofficial API methods. This tool allows you to download SoundCloud tracks without needing an official API key.

## Features

- Download individual tracks from SoundCloud
- Download tracks from playlists (first track)
- Automatic client ID detection
- Proper filename sanitization
- Command-line interface

## Installation

1. Clone this repository or download the script
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Basic usage:

```bash
python soundcloud_downloader_fixed.py "https://soundcloud.com/artist/track-name"
```

With custom output directory:

```bash
python soundcloud_downloader_fixed.py "https://soundcloud.com/artist/track-name" -o /path/to/downloads
```

## How It Works

This downloader uses SoundCloud's public API endpoints that are accessible without authentication. It works by:

1. Resolving the SoundCloud URL to get track information
2. Extracting the client ID from SoundCloud's web player (necessary for API access)
3. Getting the stream URL for the track
4. Downloading the audio file

## Important Notes

- This uses unofficial API methods and may break if SoundCloud changes their API
- Client IDs are rotated frequently by SoundCloud, so the downloader tries multiple methods to find a valid one
- This tool is for personal use only - please respect SoundCloud's terms of service
- Downloaded content should only be used in compliance with copyright laws

## Disclaimer

This tool is provided for educational purposes. Please make sure to use it responsibly and in compliance with SoundCloud's Terms of Service and applicable copyright laws. The authors are not responsible for any misuse of this tool.