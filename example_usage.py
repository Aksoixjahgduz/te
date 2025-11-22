#!/usr/bin/env python3
"""
Example usage of the SoundCloud Downloader
"""

import sys
import os
# Add the current directory to the path to import our module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from soundcloud_downloader_fixed import SoundCloudDownloader

def main():
    # Example URLs (replace with actual SoundCloud track URLs)
    example_urls = [
        "https://soundcloud.com/artist/track-name",
        "https://soundcloud.com/another-artist/another-track"
    ]
    
    downloader = SoundCloudDownloader()
    
    for url in example_urls:
        print(f"\nAttempting to download: {url}")
        success = downloader.download_track(url, output_dir="./downloads")
        
        if success:
            print("✓ Download completed successfully!")
        else:
            print("✗ Download failed!")

if __name__ == "__main__":
    print("SoundCloud Downloader Example")
    print("Note: Replace example URLs with actual SoundCloud track URLs")
    main()