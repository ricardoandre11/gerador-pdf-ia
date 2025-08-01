from app import db
from flask import Blueprint
from app.models import Users
from datetime import timedelta
from flask import jsonify, request
from flask_login import login_user, logout_user
from email_validator import validate_email, EmailNotValidError

user_bp = Blueprint('user', __name__)

@user_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('nome')
    email = data.get('mail')
    password1 = data.get('password1')
    password2 = data.get('password2')

    if not name or not email:
        return jsonify({"error": "Campos Obrigatorio"})
    
    if password1 != password2:
        return jsonify({"error": "Palavra-passe devem ser iguais"})
    
    try:
        valid_email = validate_email(email).email
    except EmailNotValidError as e:
        return jsonify({"error": "Email invalido: " + str(e)}), 400
    
    user = Users(name=name, email=valid_email, password=password2)
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": f"Usuario criado: {user.name}"}), 201

@user_bp.route('/login', methods=['POST'])
def login_page():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    user = Users.query.filter_by(email=email).first()
    if user and user.check_pass(password):
        login_user(user, remember=True, duration=timedelta(days=7))

    return jsonify({"message": "Login realizado com sucesso!"}), 200

@user_bp.route('/logout/<int:id>', methods=['GET'])
def logout(id):
    user = Users.query.get_or_404(id=id)
    logout_user()

    return jsonify({"message": "Logout feito com sucesso"})