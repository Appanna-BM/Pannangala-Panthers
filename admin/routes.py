from flask import render_template, request, redirect, flash, session, url_for
from werkzeug.security import check_password_hash


from . import admin
from club.models import get_connection
from club.config import TURNSTILE_SITE_KEY

@admin.route('/login', methods=['GET','POST'])
def admin_login():
    if request.method=='POST':

        email = request.form.get('email','').strip().lower()
        password = request.form.get('password', '')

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

        if not admin_user['is_active']:
            flash('This admin account is inactive.')
            return redirect(url_for('admin.admin_login'))

        if not check_password_hash(admin_user['password_hash'], password):
            flash('Invalid email or password.')
            return redirect(url_for('admin.admin_login'))

        #Login Successfull
        session.clear()
        session['admin_id']=admin_user['id']
        session['admin_name'] = admin_user['name']

        return redirect(url_for('admin.admin_dashboard'))

    return render_template('admin_portal/login.html', turnstile_site_key=TURNSTILE_SITE_KEY)


