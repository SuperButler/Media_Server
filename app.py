from flask import Flask, render_template, send_from_directory
from pathlib import Path

app = Flask(__name__)

#--paths--#
IMAGE_FOLDER = Path("/home/picloud/serverProject/images/")
PICTURE_FOLDER = Path("/media/picloud/CCC8-0FFF/Pictures")
VIDEO_FOLDER = Path("/media/picloud/CCC8-0FFF/Videos")
MUSIC_FOLDER = Path("/media/picloud/CCC8-0FFF/Music")

#IMAGE_FOLDER = Path(r"C:\Users\sethb\Desktop\SelfHostedServer\images")
#PICTURE_FOLDER = Path(r"C:\Users\sethb\Desktop\testimages")
#VIDEO_FOLDER = Path(r"C:\Users\sethb\Desktop\testvideo")
#MUSIC_FOLDER = Path(r"C:\Users\sethb\Desktop\testsong")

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
            if file.is_file() and file.suffix.lower() in {".mp4"}:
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


#--server launch--#
if __name__ == "__main__":
#    app.run(host="127.0.0.1", port=5000, debug=True)
     app.run(host="192.168.1.107", port=5000, debug=True)
