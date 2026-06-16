from flask import Flask, render_template, jsonify, request, url_for, Response, send_file, redirect, abort
from werkzeug.utils import secure_filename
import os, io, random, json
import qrcode as qr
import db_tools
from db_tools import Event
from moviepy import VideoFileClip, AudioFileClip
from queue import Queue, Empty
from dotenv import load_dotenv, find_dotenv
from datetime import datetime

#Load the .env variables
#load_dotenv('config_local.env')

#Set up Flask
app = Flask(__name__)
app.config['DATABASE'] = os.getenv('EVENT_DB', default=None)
app.config['BOOTH_SECRET'] = os.environ.get('BOOTH_API_SECRET')
app.config['ROOT_MEDIA_PATH'] = os.environ.get('ROOT_MEDIA_PATH')
app.config['ADMIN_PASSWORD'] = os.environ.get('ADMIN_PASSWORD')

#Database commands
app.cli.add_command(db_tools.init_db)
app.cli.add_command(db_tools.create_event_command)
app.cli.add_command(db_tools.get_event_command)
app.cli.add_command(db_tools.list_events_command)
app.cli.add_command(db_tools.delete_event_command)

app.teardown_appcontext(db_tools.close_db)

#This is to store whether there is a client accessing a specific gallery
event_clients = {}

#For API requests from booths
def token_required(f):
    def decorated(*args, **kwargs):
        auth = request.headers.get('Authorization')
        scheme, token = auth.split(" ", 1)
        if scheme != "Bearer":
            abort(403)
        if token != app.config['BOOTH_SECRET']:
            abort(403)
        return f(*args, **kwargs)
    
    decorated.__name__ = f.__name__
    
    return decorated

#For webpage authentication, like for the admin dashboard
def auth_required(f):
    def decorated(*args, **kwargs):
        auth = request.authorization

        if not auth or not auth.password == app.config['ADMIN_PASSWORD']:
            return Response(
                'Authentication required',
                401,
                {'WWW-Authenticate': 'Basic realm="Admin"'}
            )
        
        return f(*args, **kwargs)
    
    decorated.__name__ = f.__name__

    return decorated

@app.route("/")
def index():
    return render_template("index.html")

@app.route('/gallery')
def gallery_redirect():
    return render_template('gallery_redirect.html')

@app.route('/gallery/<event_code>')
def gallery(event_code):
    if not event_exists(event_code):
        #Return an event doesn't exist page
        return render_template('event_not_found.html')
    
    event = Event.from_code(event_code)

    starts_at = datetime.strptime(event.starts_at, "%Y-%m-%d")
    ends_at = datetime.strptime(event.expires_at, "%Y-%m-%d")

    if starts_at > datetime.now():
        #Eventually replace with an event hasn't started yet page
        #Idea: The page could have a countdown until the event starts
        return render_template('event_not_found.html')
    
    #This might be unnecesary since the event should have already been deleted by now
    #Although this could be a lazy trigger to delete an expired event
    if ends_at < datetime.now():
        return render_template('event_not_found.html')

    media_path = event.media_path

    videos = [f for f in sorted(os.listdir(media_path), reverse=True) if os.path.isfile(os.path.join(media_path, f)) and not (f.startswith("tmb_") or f.startswith('qr_'))]

    video_paths = list(map(lambda file_name: f'/video/{event_code}/{file_name}', videos))
    thumb_paths = list(map(lambda file_name: f'/video/{event_code}/tmb_{file_name}', videos))

    paired = [
        {"video": v, "thumb": t}
        for v, t in zip(video_paths, thumb_paths)
    ]

    return render_template('gallery.html', gallery=paired, event_name=event.name, event_code=event_code)

@app.route('/admin')
@auth_required
def admin():
    events = Event.all()
    return render_template('event_management.html', events=events)

@app.route('/admin/create_event', methods=['POST'])
@auth_required
def create_event():
    new_event = Event.new_event(request.form['name'], request.form['start_date'])
    new_event.save()

    return redirect('/admin')

@app.route('/admin/<event_id>/delete')
@auth_required
def delete_event(event_id):
    event = Event.get(event_id).delete()

    return redirect('/admin')

@app.route('/admin/<event_id>/edit', methods=['GET', 'POST'])
@auth_required
def edit_event(event_id):

    if request.method == "POST":

        event = Event.get(event_id)

        name = request.form['name']
        code = request.form['event_code']
        starts_at = request.form['start_date']
        expires_at = request.form['end_date']
        media_path = request.form['media_path']
        music_path = request.form['music_path']

        if name:
            event.name = name
        if code:
            event.code = code
        if starts_at:
            event.starts_at = starts_at
        if expires_at:
            event.expires_at = expires_at
        if media_path:
            event.media_path = media_path
        event.music_path = music_path or None

        event.save()

        return redirect('/admin')
    
    event = Event.get(event_id)

    return render_template(
        "edit_event.html",
        event=event
    )

