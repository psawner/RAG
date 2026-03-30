from youtube_transcript_api import YouTubeTranscriptApi
from yt_dlp import YoutubeDL


from langchain_core.documents import Document

def get_channel_videos_ids(channel_url: str, limit=50) -> list[str]:

    ydl_opts = {
        'extract_flat': True,
        'quiet': True,
        'playlistend': limit
    }

    video_ids = []

    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(channel_url, download=False)

        for entry in info.get('entries', []):
            if entry and 'id' in entry:
                video_ids.append(entry['id'])

        print(video_ids)
    return video_ids



def load_video(video_id: str) -> Document | None:
    try:
        trans = YouTubeTranscriptApi().fetch(video_id, languages=['hi', 'en'])

        text = " ".join(
            f"[{chunk.start:.2f}s] {chunk.text}"
            for chunk in trans
        )

        return Document(
            page_content=text,
            metadata={
                "source": f"https://www.youtube.com/watch?v={video_id}",
                "video_id": video_id,
                "type": "youtube",
                "length": len(trans)
            }
        )

    except Exception as e:
        print(f"Skipped video {video_id}: {e}")
        return None   


def load_youtube_channel(channel_url: str, limit=50):
    video_ids = get_channel_videos_ids(channel_url, limit)

    documents = []

    for vid in video_ids:
        doc = load_video(vid)
        if doc:
            documents.append(doc)

    return documents


# testing
channel_url = "https://www.youtube.com/@ApnaCollegeOfficial/videos"  

docs = load_youtube_channel(channel_url, limit=5)

print(f"Loaded {len(docs)} documents\n")

for i, doc in enumerate(docs[:2]):
    print(f"--- Document {i+1} ---")
    print("Metadata:", doc.metadata)
    print("Content preview:", doc.page_content[:300])
    print()