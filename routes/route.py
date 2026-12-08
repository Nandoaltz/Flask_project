from flask import Blueprint,jsonify, request, current_app
from app import db
from pydantic import ValidationError
from models.usuario import Usuario
from models.login import Login
from models.update_user import Update_User
from bson import ObjectId
from app.decorators import token_required
from datetime import datetime, timedelta, timezone
import jwt
from werkzeug.security import generate_password_hash, check_password_hash

app_main = Blueprint("app_main",__name__)

@app_main.route('/')
def index():
    return jsonify({'message':'Ola mundo'})

@app_main.route('/login',methods=['POST'])
def login():
    raw = request.get_json()
    login = Login(**raw)
    exists = db.Usuarios.find_one({'email':login.email})

    if exists and check_password_hash(exists['senha'],login.senha):
        token = jwt.encode(
            {
            'exp': datetime.now(timezone.utc) + timedelta(minutes=30),
            '_id': str(exists['_id'])
            },
            current_app.config['SECRET_KEY'],
            algorithm='HS256'
        )
        return jsonify({'token': token})
    else:
        return jsonify({'message': 'Credenciais invalidas'})

#Buscar varios usuários
@app_main.route('/usuario',methods=['GET'])
@token_required
def buscar_usuarios(data):
    usuarios = db.Usuarios.find({},{'senha':0})
    users_response = []
    for user in usuarios:
        user['_id'] = str(user['_id'])
        users_response.append(user)
    return jsonify(users_response)

#Buscar um usuário pelo id
@app_main.route('/usuario/<string:usuario_id>',methods=['GET'])
@token_required
def buscar_usuario(data,usuario_id):
    usuario = db.Usuarios.find_one({'_id':ObjectId(usuario_id)})
    usuario['_id'] = str(usuario['_id'])
    return jsonify(usuario)

#Cadastrar Um usuário novo
@app_main.route('/usuario',methods=['POST'])
def criar_usuario():
    try:
        raw = request.get_json()
        usuario = Usuario(**raw)
        usuario.senha = generate_password_hash(usuario.senha)
        db.Usuarios.insert_one(usuario.model_dump())
    except ValidationError as val:
        return jsonify({'message':f'Erro ao no preenchimento dos campos: {val}'})
    except Exception as e:
        return jsonify({'message':f'Erro na inserção de entidade: {e}'})

    return usuario.model_dump_json()

#Deletar Usuario pelo id
@app_main.route('/usuario/<string:id_usuario>',methods=['DELETE'])
@token_required
def deletar_usuario(data,id_usuario):
    delete = db.Usuarios.delete_one({'_id':ObjectId(id_usuario)})
    if id_usuario == data['_id']:
        if delete:
            return jsonify({'message':'Usuário Deletado'})
        else:
            return jsonify({'message':'Não foi possivel deletar Usuário'}), 500
    else:
        return jsonify({'message':'Não possui permissão para isso'}), 401

#Atualizar Usuario pelo id
@app_main.route('/usuario/<string:id_usuario>',methods=['PUT'])
@token_required
def atualizar_usuario(data,id_usuario):
    raw = request.get_json()
    user_update = Update_User(**raw)
    if id_usuario == data['_id']:
        db.Usuarios.update_one({'_id':ObjectId(id_usuario)},{'$set':user_update.model_dump()})
        usuario = db.Usuarios.find_one({'_id':ObjectId(id_usuario)}, {'senha':0})
        usuario['_id'] = str(usuario['_id'])
        return jsonify(usuario)
    else:
        return jsonify({'message':'Não possui permissão para isso'}), 401

@app_main.route('/upload', methods=['POST'])
@token_required
def upload_csv(data):
    request.files['files']