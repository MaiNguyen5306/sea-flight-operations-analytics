import psycopg

DB = 'sea_flight_analytics'


def connect():
    with psycopg.connect(dbname='postgres', autocommit=True) as admin:
        exists = admin.execute('SELECT 1 FROM pg_database WHERE datname=%s', (DB,)).fetchone()
        if not exists:
            admin.execute('CREATE DATABASE sea_flight_analytics')
    db = psycopg.connect(dbname=DB)
    if exists:
        if db.execute("SELECT to_regclass('ops.sources')").fetchone()[0] is None:
            db.close()
            raise RuntimeError('Existing unrecognized database. Review before loading.')
    return db, not exists
