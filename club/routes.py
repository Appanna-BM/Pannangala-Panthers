from club import app
import io

import uuid
import urllib.parse
import qrcode
import base64

from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, abort
from .models import (get_players, get_members, get_tournaments, get_tournament,
                      get_tournament_teams, get_tournament_matches,
                      get_match, get_match_events, add_match_event, delete_match_event,
                      get_tournament_team, get_team_players, add_team_player, delete_team_player, get_memories,
                      create_membership_application)


import smtplib
from email.message import EmailMessage
import cloudinary
import cloudinary.uploader
from .config import(PANTHERS_EMAIL, PANTHERS_EMAIL_PASSWORD, CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET)
cloudinary.config(
    cloud_name=CLOUDINARY_CLOUD_NAME,
    api_key=CLOUDINARY_API_KEY,
    api_secret=CLOUDINARY_API_SECRET,
    secure=True
)
ALLOWED_IMAGE_TYPE={
    'image/jpeg',
    'image/png'
}

from .config import PANTHERS_EMAIL, PANTHERS_EMAIL_PASSWORD

@app.context_processor
def inject_globals():
    return {'current_year':datetime.now().year}
@app.route('/')
@app.route('/home')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/team')
def team():
    members=get_members()
    players=get_players()
    return render_template('team.html', players=players, members=members)

@app.route('/tournament')
def tournament():
    tournaments=get_tournaments()
    return render_template('tournament/index.html', tournaments=tournaments)

@app.route('/tournament_details/<int:tournament_id>')
def tournament_details(tournament_id):
    tournament=get_tournament(tournament_id)
    if tournament is None:
        abort(404)
    teams=get_tournament_teams(tournament_id)
    matches=get_tournament_matches(tournament_id)
    fixtures=[]
    result=[]
    for match in matches:
        if match['status']=="completed":
          result.append(match)
        else:
            fixtures.append(match)
    return render_template('tournament/details.html',
                           tournament=tournament,
                           teams=teams,
                           fixtures=fixtures,
                           results=result)


@app.route('/match_stats/<int:match_id>')
def match_stats(match_id):
    match = get_match(match_id)
    if match is None:
        abort(404)

    events = get_match_events(match_id)

    # Separate goals and cards
    goals = [e for e in events if e.get('event_type') == 'goal']
    cards = [e for e in events if e.get('event_type') in ('green_card', 'yellow_card', 'red_card')]

    # Separate events by team for side-by-side match breakdown
    team1_goals = [e for e in goals if e.get('team_id') == match['team1_id']]
    team2_goals = [e for e in goals if e.get('team_id') == match['team2_id']]
    team1_cards = [e for e in cards if e.get('team_id') == match['team1_id']]
    team2_cards = [e for e in cards if e.get('team_id') == match['team2_id']]

    return render_template(
        'tournament/match_stats.html',
        match=match,
        events=events,
        goals=goals,
        cards=cards,
        team1_goals=team1_goals,
        team2_goals=team2_goals,
        team1_cards=team1_cards,
        team2_cards=team2_cards
    )


@app.route('/match_stats/<int:match_id>/add_event', methods=['POST'])
def add_match_event_route(match_id):
    team_id = request.form.get('team_id', type=int)
    player_name = request.form.get('player_name', '').strip()
    event_type = request.form.get('event_type', '').strip()

    if team_id and player_name and event_type in ('goal', 'green_card', 'yellow_card', 'red_card'):
        add_match_event(match_id, team_id, player_name, event_type)

    return redirect(url_for('match_stats', match_id=match_id))


@app.route('/match_stats/<int:match_id>/delete_event/<int:event_id>', methods=['POST'])
def delete_match_event_route(match_id, event_id):
    delete_match_event(event_id, match_id)
    return redirect(url_for('match_stats', match_id=match_id))


@app.route('/tournament_team/<int:team_id>')
def tournament_team_players(team_id):
    team = get_tournament_team(team_id)
    if team is None:
        abort(404)
    players = get_team_players(team_id)
    return render_template('tournament/team_players.html', team=team, players=players)


@app.route('/tournament_team/<int:team_id>/add_player', methods=['POST'])
def add_team_player_route(team_id):
    player_name = request.form.get('player_name', '').strip()
    jersey_number = request.form.get('jersey_number', type=int)
    position = request.form.get('position', '').strip()

    if player_name:
        add_team_player(team_id, player_name, jersey_number, position)

    return redirect(url_for('tournament_team_players', team_id=team_id))


@app.route('/tournament_team/<int:team_id>/delete_player/<int:player_id>', methods=['POST'])
def delete_team_player_route(team_id, player_id):
    delete_team_player(player_id, team_id)
    return redirect(url_for('tournament_team_players', team_id=team_id))




@app.route('/gallery')
def gallery():
    memories=get_memories()
    return render_template('gallery.html', memories=memories)

