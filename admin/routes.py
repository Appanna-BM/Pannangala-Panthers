import requests
from flask import (render_template, request, redirect, flash, session, url_for)
from werkzeug.security import check_password_hash


from . import admin
from club.models import get_connection
from club.config import TURNSTILE_SITE_KEY, TURNSTILE_SECRET_KEY

from datetime import datetime, timedelta, timezone


def verify_turnstile(token):
    if not token:
        return False
    response = requests.post("https://challenges.cloudflare.com/turnstile/v0/siteverify",
        data={
            "secret": TURNSTILE_SECRET_KEY,
            "response": token
        },
        timeout=5
    )

    result = response.json()
    return result.get("success", False)

def is_admin_logged_in():

    if 'admin_id' not in session:
        return False

    now = datetime.now(timezone.utc)

    last_activity = session.get('last_activity')

    if last_activity:
        last_activity = datetime.fromisoformat(last_activity)

        # 30-minute inactivity timeout
        if now - last_activity > timedelta(minutes=30):
            session.clear()
            return False

    session['last_activity'] = now.isoformat()

    return True

@admin.route('/login', methods=['GET','POST'])
def admin_login():
    if request.method=='POST':

        email = request.form.get('email','').strip().lower()
        password = request.form.get('password', '')

        turnstile_token = request.form.get('cf-turnstile-response')

        #check turnstile first
        if not verify_turnstile(turnstile_token):
            flash("Please complete the security check and try again.")
            return redirect(url_for('admin.admin_login'))
        

        #check email and password
        if not email or not password:
            flash("Please enter your email and password.")
            return redirect(url_for('admin.admin_login'))

        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(""" select id, name, email, password_hash, is_active
                FROM admins WHERE email = %s """, (email,) )
            admin_user = cursor.fetchone()

        finally:
            cursor.close()
            connection.close()

        if admin_user is None:
            flash('Invalid email or password.')
            return redirect(url_for('admin.admin_login'))

        #admin account disabled
        if not admin_user['is_active']:
            flash('This admin account is inactive.')
            return redirect(url_for('admin.admin_login'))

        #wrong password
        if not check_password_hash(admin_user['password_hash'], password):
            flash('Invalid email or password.')
            return redirect(url_for('admin.admin_login'))

        connection = get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(""" UPDATE admins SET last_login_at = CURRENT_TIMESTAMP WHERE id = %s """, (admin_user['id'],))
            connection.commit()

        finally:
            cursor.close()
            connection.close()

        #Login Successfull
        session.clear()
        session['admin_id']=admin_user['id']
        session['admin_name'] = admin_user['name']

        return redirect(url_for('admin.admin_dashboard'))

    return render_template('admin_portal/login.html', turnstile_site_key=TURNSTILE_SITE_KEY)

@admin.route('/dashboard')
def admin_dashboard():

    if not is_admin_logged_in():
        return redirect(url_for('admin.admin_login'))

    return f"Welcome {session['admin_name']}! Admin dashboard is working."

@admin.route('/logout')
def admin_logout():

    session.clear()

    flash('You have been logged out.')

    return redirect(url_for('admin.admin_login'))