from flask import Flask, render_template, jsonify, request, url_for
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)

UPLOAD_FOLDER = ''

@app.route("/")
def index():
    return render_template("index.html")

@app.route('/sandbox')
def sandbox():
    videos = os.listdir('static/videos')
    video_paths = list(map(lambda file_name: url_for('static', filename='videos/' + file_name), videos))
    print(video_paths)

    return render_template('sandbox.html', gallery=video_paths)

@app.route("/name/<name>")
def welcome(name):
    return 'Hello %s!' % name

@app.route('/api/upload', methods=['GET', 'POST'])
def upload_image():
    if request.method == 'POST':
        file = request.files['video']
        if file.filename == '':
            return 'No file selected'
        file.save('static/videos/' + secure_filename(file.filename))
        return 'OK'
    return 'Nothing to see here'

@app.route('/api/cat', methods = ['GET', 'POST'])
def cat():
    if request.method == 'POST':
        raw_body = request.get_data()
        decoded_body = raw_body.decode()
        return decoded_body
    return 'POST something to this page and you will get it right back'