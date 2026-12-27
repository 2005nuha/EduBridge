import sqlite3
from pathlib import Path


class DBConnection:
    _instance = None

    @classmethod
    def getInstance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def openConnection(self, path):
        self.connection = sqlite3.connect(path)
        self.connection.row_factory = sqlite3.Row
        return self.connection

    def closeConnection(self):
        self.connection.close()


class DataRetriever:
    def __init__(self, connection):
        self.connection = connection

    def fetchAll(self, query, parameters=()):
        return self.connection.execute(query, parameters).fetchall()


class DataUpdater:
    def __init__(self, connection):
        self.connection = connection

    def executeInsert(self, query, parameters):
        with self.connection:
            return self.connection.execute(query, parameters).lastrowid


class DatabaseFacade:
    def __init__(self, path=None):
        self.manager = DBConnection.getInstance()
        db = self.manager.openConnection(path or Path.home() / "EduBridge_AR.sqlite3")
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("""CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL, salt BLOB NOT NULL, digest BLOB NOT NULL)""")
        self.retriever = DataRetriever(db)
        self.updater = DataUpdater(db)
        db.execute("""CREATE TABLE IF NOT EXISTS attempts(
            id INTEGER PRIMARY KEY, student INTEGER NOT NULL REFERENCES students(id),
            kind TEXT NOT NULL, scores TEXT NOT NULL,
            created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    def createStudent(self, user, name, salt, digest):
        return self.updater.executeInsert(
            "INSERT INTO students(username,name,salt,digest) VALUES(?,?,?,?)",
            (user, name, salt, digest))

    def findStudent(self, user):
        rows = self.retriever.fetchAll("SELECT * FROM students WHERE username=?", (user,))
        return rows[0] if rows else None

    def retrieveData(self, student):
        return self.retriever.fetchAll(
            "SELECT * FROM attempts WHERE student=? ORDER BY id", (student,))

    def insertData(self, student, kind, scores):
        return self.updater.executeInsert(
            "INSERT INTO attempts(student,kind,scores) VALUES(?,?,?)",
            (student, kind, scores))

    def closeConnection(self):
        self.manager.closeConnection()
