from flask import Flask, render_template, send_from_directory
from pathlib import Path
import re

app = Flask(__name__)

###############################################################################
#-- paths --#
###############################################################################

#-- linux --#
IMAGE_FOLDER = Path("/home/seth/Projects/Media_Server/images/")
PICTURE_FOLDER = Path("/home/seth/Projects/Media_Server/media/pictures")
VIDEO_FOLDER = Path("/home/seth/Projects/Media_Server/media/videos")
MUSIC_FOLDER = Path("/home/seth/Projects/Media_Server/media/music")
MOVIE_FOLDER = Path("/home/seth/Projects/Media_Server/media/movies")
SERIES_FOLDER = Path("/home/seth/Projects/Media_Server/media/TV")

#-- raspberry pi --#
#IMAGE_FOLDER = Path("/home/picloud/Media_Server-main/images/")
#PICTURE_FOLDER = Path("/media/picloud/CCC8-0FFF/Pictures")
#VIDEO_FOLDER = Path("/media/picloud/CCC8-0FFF/Videos")
#MUSIC_FOLDER = Path("/media/picloud/CCC8-0FFF/Music")
#MOVIE_FOLDER = Path("/media/picloud/CCC8-0FFF/movies")
#SERIES_FOLDER = Path("/media/picloud/CCC8-0FFF/series")

