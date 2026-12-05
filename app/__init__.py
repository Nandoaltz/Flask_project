from flask import Flask
from pymongo import MongoClient

db = None

def app_init():
    app = Flask(__name__)
    app.config.from_object('config.Class_config')
    global db

    client = MongoClient(app.config['MONGO_URL'])
    db = client.get_database()
        
    from routes.route import app_main
    app.register_blueprint(app_main)

    return app