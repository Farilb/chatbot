from flask import Flask, render_template, request, jsonify, session
from pymongo import MongoClient
from datetime import datetime, timedelta
import json
import os
from dotenv import load_dotenv
from bson.objectid import ObjectId

# Import du système NLP avancé
try:
    from nlp.intent_classifier import get_intent, get_entities
    from nlp.response_generator import get_response
    NLP_AVAILABLE = True
except ImportError:
    print("⚠️ Module NLP avancé non disponible, utilisation du système basique")
    NLP_AVAILABLE = False

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'votre_cle_secrete_a_changer')

# Configuration MongoDB
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
client = MongoClient(MONGO_URI)
db = client['chatbot_sante']

# Collections
users_collection = db['users']
conversations_collection = db['conversations']
reminders_collection = db['reminders']

class ChatbotProcessor:
    """Système de traitement basique avec intents.json"""
    def __init__(self):
        self.load_intents()
    
    def load_intents(self):
        try:
            with open('nlp/intents.json', 'r', encoding='utf-8') as f:
                self.intents = json.load(f)
        except FileNotFoundError:
            print("⚠️ Fichier intents.json non trouvé")
            self.intents = {'intents': []}
    
    def get_response(self, user_message):
        user_message = user_message.lower()
        
        # Recherche simple par mots-clés
        for intent in self.intents['intents']:
            for pattern in intent['patterns']:
                if any(word in user_message for word in pattern.lower().split()):
                    return {
                        'response': intent['responses'][0],
                        'tag': intent['tag'],
                        'confidence': 0.8
                    }
        
        return {
            'response': "Je ne suis pas sûr de comprendre. Pouvez-vous reformuler votre question sur la santé maternelle ou infantile ?",
            'tag': 'unknown',
            'confidence': 0.0
        }

# Initialiser le chatbot basique
chatbot_basic = ChatbotProcessor()

@app.route('/')
def home():
    """Page d'accueil du chatbot"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Endpoint principal pour le chat - Compatible avec les deux systèmes"""
    data = request.json
    user_message = data.get('message', '').strip()
    user_id = data.get('user_id', session.get('user_id', 'anonymous'))
    
    if not user_message:
        return jsonify({'error': 'Message vide'}), 400
    
    # Créer/récupérer l'utilisateur dans la session
    if 'user_id' not in session and user_id == 'anonymous':
        user = {
            'created_at': datetime.utcnow(),
            'last_active': datetime.utcnow()
        }
        result = users_collection.insert_one(user)
        user_id = str(result.inserted_id)
        session['user_id'] = user_id
    
    # Choisir le système NLP (avancé ou basique)
    if NLP_AVAILABLE:
        # Système NLP avancé
        intent_result = get_intent(user_message)
        entities = get_entities(user_message)
        
        user_profile = users_collection.find_one({'_id': ObjectId(user_id)}) if user_id != 'anonymous' else None
        
        bot_response_text = get_response(
            intent=intent_result['intent'],
            entities=entities,
            user_context=user_profile
        )
        
        bot_response = {
            'response': bot_response_text,
            'tag': intent_result['intent'],
            'confidence': intent_result['confidence'],
            'entities': entities
        }
    else:
        # Système basique avec intents.json
        bot_response = chatbot_basic.get_response(user_message)
        bot_response['entities'] = {}
    
    # Sauvegarder la conversation
    conversation_data = {
        'user_id': user_id,
        'user_message': user_message,
        'bot_response': bot_response['response'],
        'timestamp': datetime.utcnow(),
        'intent': bot_response['tag'],
        'confidence': bot_response.get('confidence', 0),
        'entities': bot_response.get('entities', {})
    }
    conversations_collection.insert_one(conversation_data)
    
    # Mettre à jour l'activité utilisateur
    if user_id != 'anonymous':
        users_collection.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'last_active': datetime.utcnow()}}
        )
    
    return jsonify(bot_response)

@app.route('/api/chat', methods=['POST'])
def api_chat():
    """Endpoint alternatif pour le chat (compatibilité avec nouvelle interface)"""
    return chat()

@app.route('/register', methods=['POST'])
def register_user():
    """Enregistrer un nouvel utilisateur avec ses informations"""
    data = request.json
    user_data = {
        'name': data.get('name'),
        'phone': data.get('phone'),
        'pregnancy_week': data.get('pregnancy_week'),
        'baby_birth_date': data.get('baby_birth_date'),
        'due_date': data.get('due_date'),
        'children': data.get('children', []),
        'created_at': datetime.utcnow(),
        'vaccination_reminders': data.get('vaccination_reminders', True),
        'appointment_reminders': data.get('appointment_reminders', True),
        'last_active': datetime.utcnow()
    }
    
    result = users_collection.insert_one(user_data)
    user_id = str(result.inserted_id)
    session['user_id'] = user_id
    
    return jsonify({
        'user_id': user_id,
        'status': 'success',
        'message': 'Utilisateur enregistré avec succès'
    })

