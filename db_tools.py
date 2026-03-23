import click, string, random, os
import sqlite3 as sql
from flask import current_app, g

try:
    import config_local as cfg
except ImportError:
    pass

def get_db():
    if "db" not in g:
        g.db = sql.connect(current_app.config['DATABASE'])
        g.db.row_factory = sql.Row
    return g.db

def close_db(error):
    db = g.pop('db', None)
    if db is not None:
        db.close()

@click.command('init-db')
def init_db():
    with get_db() as db:
        cursor = db.cursor()
        with open('schema.sql', 'r', encoding='utf-8') as f:
            cursor.executescript(f.read())
            db.commit()
    click.echo('Database Initialized')

def create_event(name, code, media_path, music_path, starts_at, expires_at):
    insert_statement = ''' INSERT INTO events(event_name,event_code,media_path,music_path,starts_at,expires_at)
VALUES(?,?,?,?,?,?)'''
    values = name, code, media_path, music_path, starts_at, expires_at
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute(insert_statement, values)
        db.commit()
        last_row = cursor.lastrowid
    return last_row

@click.command('create-event')
@click.argument('name')
def create_event_command(name):
        characters = string.ascii_uppercase + string.digits
        random_code = ''.join(random.choice(characters) for _ in range(8))

        media_path = os.path.join(cfg.ROOT_MEDIA_PATH, random_code)
        os.makedirs(media_path)

        ex_music_path = 'static/music/some_music'

        response = create_event(name, random_code, media_path, ex_music_path, '2025-12-28', '2025-12-29')
        click.echo(response)

def list_events():
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('SELECT * FROM events')
        rows = cursor.fetchall()
    return rows

@click.command('get-event')
@click.argument('id')
def get_event(id):
    with get_db() as db:
        cur = db.cursor()
        cur.execute('SELECT * FROM events WHERE id = ?', (id))
        row = cur.fetchone()
        columns = row.keys()
        for key, value in zip(columns, row):
            click.echo(f'{key}: {value}, ', nl=False)
        click.echo()

@click.command('list-events')
def list_events_command():
    for row in list_events():
        columns = row.keys()
        for key, value in zip(columns, row):
            click.echo(f'{key}: {value}, ', nl=False)
        click.echo()

def get_path(event_code):
    with get_db() as db:
        cur = db.cursor()
        cur.execute('SELECT media_path FROM events WHERE event_code = ?', (event_code,))
        row = cur.fetchone()
    if row:
        return row['media_path']
    return row

#Ok, so the goal is to have a directory of clips that is randomly picked from and added to the uploaded videos
def get_music_path(event_code):
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT music_path FROM events WHERE event_code = ?', (event_code,))
    row = cur.fetchone()
    if row:
        return row['music_path']
    return row

def get_name(event_code):
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT event_name FROM events WHERE event_code = ?', (event_code,))
    row = cur.fetchone()
    if row:
        return row['event_name']
    return row

@click.command('delete-event')
@click.argument('id')
def delete_event(id):
    #Don't Forget to add: delete the event media directory as well
    delete_statement = 'DELETE FROM events WHERE id = ?'
    db = get_db()
    cur = db.cursor()
    cur.execute(delete_statement, (id,))
    db.commit()
    click.echo('Ok')

def create_booking_request(date, start_time, end_time, location, name, email, phone_number, event_type):
    create_statement = '''INSERT INTO booking_requests(event_date, start_time, end_time, location, name, email, phone_number, event_type)
    VALUES(?,?,?,?,?,?,?,?)'''
    values = date, start_time, end_time, location, name, email, phone_number, event_type
    lower_values = tuple(map(lambda s: s.lower(), values))
    db = get_db()
    cur = db.cursor()
    cur.execute(create_statement, lower_values)
    db.commit()
    last_row = cur.lastrowid
    return last_row
