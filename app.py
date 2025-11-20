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

    return render_template('sandbox.html', gallery=video_paths)

@app.route("/name/<name>")
def welcome(name):
    return 'Hello %s!' % name

@app.route('/api/upload', methods=['GET', 'POST'])
def upload_image():
    if request.method == 'POST':
        if 'id' not in request.args:
            return 'No id set'
        id = request.args.get('id')

        if 'video' not in request.files:
            return 'No file attatched'

        file = request.files['video']
        if file.filename == '':
            return 'No file selected'
        if not os.path.exists(f'static/videos/{id}'):
            os.makedirs(f'static/videos/{id}')
        file.save(f'static/videos/{id}/' + secure_filename(file.filename))
        return 'OK'
    return '''
    <!doctype html>
    <title>Upload new File</title>
    <h1>Upload new File</h1>
    <form method=post enctype=multipart/form-data>
      <input type=file name=video>
      <input type=submit value=Upload>
    </form>
    '''

@app.route('/api/cat', methods = ['GET', 'POST'])
def cat():
    if request.method == 'POST':
        raw_body = request.get_data()
        decoded_body = raw_body.decode()
        return decoded_body
    return 'POST something to this page and you will get it right back'