from flask import Flask, render_template, jsonify, request
app = Flask(__name__)

UPLOAD_FOLDER = ''

@app.route("/")
def index():
    return render_template("index.html")

@app.route('/sandbox')
def sandbox():
    return render_template('sandbox.html', gallery=[])

@app.route("/name/<name>")
def welcome(name):
    return 'Hello %s!' % name

@app.route('/api/upload', methods=['GET', 'POST'])
def upload_image():
    if request.method == 'POST':
        f = request.files['image']
        f.save('/home/brendon/Desktop/testing_image.txt')
        return 'OK'
    return 'Nothing to see here'

@app.route('/api/cat', methods = ['GET', 'POST'])
def cat():
    if request.method == 'POST':
        raw_body = request.get_data()
        decoded_body = raw_body.decode()
        return decoded_body
    return 'POST something to this page and you will get it right back'