#!/usr/bin/env python3
"""
Advanced SoundCloud Downloader using unofficial API
This script provides a more robust implementation with better client ID detection.
"""

import requests
import json
import os
import re
from urllib.parse import urlparse, parse_qs
import argparse
import sys
from typing import Optional, Dict, Any


class SoundCloudAPIDownloader:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://soundcloud.com/'
        })
        self.client_id = None
        self.resolved_client_id = False
    
    def get_client_id(self) -> str:
        """
        Extract client ID from SoundCloud web player or use fallback methods
        """
        if self.client_id and self.resolved_client_id:
            return self.client_id
            
        # Try multiple methods to get a valid client ID
        methods = [
            self._get_client_id_from_homepage,
            self._get_client_id_from_player_js,
            self._get_client_id_from_mobile_app
        ]
        
        for method in methods:
            try:
                client_id = method()
                if client_id:
                    self.client_id = client_id
                    self.resolved_client_id = True
                    return client_id
            except Exception as e:
                print(f"Method {method.__name__} failed: {e}")
                continue
        
        # If all methods fail, return a placeholder (will likely not work)
        print("Warning: Could not extract client ID, using placeholder. Downloads may fail.")
        return "a37nB38UUzZb1nGej9k61nB38UUzZb1n"
    
    def _get_client_id_from_homepage(self) -> Optional[str]:
        """Extract client ID from SoundCloud homepage"""
        response = self.session.get('https://soundcloud.com')
        response.raise_for_status()
        
        # Look for client_id in various formats in the page content
        patterns = [
            r'client_id["\']?\s*[:=]\s*["\']([a-zA-Z0-9]+)["\']',
            r'"client_id":"([a-zA-Z0-9]+)"',
            r"client_id[=:]['\"]([a-zA-Z0-9]+)['\"]"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, response.text)
            if match:
                return match.group(1)
        
        return None
    
    def _get_client_id_from_player_js(self) -> Optional[str]:
        """Extract client ID from SoundCloud's JavaScript files"""
        # Get the main page to find JS asset URLs
        response = self.session.get('https://soundcloud.com')
        response.raise_for_status()
        
        # Find JS asset URLs
        js_urls = re.findall(r'src="(https?://[^\s\'"]*\.js)"', response.text)
        
        # Filter for app or vendor JS files
        app_js_urls = [url for url in js_urls if 'app-' in url or 'bundle' in url or len(url) > 70]
        
        for js_url in app_js_urls[:3]:  # Check first 3 JS files
            try:
                js_response = self.session.get(js_url)
                js_response.raise_for_status()
                
                # Look for client ID in the JS content
                patterns = [
                    r'client_id["\']?\s*[:=]\s*["\']([a-zA-Z0-9]+)["\']',
                    r'"client_id":"([a-zA-Z0-9]+)"'
                ]
                
                for pattern in patterns:
                    match = re.search(pattern, js_response.text)
                    if match:
                        return match.group(1)
            except:
                continue
        
        return None
    
    def _get_client_id_from_mobile_app(self) -> Optional[str]:
        """Try to get client ID from mobile app endpoints (if available)"""
        # This is a fallback using known public endpoints
        try:
            # Try a public API endpoint that might return client requirements
            response = self.session.get('https://api-mobile.soundcloud.com/apps')
            if response.status_code == 200:
                # Parse response for client ID info
                pass  # This endpoint might not exist or provide client ID directly
        except:
            pass
        
        return None
    
    def resolve_url(self, url: str) -> Optional[Dict[Any, Any]]:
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
            if response.status_code == 401 or 'client_id' in str(e).lower():
                # Client ID might be invalid, clear it and try again
                self.resolved_client_id = False
                self.client_id = None
                print("Client ID may be invalid, trying to get a new one...")
                client_id = self.get_client_id()
                
                # Retry with new client ID
                params['client_id'] = client_id
                try:
                    response = self.session.get(resolve_url, params=params)
                    response.raise_for_status()
                    return response.json()
                except:
                    print("Retry with new client ID also failed")
                    return None
            return None
    
    def get_track_info(self, url: str) -> Optional[Dict[Any, Any]]:
        """
        Get track information from URL
        """
        return self.resolve_url(url)
    
    def get_track_stream_url(self, track_id: int) -> Optional[str]:
        """
        Get the stream URL for a track
        """
        client_id = self.get_client_id()
        
        stream_url = f"https://api-v2.soundcloud.com/media/soundcloud:tracks:{track_id}/stream/hls"
        params = {
            'client_id': client_id
        }
        
        try:
            response = self.session.get(stream_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            # HLS stream - get the master playlist URL
            if 'url' in data:
                return data['url']
        except requests.exceptions.RequestException as e:
            print(f"Error getting HLS stream: {e}")
        
        # Fallback to progressive stream
        try:
            progressive_url = f"https://api.soundcloud.com/tracks/{track_id}/stream"
            params = {'client_id': client_id}
            response = self.session.get(progressive_url, params=params)
            response.raise_for_status()
            return response.url
        except requests.exceptions.RequestException as e:
            print(f"Error getting progressive stream: {e}")
            return None
    
    def download_track(self, url: str, output_dir: str = "./downloads") -> bool:
        """
        Download a SoundCloud track
        """
        print(f"Attempting to download: {url}")
        
        # Resolve the URL to get track info
        track_data = self.get_track_info(url)
        
        if not track_data:
            print("Could not retrieve track information")
            return False
        
        # Handle different response types
        if track_data.get('kind') == 'track':
            track = track_data
        elif track_data.get('kind') == 'playlist':
            print("Playlist detected. Downloading first track...")
            if track_data.get('tracks'):
                track = track_data['tracks'][0]
                # Sometimes tracks in playlists don't have all the info, try to get full track data
                if 'media' not in track and 'id' in track:
                    track = self.get_track_info(f"https://soundcloud.com/{track['user']['permalink']}/{track['permalink']}")
            else:
                print("No tracks found in playlist")
                return False
        else:
            # The resolved data is the track itself
            track = track_data
        
        if not track:
            print("Could not retrieve complete track information")
            return False
        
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
    
    def search_tracks(self, query: str, limit: int = 10) -> Optional[Dict[Any, Any]]:
        """
        Search for tracks on SoundCloud
        """
        client_id = self.get_client_id()
        
        search_url = "https://api-v2.soundcloud.com/search/tracks"
        params = {
            'q': query,
            'limit': limit,
            'client_id': client_id
        }
        
        try:
            response = self.session.get(search_url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error searching for tracks: {e}")
            return None


def main():
    parser = argparse.ArgumentParser(
        description='Advanced SoundCloud Downloader using unofficial API',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "https://soundcloud.com/artist/track-name"
  %(prog)s "https://soundcloud.com/artist/track-name" -o /path/to/downloads
  %(prog)s --search "query" -n 5
        """
    )
    parser.add_argument('url', nargs='?', help='SoundCloud track URL to download')
    parser.add_argument('-o', '--output', default='./downloads', help='Output directory (default: ./downloads)')
    parser.add_argument('--search', dest='query', help='Search for tracks instead of downloading')
    parser.add_argument('-n', '--num-results', type=int, default=5, help='Number of search results (default: 5)')
    
    args = parser.parse_args()
    
    downloader = SoundCloudAPIDownloader()
    
    if args.query:
        # Search mode
        results = downloader.search_tracks(args.query, args.num_results)
        if results and 'collection' in results:
            print(f"Search results for '{args.query}':")
            for i, track in enumerate(results['collection'], 1):
                title = track.get('title', 'Unknown Title')
                user = track.get('user', {}).get('username', 'Unknown Artist')
                track_url = track.get('permalink_url', 'URL not available')
                print(f"{i}. {user} - {title}")
                print(f"   {track_url}")
        else:
            print("No search results found or error occurred")
    elif args.url:
        # Download mode
        success = downloader.download_track(args.url, args.output)
        
        if success:
            print("\nDownload completed successfully!")
        else:
            print("\nDownload failed!")
            sys.exit(1)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()