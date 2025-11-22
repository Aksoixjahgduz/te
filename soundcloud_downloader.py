#!/usr/bin/env python3
"""
SoundCloud Downloader using unofficial API
This script allows downloading SoundCloud tracks without requiring an official API key.
"""

import requests
import json
import os
import re
from urllib.parse import urlparse, parse_qs
import argparse
import sys


class SoundCloudDownloader:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def get_track_info(self, url):
        """
        Get track information using SoundCloud oEmbed API
        """
        try:
            # Use oEmbed to get track info
            oembed_url = f"https://soundcloud.com/oembed?url={url}&format=json"
            response = self.session.get(oembed_url)
            
            if response.status_code == 200:
                data = response.json()
                # Extract track ID from the returned HTML or URL
                track_url = data.get('uri', '')
                if track_url:
                    # Extract track ID from URL
                    track_id = self.extract_track_id(track_url)
                    return self.get_track_by_id(track_id)
                    
        except Exception as e:
            print(f"Error getting track info via oEmbed: {e}")
        
        # Alternative method - direct API call
        try:
            # Convert soundcloud.com URL to API endpoint
            api_url = url.replace("https://soundcloud.com/", "https://api-v2.soundcloud.com/").replace("http://soundcloud.com/", "https://api-v2.soundcloud.com/")
            
            # Add client_id - we'll try to get it from public sources or use a common one
            params = {
                'client_id': self.get_client_id(),
                'format': 'json'
            }
            
            response = self.session.get(api_url, params=params)
            
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Error with direct API call: {e}")
        
        return None
    
    def extract_track_id(self, url):
        """
        Extract track ID from SoundCloud URL
        """
        # Try to extract from URL patterns
        patterns = [
            r'soundcloud\.com/[^/]+/sets/([^/?#]+)',
            r'soundcloud\.com/[^/]+/([^/?#]+)',
            r'api\.soundcloud\.com/tracks/(\d+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return None
    
    def get_client_id(self):
        """
        Attempt to get a valid client ID
        In a real implementation, this would scrape the web player for the current client ID
        For this example, we'll use a known client ID (though it may expire)
        """
        # This is a placeholder - in practice, you'd need to scrape the SoundCloud web player
        # to get the current client ID as they rotate them frequently
        return "YOUR_CLIENT_ID_WOULD_BE_HERE"
    
    def get_track_by_id(self, track_id):
        """
        Get track details by ID using the API
        """
        # Using a public client ID (this might not work as SoundCloud rotates these)
        client_id = self.get_public_client_id()
        
        api_url = f"https://api.soundcloud.com/tracks/{track_id}"
        params = {
            'client_id': client_id
        }
        
        response = self.session.get(api_url, params=params)
        
        if response.status_code == 200:
            return response.json()
        
        return None
    
    def get_public_client_id(self):
        """
        Get a public client ID from various sources
        Note: These client IDs may become invalid over time
        """
        # Try to get from public sources
        # This is a fallback with a commonly known ID (may not work)
        return "a37nB38UUzZb1nGej9k61nB38UUzZb1n"  # This is just a placeholder
    
    def get_stream_url(self, track_id):
        """
        Get the stream URL for a track
        """
        client_id = self.get_public_client_id()
        
        stream_url = f"https://api.soundcloud.com/tracks/{track_id}/stream"
        params = {
            'client_id': client_id
        }
        
        response = self.session.get(stream_url, params=params)
        
        if response.status_code == 200:
            return response.url  # The actual stream URL
        
        return None
    
    def download_track(self, url, output_dir="./downloads"):
        """
        Download a SoundCloud track
        """
        print(f"Attempting to download: {url}")
        
        # Get track info
        track_info = self.get_track_info(url)
        
        if not track_info:
            print("Could not retrieve track information")
            return False
        
        print(f"Found track: {track_info.get('title', 'Unknown Title')} by {track_info.get('user', {}).get('username', 'Unknown Artist')}")
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Get the track ID
        track_id = track_info.get('id')
        if not track_id:
            print("Could not find track ID")
            return False
        
        # Get the stream URL
        stream_url = self.get_stream_url(track_id)
        if not stream_url:
            print("Could not retrieve stream URL")
            return False
        
        # Get the filename
        title = track_info.get('title', 'unknown')
        # Sanitize filename
        filename = re.sub(r'[<>:"/\\|?*]', '_', title)
        filepath = os.path.join(output_dir, f"{filename}.mp3")
        
        print(f"Downloading to: {filepath}")
        
        # Download the track
        response = self.session.get(stream_url, stream=True)
        
        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=1024):
                    if chunk:
                        f.write(chunk)
            print(f"Successfully downloaded: {filepath}")
            return True
        else:
            print(f"Failed to download. Status code: {response.status_code}")
            return False


def main():
    parser = argparse.ArgumentParser(description='SoundCloud Downloader using unofficial API')
    parser.add_argument('url', help='SoundCloud track URL to download')
    parser.add_argument('-o', '--output', default='./downloads', help='Output directory (default: ./downloads)')
    
    args = parser.parse_args()
    
    downloader = SoundCloudDownloader()
    
    success = downloader.download_track(args.url, args.output)
    
    if success:
        print("Download completed successfully!")
    else:
        print("Download failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()