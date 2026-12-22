from flask import Flask,render_template

app=Flask(__name__)
app.config['SECRET_KEY']='Pannangala-panthers-secret-key'

from club import routes
from admin import admin
app.register_blueprint(admin)