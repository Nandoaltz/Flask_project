from functools import wraps
from flask import request, jsonify, current_app
import jwt

def token_required(f):
    @wraps(f)
    #parametros posicionais e parametros nomeados
    def decorated(*args, **kwards):
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']

            try:
                token = auth_header.split(' ')[1]
            except IndexError as e:
                return jsonify({'message':'Token invalido'})

        if not token:
            return jsonify({'message':'Token não encontrado'}), 401
        
        try:
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
        except jwt.ExpiredSignatureError as e:
            return jsonify({'message':'Token expirado'}), 401
        except jwt.InvalidTokenError as e:
            return jsonify({'message':'Token tipo invalido'}), 401

        print(data)

        return f(data, *args,**kwards)
    
    return decorated