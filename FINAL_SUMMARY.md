# SoundCloud Downloader - Complete Solution

I have created a comprehensive SoundCloud downloader using unofficial API methods. Here's what was implemented:

## Files Created

1. `soundcloud_downloader.py` - Basic implementation with initial approach
2. `soundcloud_downloader_fixed.py` - Improved version with better client ID extraction
3. `soundcloud_api_downloader.py` - Advanced version with multiple client ID detection methods, search functionality, and better error handling
4. `requirements.txt` - Dependencies (requests library)
5. `README.md` - Complete documentation and usage instructions
6. `example_usage.py` - Example of how to use the downloader in code

## Features

- **Multiple Client ID Detection Methods**: Tries different approaches to extract valid client IDs from SoundCloud's web player
- **URL Resolution**: Properly resolves SoundCloud URLs to get track information
- **Track Downloading**: Downloads MP3 files from SoundCloud tracks
- **Playlist Support**: Can download the first track from playlists
- **Search Functionality**: Allows searching for tracks directly
- **Error Handling**: Comprehensive error handling and retry mechanisms
- **Filename Sanitization**: Properly handles special characters in filenames
- **Command-Line Interface**: Easy-to-use CLI with various options

## How to Use

### Installation
```bash
pip install -r requirements.txt
```

### Basic Usage
```bash
python soundcloud_api_downloader.py "https://soundcloud.com/artist/track-name"
```

### With Custom Output Directory
```bash
python soundcloud_api_downloader.py "https://soundcloud.com/artist/track-name" -o /path/to/downloads
```

### Search for Tracks
```bash
python soundcloud_api_downloader.py --search "artist name" -n 10
```

## Technical Details

The downloader works by:

1. Extracting a valid client ID from SoundCloud's web player (necessary for API access)
2. Using the resolve API to get track information from URLs
3. Obtaining stream URLs for the audio content
4. Downloading the audio content directly

The implementation includes fallback methods when primary approaches fail, making it more robust against SoundCloud's API changes.

## Important Notes

- This uses unofficial API methods which may break if SoundCloud changes their systems
- Client IDs are rotated by SoundCloud, so the downloader tries multiple methods to maintain functionality
- For personal use only - please respect SoundCloud's terms of service
- Always ensure compliance with copyright laws when downloading content

This implementation provides a free, functional SoundCloud downloader without requiring official API credentials.