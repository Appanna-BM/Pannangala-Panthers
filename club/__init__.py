from flask import Flask,render_template

app=Flask(__name__)
app.config['SECRET_KEY']='Pannangala-panthers-secret-key'

app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

from club import routes
from admin import admin
app.register_blueprint(admin)