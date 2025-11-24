"""
YouTube Content Fetcher
Handles fetching transcripts, metadata, and video information from YouTube
"""

import os
import re
from typing import Dict, List, Optional, Tuple
from datetime import timedelta
from youtube_transcript_api import YouTubeTranscriptApi
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class YouTubeFetcher:
    """Fetch YouTube video content including transcripts and metadata"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize YouTube fetcher

        Args:
            api_key: YouTube Data API v3 key (optional, only needed for metadata)
        """
        self.api_key = api_key or os.getenv('YOUTUBE_API_KEY')
        self.youtube = None
        if self.api_key:
            try:
                self.youtube = build('youtube', 'v3', developerKey=self.api_key)
            except Exception as e:
                logger.warning(f"Could not initialize YouTube API client: {e}")

    @staticmethod
    def extract_video_id(url: str) -> Optional[str]:
        """
        Extract video ID from various YouTube URL formats

        Args:
            url: YouTube URL or video ID

        Returns:
            Video ID or None if invalid
        """
        # If it's already just a video ID
        if re.match(r'^[A-Za-z0-9_-]{11}$', url):
            return url

        # Common YouTube URL patterns
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([A-Za-z0-9_-]{11})',
            r'youtube\.com\/watch\?.*?v=([A-Za-z0-9_-]{11})',
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)

        logger.error(f"Could not extract video ID from: {url}")
        return None

    def get_transcript(self, video_id: str, languages: List[str] = ['en']) -> Optional[Dict]:
        """
        Get transcript for a video

        Args:
            video_id: YouTube video ID
            languages: List of preferred language codes

        Returns:
            Dict with transcript data or None if unavailable
        """
        try:
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

            # Try to get transcript in preferred languages
            for lang in languages:
                try:
                    transcript = transcript_list.find_transcript([lang])
                    transcript_data = transcript.fetch()

                    # Format transcript with timestamps
                    formatted_segments = []
                    full_text = []

                    for entry in transcript_data:
                        timestamp = str(timedelta(seconds=int(entry['start'])))
                        text = entry['text']
                        formatted_segments.append({
                            'timestamp': timestamp,
                            'start_seconds': entry['start'],
                            'duration': entry['duration'],
                            'text': text
                        })
                        full_text.append(text)

                    return {
                        'video_id': video_id,
                        'language': lang,
                        'segments': formatted_segments,
                        'full_text': ' '.join(full_text),
                        'word_count': len(' '.join(full_text).split())
                    }
                except:
                    continue

            # If no manual transcript, try auto-generated
            try:
                transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
                transcript = transcript_list.find_generated_transcript(languages)
                transcript_data = transcript.fetch()

                formatted_segments = []
                full_text = []

                for entry in transcript_data:
                    timestamp = str(timedelta(seconds=int(entry['start'])))
                    formatted_segments.append({
                        'timestamp': timestamp,
                        'start_seconds': entry['start'],
                        'duration': entry['duration'],
                        'text': entry['text']
                    })
                    full_text.append(entry['text'])

                return {
                    'video_id': video_id,
                    'language': 'auto-generated',
                    'segments': formatted_segments,
                    'full_text': ' '.join(full_text),
                    'word_count': len(' '.join(full_text).split())
                }
            except:
                pass

            logger.error(f"No transcript available for video {video_id}")
            return None

        except Exception as e:
            logger.error(f"Error fetching transcript for {video_id}: {e}")
            return None

    def get_video_metadata(self, video_id: str) -> Optional[Dict]:
        """
        Get video metadata using YouTube Data API

        Args:
            video_id: YouTube video ID

        Returns:
            Dict with video metadata or None if unavailable
        """
        if not self.youtube:
            logger.warning("YouTube API client not initialized. Metadata unavailable.")
            return None

        try:
            request = self.youtube.videos().list(
                part='snippet,contentDetails,statistics',
                id=video_id
            )
            response = request.execute()

            if not response['items']:
                logger.error(f"No video found with ID: {video_id}")
                return None

            video = response['items'][0]
            snippet = video['snippet']
            content_details = video['contentDetails']
            statistics = video['statistics']

            # Parse duration (ISO 8601 format)
            duration_str = content_details['duration']
            duration_match = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', duration_str)
            hours = int(duration_match.group(1) or 0)
            minutes = int(duration_match.group(2) or 0)
            seconds = int(duration_match.group(3) or 0)
            duration_seconds = hours * 3600 + minutes * 60 + seconds

            return {
                'video_id': video_id,
                'title': snippet['title'],
                'description': snippet['description'],
                'channel_name': snippet['channelTitle'],
                'channel_id': snippet['channelId'],
                'published_at': snippet['publishedAt'],
                'duration': str(timedelta(seconds=duration_seconds)),
                'duration_seconds': duration_seconds,
                'view_count': int(statistics.get('viewCount', 0)),
                'like_count': int(statistics.get('likeCount', 0)),
                'comment_count': int(statistics.get('commentCount', 0)),
                'tags': snippet.get('tags', []),
                'category_id': snippet['categoryId'],
                'thumbnail_url': snippet['thumbnails']['high']['url'],
                'video_url': f"https://www.youtube.com/watch?v={video_id}"
            }

        except HttpError as e:
            logger.error(f"HTTP error fetching metadata for {video_id}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error fetching metadata for {video_id}: {e}")
            return None

    def get_playlist_videos(self, playlist_id: str) -> List[str]:
        """
        Get all video IDs from a playlist

        Args:
            playlist_id: YouTube playlist ID

        Returns:
            List of video IDs
        """
        if not self.youtube:
            logger.error("YouTube API client not initialized. Cannot fetch playlist.")
            return []

        try:
            video_ids = []
            next_page_token = None

            while True:
                request = self.youtube.playlistItems().list(
                    part='contentDetails',
                    playlistId=playlist_id,
                    maxResults=50,
                    pageToken=next_page_token
                )
                response = request.execute()

                for item in response['items']:
                    video_ids.append(item['contentDetails']['videoId'])

                next_page_token = response.get('nextPageToken')
                if not next_page_token:
                    break

            logger.info(f"Found {len(video_ids)} videos in playlist {playlist_id}")
            return video_ids

        except HttpError as e:
            logger.error(f"HTTP error fetching playlist {playlist_id}: {e}")
            return []
        except Exception as e:
            logger.error(f"Error fetching playlist {playlist_id}: {e}")
            return []

    def get_complete_video_data(self, video_url: str) -> Optional[Dict]:
        """
        Get complete data for a video (transcript + metadata)

        Args:
            video_url: YouTube URL or video ID

        Returns:
            Dict with complete video data or None if error
        """
        video_id = self.extract_video_id(video_url)
        if not video_id:
            return None

        logger.info(f"Fetching data for video: {video_id}")

        # Get transcript
        transcript = self.get_transcript(video_id)
        if not transcript:
            logger.warning(f"Could not fetch transcript for {video_id}")

        # Get metadata
        metadata = self.get_video_metadata(video_id)

        if not transcript and not metadata:
            logger.error(f"Could not fetch any data for video {video_id}")
            return None

        return {
            'video_id': video_id,
            'metadata': metadata,
            'transcript': transcript,
            'fetched_at': None  # Can add timestamp if needed
        }


if __name__ == "__main__":
    # Example usage
    from dotenv import load_dotenv
    load_dotenv('config/.env')

    fetcher = YouTubeFetcher()

    # Test with a video
    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    data = fetcher.get_complete_video_data(video_url)

    if data:
        print(f"Video: {data['metadata']['title']}")
        print(f"Duration: {data['metadata']['duration']}")
        print(f"Transcript words: {data['transcript']['word_count']}")
