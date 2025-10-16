from flask import Flask
from flask_login import LoginManager

app = Flask(__name__)
app.secret_key = 'your_secret_key'

login_manager = LoginManager()
login_manager.init_app(app)

# Import routes after app and login_manager are set up
from app import routes

if __name__ == '__main__':
    app.run(debug=True)