@app.route('/contact', methods=['GET','POST'])
def contact():
    if request.method=='POST':
        fullName = request.form.get('fullName')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')

        email_message=EmailMessage()

        email_message['subject']=f"New Contact Enquiry - {subject}"
        email_message['From'] = PANTHERS_EMAIL
        email_message['To'] = PANTHERS_EMAIL
        email_message['Reply-To'] = email

        email_message.set_content(
            f""" New enquiry recieved from the Pathers website.

                Name : {fullName}
                Email : {email}
                Subject : {subject}

                Message :
                {message}
               """
        )

        try:
            with smtplib.SMTP('smtp.gmail.com', 587) as server:
                server.starttls()

                server.login(
                    PANTHERS_EMAIL,
                    PANTHERS_EMAIL_PASSWORD
                )
                server.send_message(email_message)
            flash("Your message has been sent successfully!")
        except Exception as e:

            print("Email error :", e)
            flash("Sorry, we could not send your message.")
        return redirect(url_for('contact'))
    return render_template('contact_us.html')

@app.route('/shop')
def shop():
    return render_template('shop.html')

#Generating members reference number
def generate_membership_reference():
    return "PAN-"+uuid.uuid4().hex[:8].upper()

#Building upi payment url
def create_upi_payment_url(reference):
    upi_params={
        "pa":"8792442152@uboi",
        "pn":"Pannangala Panthers Club",
        "am":"3000.00",
        "tr":reference,
        "tn":f"Panthers Membership {reference}",
        "cu":"INR"
    }
    query_string=urllib.parse.urlencode(upi_params)
    return f"upi://pay?{query_string}"

#Generating qr code
def generate_qr_base64(payment_url):
    qr=qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=4)
    qr.add_data(payment_url)
    qr.make(fit=True)

    qr_image=qr.make_image(fill_color="black", back_color="white")
    image_buffer = io.BytesIO()
    qr_image.save(image_buffer, format="PNG")
    image_buffer.seek(0)

    encoded_image = base64.b64encode(image_buffer.getvalue()).decode("utf-8")
    return encoded_image

@app.route('/membership', methods=['GET','POST'])
def membership():
    if request.method=='POST':
        first_name=request.form.get('first_name').strip()
        last_name=request.form.get('last_name').strip()
        email=request.form.get('email').strip()
        transaction_id=request.form.get('transaction_id').strip()
        amount=3000.00
        payment_screenshot=request.files.get('payment_screenshot')

        #Validation 
        if not first_name or not last_name or not email:
            flash("Please fill in all your details.")
            return redirect(url_for('membership'))

        if not transaction_id:
            flash("Please enter your transaction ID.")
            return redirect(url_for('membership'))

        if not payment_screenshot:
            flash("please upload your payment screenshot")
            return redirect(url_for('membership'))

        if payment_screenshot.mimetype not in ALLOWED_IMAGE_TYPE:
            flash("Only JPG and PNG images are allowed.")
            return redirect(url_for('membership'))

        try:
            #Read screenshot
            screenshot_bytes=payment_screenshot.read()

            #upload to cloudinary
            upload_result=cloudinary.uploader.upload(
                io.BytesIO(screenshot_bytes), folder="pannangala_panthers/membership_payments",
                resource_type="image"
            )
            screenshot_url=upload_result["secure_url"]

            #save to mysql
            application_id=create_membership_application(
                first_name=first_name,
                last_name=last_name,
                email=email,
                transaction_id=transaction_id,
                payment_screenshot=screenshot_url,
                amount=amount
            )

            #create email
            email_message=EmailMessage()
            email_message['subject']=(f"New Membership Application {application_id}")
            email_message['From']=PANTHERS_EMAIL
            email_message['To']=PANTHERS_EMAIL

            email_message['Reply-To']=email
            email_message.set_content(f"""
            New Pannangala Panthers Membership Application

            Application ID:
            {application_id}

            --------------------------------

            MEMBER DETAILS

            First Name:
            {first_name}

            Last Name:
            {last_name}

            Email:
            {email}
            --------------------------------

            PAYMENT DETAILS

            Membership Amount:
            ₹3,000

            Transaction ID:
            {transaction_id}

            Payment Screenshot:
            {screenshot_url}

            --------------------------------

            STATUS

            Pending verification

            Please verify the UPI transaction before approving
            the membership.

            Pannangala Panthers
            """)
 
            # ATTACH SCREENSHOT
           

            if payment_screenshot.mimetype == 'image/png':
                image_subtype = 'png'
            else:
                image_subtype = 'jpeg'

            email_message.add_attachment(
                screenshot_bytes,
                maintype='image',
                subtype=image_subtype,
                filename=payment_screenshot.filename
            )


           
            # SEND EMAIL
            

            with smtplib.SMTP(
                'smtp.gmail.com',
                587
            ) as server:

                server.starttls()

                server.login(
                    PANTHERS_EMAIL,
                    PANTHERS_EMAIL_PASSWORD
                )

                server.send_message(email_message)


            print(
                "Membership application:",
                application_id
            )

            print(
                "Cloudinary URL:",
                screenshot_url
            )


            flash(
                "Membership application submitted successfully! "
                "Your payment will be verified by the Panthers team."
            )


        except Exception as e:

            print(
                "Membership application error:",
                e
            )

            flash(
                "Something went wrong while submitting "
                "your membership application."
            )


        return redirect(url_for('membership'))


    membership_reference = generate_membership_reference()
    payment_url=create_upi_payment_url(membership_reference)
    qr_code=generate_qr_base64(payment_url)

    return render_template('/membership/membership.html', qr_code=qr_code,
                           membership_reference=membership_reference)


@app.route('/login_page')
def login_page():
    return render_template('login.html')

@app.route('/register_page')
def register_page():
    return render_template('register.html')