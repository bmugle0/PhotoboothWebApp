from flask import Flask, render_template, jsonify, request, url_for, Response, send_file
from werkzeug.utils import secure_filename
import os, io
import qrcode as qr
import sqlite3 as sql
import click

#Set up Flask
app = Flask(__name__)
app.config['DATABASE'] = 'events.db'

#Set up the database
#db = sql.connect(app.config['DATABASE'])
#db.row_factory = sql.Row

#Database commands
@app.cli.command('init-db')
def init_db():
    with sql.connect(app.config['DATABASE']) as db:
        cursor = db.cursor()
        with open('schema.sql', 'r', encoding='utf-8') as f:
            cursor.executescript(f.read())
            db.commit()
    click.echo('Database Initialized')

#Flask Routes
@app.route("/")
def index():
    return render_template("index.html")

@app.route('/gallery/<event_id>')
@app.route('/gallery')
def gallery(event_id=''):
    if not event_exists(event_id):
        #Return an event doesn't exist page
        return render_template('event_not_found.html')

    videos = [f for f in os.listdir(f'static/videos/{event_id}') if os.path.isfile(f'static/videos/{event_id}/{f}')]
    video_paths = list(map(lambda file_name: url_for('static', filename=f'videos/{event_id}/' + file_name), videos))

    return render_template('gallery.html', gallery=video_paths)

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
        if not event_exists(id):
            #This will eventually be replaced with an error instead of creating an event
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

@app.route('/api/generate-qr/<path:subpath>')
def generate_download_qr(subpath):
    img = qr.make(url_for('download_video', subpath=subpath, _external=True))
    file_object = io.BytesIO()
    img.save(file_object, 'PNG')
    file_object.seek(0)

    return Response(file_object, mimetype='image/png')

@app.route('/download/<path:subpath>')
def download_video(subpath):
    return send_file(subpath, as_attachment=True)

def event_exists(id):
    return os.path.exists(f'static/videos/{id}')