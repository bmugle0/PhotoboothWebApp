import click, string, random, os
import sqlite3 as sql
from flask import current_app, g
from datetime import datetime, timedelta
from shutil import rmtree

class Event:
    def __init__(self, id, name, code, starts_at, expires_at, media_path, music_path):
        self.id = id
        self.name = name
        self.code = code
        self.starts_at = starts_at
        self.expires_at = expires_at
        self.media_path = media_path
        self.music_path = music_path

    def __str__(self):

        lines = []

        for key, value in self.__dict__.items():
            lines.append(f'{key}: {value}')

        return "\n".join(lines)

    @classmethod
    def new_event(cls, name, starts_at, music_path=None):
        random_code = generate_event_code()

        media_path = os.path.join(current_app.config['ROOT_MEDIA_PATH'], random_code)
        os.mkdir(media_path)

        date_obj = datetime.strptime(starts_at, "%Y-%m-%d")
        new_date = date_obj + timedelta(days=30)
        expires_at = new_date.strftime("%Y-%m-%d")

        return cls(
            id=None,
            name=name,
            code=random_code,
            starts_at=starts_at,
            expires_at=expires_at,
            media_path=media_path,
            music_path=music_path
        )
        

    def save(self):

        if self.id is None:

            insert_statement = ''' INSERT INTO events(event_name,event_code,media_path,music_path,starts_at,expires_at)
        VALUES(?,?,?,?,?,?)'''
            values = self.name, self.code, self.media_path, self.music_path, self.starts_at, self.expires_at
            with get_db() as db:
                cursor = db.cursor()
                cursor.execute(insert_statement, values)
                db.commit()

                self.id = cursor.lastrowid  

        else:
            update_statment = ''' UPDATE events SET event_name = ?, event_code = ?, media_path = ?, music_path = ?, starts_at = ?, expires_at = ?
            WHERE id = ?'''
            values = self.name, self.code, self.media_path, self.music_path, self.starts_at, self.expires_at, self.id
            with get_db() as db:
                cursor = db.cursor()
                cursor.execute(update_statment, values)
                db.commit()

    def delete(self):
        #Don't Forget to add: delete the event media directory as well
        try:
            rmtree(self.media_path)
        except OSError as e:
            print(f"Error: {self.media_path} : {e.strerror}")

        delete_statement = 'DELETE FROM events WHERE id = ?'
        db = get_db()
        cur = db.cursor()
        cur.execute(delete_statement, (self.id,))
        db.commit()

    @classmethod
    def get(cls, event_id):
        with get_db() as db:
            cursor = db.cursor()
            cursor.execute('SELECT * FROM events WHERE id = ?', (event_id,))
            row = cursor.fetchone()

        if row is None:
            return None

        return cls(
            id=row['id'],
            name=row['event_name'],
            code=row['event_code'],
            starts_at=row['starts_at'],
            expires_at=row['expires_at'],
            media_path=row['media_path'],
            music_path=row['music_path']
        )
    
    @classmethod
    def from_code(cls, event_code):
        with get_db() as db:
            cursor = db.cursor()
            cursor.execute('SELECT * FROM events WHERE event_code = ?', (event_code,))
            row = cursor.fetchone()

        if row is None:
            return None

        return cls(
            id=row['id'],
            name=row['event_name'],
            code=row['event_code'],
            starts_at=row['starts_at'],
            expires_at=row['expires_at'],
            media_path=row['media_path'],
            music_path=row['music_path']
        )
    
    @classmethod
    def all(cls):
        with get_db() as db:
            cursor = db.cursor()
            cursor.execute('SELECT * FROM events ORDER BY id DESC')
            rows = cursor.fetchall()
        
        return [
            cls(
            id=row['id'],
            name=row['event_name'],
            code=row['event_code'],
            starts_at=row['starts_at'],
            expires_at=row['expires_at'],
            media_path=row['media_path'],
            music_path=row['music_path']
            )
            for row in rows
        ]

def get_db():
    if "db" not in g:
        g.db = sql.connect(current_app.config['DATABASE'])
        g.db.row_factory = sql.Row
    return g.db

def close_db(error=None):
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

def generate_event_code():
    characters = string.ascii_uppercase + string.digits
    random_code = ''.join(random.choice(characters) for _ in range(8))

    return random_code

@click.command('create-event')
@click.argument('name')
@click.argument('starts_at')
def create_event_command(name, starts_at):
        event = Event.new_event(name, starts_at)
        event.save()
        click.echo(event.id)

@click.command('get-event')
@click.argument('id')
def get_event_command(id):
        event = Event.get(id)
        click.echo(event)
        click.echo()

@click.command('list-events')
def list_events_command():
    for event in Event.all():
        click.echo(event)
    click.echo()

@click.command('delete-event')
@click.argument('id')
def delete_event_command(id):
    Event.get(id).delete()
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
