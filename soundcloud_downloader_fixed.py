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
        self.client_id = None
    
    def get_client_id(self):
        """
        Extract client ID from SoundCloud web player
        """
        if self.client_id:
            return self.client_id
            
        try:
            # Get the SoundCloud homepage to find the client ID
            response = self.session.get('https://soundcloud.com')
            response.raise_for_status()
            
            # Look for client_id in the page content
            client_id_match = re.search(r'client_id[=:]["\']([a-zA-Z0-9]+)["\']', response.text)
            if client_id_match:
                self.client_id = client_id_match.group(1)
                return self.client_id
        except Exception as e:
            print(f"Error getting client ID from homepage: {e}")
        
        # Fallback: try getting from API resolution
        try:
            response = self.session.get('https://a-v2.sndcdn.com/assets/app-878cf389-1.js')
            # This is a common location for client ID in SoundCloud's JS files
            client_id_match = re.search(r'client_id[=:]["\']([a-zA-Z0-9]+)["\']', response.text)
            if client_id_match:
                self.client_id = client_id_match.group(1)
                return self.client_id
        except Exception as e:
            print(f"Error getting client ID from JS: {e}")
        
        # If all else fails, return a known public client ID (may not work)
        return "YOUR_CLIENT_ID_WOULD_BE_HERE"
    
    def resolve_url(self, url):
        """
        Resolve SoundCloud URL to get track/playlist information
        """
        client_id = self.get_client_id()
        
        resolve_url = "https://api-v2.soundcloud.com/resolve"
        params = {
            'url': url,
            'client_id': client_id
        }
        
        try:
            response = self.session.get(resolve_url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error resolving URL: {e}")
            return None
    
    def get_track_info(self, url):
        """
        Get track information
        """
        return self.resolve_url(url)
    
    def get_track_stream_url(self, track_id):
        """
        Get the stream URL for a track
        """
        client_id = self.get_client_id()
        
        stream_url = f"https://api.soundcloud.com/tracks/{track_id}/stream/progressive"
        params = {
            'client_id': client_id
        }
        
        try:
            response = self.session.get(stream_url, params=params)
            response.raise_for_status()
            return response.url
        except requests.exceptions.RequestException as e:
            print(f"Error getting stream URL: {e}")
            return None
    
    def download_track(self, url, output_dir="./downloads"):
        """
        Download a SoundCloud track
        """
        print(f"Attempting to download: {url}")
        
        # Resolve the URL to get track info
        track_info = self.get_track_info(url)
        
        if not track_info:
            print("Could not retrieve track information")
            return False
        
        # Handle different response types
        if track_info.get('kind') == 'track':
            track = track_info
        elif track_info.get('kind') == 'playlist':
            print("Playlist detected. Downloading first track...")
            if track_info.get('tracks'):
                track = track_info['tracks'][0]
            else:
                print("No tracks found in playlist")
                return False
        else:
            # If it's a URL resolution response, the actual track data is in the response
            if 'location' in track_info:
                # Follow the location header
                location = track_info['location']
                response = self.session.get(location)
                track = response.json()
            else:
                track = track_info
        
        print(f"Found track: {track.get('title', 'Unknown Title')} by {track.get('user', {}).get('username', 'Unknown Artist')}")
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Get the track ID
        track_id = track.get('id')
        if not track_id:
            print("Could not find track ID")
            return False
        
        # Get the stream URL
        stream_url = self.get_track_stream_url(track_id)
        if not stream_url:
            print("Could not retrieve stream URL")
            return False
        
        # Get the filename
        title = track.get('title', 'unknown')
        username = track.get('user', {}).get('username', 'unknown')
        # Sanitize filename
        filename = re.sub(r'[<>:"/\\|?*]', '_', f"{username} - {title}")
        filepath = os.path.join(output_dir, f"{filename}.mp3")
        
        print(f"Downloading to: {filepath}")
        
        # Download the track
        try:
            response = self.session.get(stream_url, stream=True)
            response.raise_for_status()
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=1024):
                    if chunk:
                        f.write(chunk)
                        
            print(f"Successfully downloaded: {filepath}")
            return True
        except requests.exceptions.RequestException as e:
            print(f"Error downloading track: {e}")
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