VIDEO_EXTS = {".mp4", ".mkv", ".m4v", ".webm"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
THUMB_NAMES = {"poster", "thumbnail", "thumb", "cover", "folder"}
TV_EXTS = VIDEO_EXTS | {".avi"}   # .avi kept from your old TV list (browsers can't play it)

def natural_key(text):
    """Sort 'Episode 2' before 'Episode 10' (and 'Season 2' before 'Season 10')."""
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", text)]

def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        return ""

def pick_thumbnail(folder):
    """Prefer poster/thumbnail/cover/..., otherwise the first image in the folder."""
    images = sorted(f for f in folder.iterdir()
                    if f.is_file() and f.suffix.lower() in IMAGE_EXTS)
    for f in images:
        if f.stem.lower() in THUMB_NAMES:
            return f
    return images[0] if images else None

def get_pictures():
    images = []
    if PICTURE_FOLDER.is_dir():
        for file in PICTURE_FOLDER.iterdir():
            if file.is_file() and file.suffix.lower() in {".jpg", ".jpeg", ".png"}:
                images.append(file.name)
        images.sort()
    return images

def get_videos():
    videos = []
    if VIDEO_FOLDER.is_dir():
        for file in VIDEO_FOLDER.iterdir():
            if file.is_file() and file.suffix.lower() in {".mp4", ".mkv"}:
                videos.append(file.name)
        videos.sort()
    return videos

def get_music():
    music = []
    if MUSIC_FOLDER.is_dir():
        for file in MUSIC_FOLDER.iterdir():
            if file.is_file() and file.suffix.lower() in {".mp3"}:
                music.append(file.name)
        music.sort()
    return music

def get_movies():
    """One entry per movie. Supports both layouts:
       media/movies/Movie Name/Movie Name.mp4 + poster.jpg + description.txt
       media/movies/Movie Name.mp4            (old layout: no thumbnail or description)
    """
    movies = []
    if not MOVIE_FOLDER.is_dir():
        return movies
    for entry in MOVIE_FOLDER.iterdir():
        if entry.is_file() and entry.suffix.lower() in VIDEO_EXTS:
            movies.append({
                "title": entry.stem,
                "video": entry.name,
                "thumb": None,
                "description": "",
            })
        elif entry.is_dir():
            videos = sorted(f for f in entry.iterdir()
                            if f.is_file() and f.suffix.lower() in VIDEO_EXTS)
            if not videos:
                continue
            thumb = pick_thumbnail(entry)
            movies.append({
                "title": entry.name,
                "video": videos[0].relative_to(MOVIE_FOLDER).as_posix(),
                "thumb": thumb.relative_to(MOVIE_FOLDER).as_posix() if thumb else None,
                "description": read_text(entry / "description.txt"),
            })
    movies.sort(key=lambda m: m["title"].lower())
    return movies

def list_episodes(folder):
    files = sorted((f for f in folder.iterdir()
                    if f.is_file() and f.suffix.lower() in TV_EXTS),
                   key=lambda f: natural_key(f.name))
    return [{"title": f.stem, "video": f.relative_to(SERIES_FOLDER).as_posix()}
            for f in files]

def get_tvshows():
    """One entry per show. Layout:
       media/TV/Show Name/poster.jpg
       media/TV/Show Name/description.txt      (optional)
       media/TV/Show Name/Season 1/<episode files>
       media/TV/Show Name/Season 2/<episode files>
       Episodes sitting directly in the show folder are grouped as "Episodes".
       A loose video file in media/TV/ becomes a one-episode show (old layout).
    """
    shows = []
    if not SERIES_FOLDER.is_dir():
        return shows
    for entry in SERIES_FOLDER.iterdir():
        if entry.is_file() and entry.suffix.lower() in TV_EXTS:
            shows.append({
                "title": entry.stem,
                "thumb": None,
                "description": "",
                "seasons": [{"name": "Episodes",
                             "episodes": [{"title": entry.stem, "video": entry.name}]}],
            })
        elif entry.is_dir():
            seasons = []
            subfolders = sorted((d for d in entry.iterdir() if d.is_dir()),
                                key=lambda d: natural_key(d.name))
            for sub in subfolders:
                episodes = list_episodes(sub)
                if episodes:
                    seasons.append({"name": sub.name, "episodes": episodes})
            loose = list_episodes(entry)
            if loose:
                seasons.append({"name": "Episodes", "episodes": loose})
            if not seasons:
                continue
            thumb = pick_thumbnail(entry)
            shows.append({
                "title": entry.name,
                "thumb": thumb.relative_to(SERIES_FOLDER).as_posix() if thumb else None,
                "description": read_text(entry / "description.txt"),
                "seasons": seasons,
            })
    shows.sort(key=lambda s: s["title"].lower())
    return shows

#--templates--#
@app.route("/")
def index():
    return render_template("index.html", images=get_pictures())

@app.route("/folders")
def folders():
    return render_template("folders.html", images=get_pictures())

@app.route("/pictures")
def pictures():
    return render_template("pictures.html", images=get_pictures())

@app.route("/videos")
def videos():
    return render_template("videos.html", images=get_videos())

@app.route("/music")
def music():
    return render_template("music.html", images=get_music())

@app.route("/movies")
def movies():
    return render_template("movie.html", images=get_movies())

@app.route("/series")
def series():
    return render_template("tvshows.html", images=get_tvshows())


#--get paths--#
@app.route("/images/<path:filename>")
def image(filename):
    return send_from_directory(IMAGE_FOLDER, filename)

@app.route("/pictures/<path:filename>")
def picture(filename):
    return send_from_directory(PICTURE_FOLDER, filename)

@app.route("/videos/<path:filename>")
def video(filename):
    return send_from_directory(VIDEO_FOLDER, filename)

@app.route("/song/<path:filename>")
def song(filename):
    return send_from_directory(MUSIC_FOLDER, filename)

@app.route("/movies/<path:filename>")
def movie(filename):
    return send_from_directory(MOVIE_FOLDER, filename)

@app.route("/series/<path:filename>")
def tvshow(filename):
    return send_from_directory(SERIES_FOLDER, filename)


#--server launch--#
if __name__ == "__main__":
#    app.run(host="127.0.0.1", port=5000, debug=True)
#    app.run(host="192.168.1.106", port=5000, debug=True)
#    app.run(host="10.27.17.94", port=5000, debug=True)
    app.run(host="0.0.0.0", port=5000, debug=True)