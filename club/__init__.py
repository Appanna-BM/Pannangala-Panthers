from flask import Flask,render_template

app=Flask(__name__)
app.config['SECRET_KEY']='Pannangala-panthers-secret-key'

app.config['MAX_CONTENT_LENGTH']=5*1024*1024

from club import routes