@app.route('/api/user/profile', methods=['GET', 'POST'])
def user_profile():
    """Gérer le profil utilisateur"""
    user_id = session.get('user_id')
    
    if not user_id:
        return jsonify({'error': 'Non authentifié'}), 401
    
    if request.method == 'GET':
        # Récupérer le profil
        user = users_collection.find_one({'_id': ObjectId(user_id)})
        if user:
            user['_id'] = str(user['_id'])
            # Convertir les dates en string
            for key in ['created_at', 'last_active', 'due_date', 'baby_birth_date']:
                if key in user and user[key]:
                    user[key] = user[key].isoformat() if hasattr(user[key], 'isoformat') else str(user[key])
            return jsonify({'profile': user})
        return jsonify({'profile': None})
    
    elif request.method == 'POST':
        # Mettre à jour le profil
        data = request.json
        update_data = {'last_active': datetime.utcnow()}
        
        # Champs optionnels
        allowed_fields = ['name', 'phone', 'pregnancy_week', 'baby_birth_date', 
                         'due_date', 'children', 'vaccination_reminders', 'appointment_reminders']
        
        for field in allowed_fields:
            if field in data:
                update_data[field] = data[field]
        
        users_collection.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': update_data}
        )
        
        return jsonify({
            'message': 'Profil mis à jour',
            'status': 'success'
        })

@app.route('/set_reminder', methods=['POST'])
def set_reminder():
    """Créer un rappel pour l'utilisateur"""
    data = request.json
    user_id = data.get('user_id', session.get('user_id'))
    
    if not user_id:
        return jsonify({'error': 'Utilisateur non identifié'}), 400
    
    reminder_data = {
        'user_id': user_id,
        'reminder_type': data.get('type'),  # 'vaccine', 'appointment', 'consultation'
        'due_date': datetime.fromisoformat(data.get('due_date')) if data.get('due_date') else None,
        'message': data.get('message'),
        'sent': False,
        'created_at': datetime.utcnow()
    }
    
    result = reminders_collection.insert_one(reminder_data)
    
    return jsonify({
        'status': 'reminder_set',
        'reminder_id': str(result.inserted_id),
        'message': 'Rappel créé avec succès'
    })

@app.route('/api/reminders', methods=['GET'])
def get_reminders():
    """Récupérer les rappels d'un utilisateur"""
    user_id = session.get('user_id')
    
    if not user_id:
        return jsonify({'reminders': []})
    
    reminders = list(reminders_collection.find({
        'user_id': user_id,
        'sent': False
    }).sort('due_date', 1))
    
    # Convertir pour JSON
    for reminder in reminders:
        reminder['_id'] = str(reminder['_id'])
        if 'due_date' in reminder and reminder['due_date']:
            reminder['due_date'] = reminder['due_date'].isoformat()
        if 'created_at' in reminder:
            reminder['created_at'] = reminder['created_at'].isoformat()
    
    return jsonify({'reminders': reminders})

@app.route('/api/historique', methods=['GET'])
def get_historique():
    """Récupérer l'historique des conversations"""
    user_id = session.get('user_id')
    
    if not user_id:
        return jsonify({'conversations': []})
    
    conversations = list(conversations_collection.find(
        {'user_id': user_id}
    ).sort('timestamp', 1).limit(50))
    
    # Convertir pour JSON
    for conv in conversations:
        conv['_id'] = str(conv['_id'])
        conv['timestamp'] = conv['timestamp'].isoformat()
    
    return jsonify({'conversations': conversations})

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Obtenir des statistiques sur les conversations"""
    user_id = session.get('user_id')
    
    if not user_id:
        return jsonify({'stats': {}})
    
    # Compter les messages
    total_messages = conversations_collection.count_documents({'user_id': user_id})
    
    # Intentions les plus fréquentes
    pipeline = [
        {'$match': {'user_id': user_id}},
        {'$group': {'_id': '$intent', 'count': {'$sum': 1}}},
        {'$sort': {'count': -1}},
        {'$limit': 5}
    ]
    top_intents = list(conversations_collection.aggregate(pipeline))
    
    return jsonify({
        'stats': {
            'total_messages': total_messages,
            'top_intents': top_intents
        }
    })

@app.route('/api/clear', methods=['POST'])
def clear_session():
    """Effacer la session et commencer une nouvelle conversation"""
    session.clear()
    return jsonify({'message': 'Session effacée', 'status': 'success'})

@app.route('/health', methods=['GET'])
def health_check():
    """Vérifier l'état de l'application"""
    nlp_status = "advanced" if NLP_AVAILABLE else "basic"
    
    try:
        # Test connexion MongoDB
        db.command('ping')
        db_status = "connected"
    except:
        db_status = "disconnected"
    
    return jsonify({
        'status': 'healthy',
        'nlp_system': nlp_status,
        'database': db_status,
        'timestamp': datetime.utcnow().isoformat()
    })

if __name__ == '__main__':
    print(f"""
╔════════════════════════════════════════════════════╗
║  🤱 Chatbot Santé Maternelle & Infantile          ║
╠════════════════════════════════════════════════════╣
║  Système NLP: {'✅ Avancé (NLTK)' if NLP_AVAILABLE else '⚠️  Basique (intents.json)'}              ║
║  Base de données: MongoDB                          ║
║  Port: 5000                                        ║
╚════════════════════════════════════════════════════╝
    """)
    app.run(debug=True, port=5000)