@app.route('/request', methods=['GET', 'POST'])
def request_booking():
    if request.method == 'GET':
        return render_template('request_booking.html')
    request_info = 'date', 'starttime', 'endtime', 'location', 'name', 'email', 'phone', 'eventtype'
    date, start_time, end_time, location, name, email, phone_number, event_type = map(lambda item: request.form[item], request_info)
    db_tools.create_booking_request(date, start_time, end_time, location, name, email, phone_number, event_type)
    return redirect(url_for('index'))

@app.route('/api/upload', methods=['GET', 'POST'])
@token_required
def upload_image():
    if request.method == 'POST':
        if 'event_code' not in request.args:
            return 'No event code present'
        event_code = request.args.get('event_code')

        if 'video' not in request.files:
            return 'No file attatched'

        file = request.files['video']
        if file.filename == '':
            return 'No file selected'
        if not event_exists(event_code):
            return 'Event doesn\'t exist'
        event = Event.from_code(event_code)
        music_dir = event.music_path
        output_path = os.path.join(event.media_path, secure_filename(file.filename))

        if music_dir:
            temp_filename = 'temp_' + secure_filename(file.filename)
            file.save(temp_filename)
            clips = [f for f in os.listdir(music_dir) if os.path.isfile(os.path.join(music_dir, f))]
            random_clip = random.choice(clips)
            random_clip_path = os.path.join(music_dir, random_clip)
            replace_video_audio(temp_filename, random_clip_path, output_path)
            os.remove(temp_filename)

            make_thmb_clip(output_path)

            #Send update event to stream
            queue_video_to_stream(event_code, secure_filename(file.filename))

            return 'OK (modified)'
        file.save(output_path)

        make_thmb_clip(output_path)

        #Send update event to stream
        queue_video_to_stream(event_code, secure_filename(file.filename))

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

def queue_video_to_stream(event_code, filename):
    print(f'Sending {filename} to stream')
    event = {
        "video": url_for("serve_video", event_code=event_code, filename=filename),
        "thumbnail": url_for("serve_video", event_code=event_code, filename='tmb_' + filename)
    }

    for client in event_clients.get(event_code, []):
        client.put(event)

@app.route('/qr/video/<event_code>/<filename>.png')
def serve_download_qr(event_code, filename):
    print(f'A qr code for {filename} has been requested')

    qr_filename = f'qr_{secure_filename(filename)}.png'
    qr_path = os.path.join("generated", event_code, qr_filename)

    #if QR codes haven't been generated yet, generate them now
    if not os.path.isfile(qr_path):
        generate_download_qr(event_code, filename)

    return send_file(
                qr_path,
                mimetype="image/png"
            )

def generate_download_qr(event_code, filename):
    qr_url = url_for(
        'download_video',
        event_code=event_code,
        filename=secure_filename(filename),
        _external=True
        )
    img = qr.make(qr_url)
    output_filename = f'qr_{filename}.png'
    output_dir = os.path.join("generated", event_code)
    output_path = os.path.join(output_dir, output_filename)
    os.makedirs(output_dir, exist_ok=True)
    img.save(output_path, 'PNG')

    return output_path

#These two routes are super similar. Maybe I can combine them
@app.route('/download/<event_code>/<filename>')
def download_video(event_code, filename):
    secured_filename = secure_filename(filename)
    event_path = Event.from_code(event_code).media_path
    video_path = os.path.join(event_path, secured_filename)
    return send_file(video_path, as_attachment=True)

@app.route('/video/<event_code>/<filename>')
def serve_video(event_code, filename):
    secured_filename = secure_filename(filename)
    event_path = Event.from_code(event_code).media_path
    video_path = os.path.join(event_path, secured_filename)
    return send_file(video_path, conditional=True, max_age=86400)

def event_stream(q, event_code):
    
    yield "event: connected\ndata: {}\n\n"

    try:
        while True:
            try:
                event = q.get(timeout=10)
                yield f'event: new_video\ndata: {json.dumps(event)}\n\n'
            except Empty:
                yield "event: ping\ndata: {}\n\n"
    finally:
        event_clients[event_code].remove(q)

@app.route('/stream')
def stream():
    event_code = request.args.get("event_code")

    q = Queue()

    if event_code not in event_clients:
        event_clients[event_code] = []

    event_clients[event_code].append(q)

    return Response(
        event_stream(q, event_code),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive"
        }
    )


def event_exists(event_code):
    return bool(Event.from_code(event_code))

def replace_video_audio(video_file_path, new_audio_file_path, output_path):
    video_clip = VideoFileClip(video_file_path)
    audio_clip = AudioFileClip(new_audio_file_path)

    clipped_audio = audio_clip.subclipped(0, video_clip.duration)

    final_clip = video_clip.with_audio(clipped_audio)

    final_clip.write_videofile(output_path)

    video_clip.close()
    audio_clip.close()

def make_thmb_clip(video_file_path):
    video_clip = VideoFileClip(video_file_path)

    clipped_video = video_clip.subclipped(0, min(3, video_clip.duration))

    directory, filename = os.path.split(video_file_path)
    new_path = os.path.join(directory, f'tmb_{filename}')

    clipped_video.write_videofile(
        new_path,
        codec="libx264",
        audio=False,
        bitrate="800k",
        fps=24,
        preset="medium"
        )

    video_clip.close()