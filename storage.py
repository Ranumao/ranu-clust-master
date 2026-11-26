"""Graph persistence.

Two backends, chosen automatically:

* Cloud Datastore through google-cloud-ndb, when running on App Engine
  (GAE_ENV set) or when DATASTORE_EMULATOR_HOST points to a local emulator.
* A local SQLite file otherwise (default for local development), so the app
  runs without any Google Cloud setup.

Every backend exposes the same functions and identifies graphs by an opaque
string key (the "keyUrl" used by the frontend).
"""

import os
import pickle
import sqlite3
import threading

USE_NDB = bool(os.environ.get("GAE_ENV", "").startswith("standard")
               or os.environ.get("DATASTORE_EMULATOR_HOST"))


class GraphNotFound(KeyError):
    pass


if USE_NDB:
    from google.cloud import ndb

    _client = ndb.Client()

    class DsGraph(ndb.Model):
        name = ndb.StringProperty()
        pickled = ndb.PickleProperty()
        attributes = ndb.PickleProperty()

    def _urlsafe(key):
        value = key.urlsafe()
        return value.decode("ascii") if isinstance(value, bytes) else value

    def list_graphs(limit=None, newest_first=False):
        with _client.context():
            query = DsGraph.query()
            if newest_first:
                query = query.order(-DsGraph.name)
            return [{"name": g.name, "keyUrl": _urlsafe(g.key)}
                    for g in query.fetch(limit)]

    def get_graph(key):
        with _client.context():
            try:
                entity = ndb.Key(urlsafe=key).get()
            except Exception:
                entity = None
            if entity is None:
                raise GraphNotFound(key)
            return entity.name, entity.pickled

    def save_graph(name, graph, attributes=None):
        with _client.context():
            entity = DsGraph(name=name, pickled=graph, attributes=attributes)
            return _urlsafe(entity.put())

    def update_graph(key, name, graph):
        """Replace name and graph of an existing entry; returns its key."""
        with _client.context():
            try:
                entity = ndb.Key(urlsafe=key).get()
            except Exception:
                entity = None
            if entity is None:
                raise GraphNotFound(key)
            entity.name = name
            entity.pickled = graph
            return _urlsafe(entity.put())

    def delete_graph(key):
        with _client.context():
            ndb.Key(urlsafe=key).delete()

else:
    _DB_PATH = os.environ.get(
        "GRAPH_DB_PATH",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "local_data", "graphs.sqlite3"))
    _lock = threading.Lock()

    def _connect():
        os.makedirs(os.path.dirname(_DB_PATH), exist_ok=True)
        conn = sqlite3.connect(_DB_PATH)
        conn.execute("CREATE TABLE IF NOT EXISTS graphs ("
                     "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                     "name TEXT NOT NULL, pickled BLOB NOT NULL, attributes BLOB)")
        return conn

    def list_graphs(limit=None, newest_first=False):
        sql = "SELECT id, name FROM graphs ORDER BY " + ("name DESC" if newest_first else "id")
        params = ()
        if limit:
            sql += " LIMIT ?"
            params = (limit,)
        with _lock, _connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [{"name": name, "keyUrl": str(gid)} for gid, name in rows]

    def get_graph(key):
        try:
            gid = int(key)
        except (TypeError, ValueError):
            raise GraphNotFound(key)
        with _lock, _connect() as conn:
            row = conn.execute("SELECT name, pickled FROM graphs WHERE id = ?", (gid,)).fetchone()
        if row is None:
            raise GraphNotFound(key)
        return row[0], pickle.loads(row[1])

    def save_graph(name, graph, attributes=None):
        with _lock, _connect() as conn:
            cur = conn.execute(
                "INSERT INTO graphs (name, pickled, attributes) VALUES (?, ?, ?)",
                (name, pickle.dumps(graph), pickle.dumps(attributes)))
            return str(cur.lastrowid)

    def update_graph(key, name, graph):
        """Replace name and graph of an existing entry; returns its key."""
        try:
            gid = int(key)
        except (TypeError, ValueError):
            raise GraphNotFound(key)
        with _lock, _connect() as conn:
            cur = conn.execute("UPDATE graphs SET name = ?, pickled = ? WHERE id = ?",
                               (name, pickle.dumps(graph), gid))
            if cur.rowcount == 0:
                raise GraphNotFound(key)
        return str(gid)

    def delete_graph(key):
        try:
            gid = int(key)
        except (TypeError, ValueError):
            raise GraphNotFound(key)
        with _lock, _connect() as conn:
            conn.execute("DELETE FROM graphs WHERE id = ?", (gid,))
