import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import SnowballStemmer
import json
import re

class IntentClassifier:
    def __init__(self):
        """Initialiser le classificateur d'intentions"""
        # Télécharger les ressources NLTK nécessaires
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords')
        
        # Stemmer français
        self.stemmer = SnowballStemmer('french')
        self.stop_words = set(stopwords.words('french'))
        
        # Définir les intentions et leurs mots-clés
        self.intents = {
            'salutation': {
                'keywords': ['bonjour', 'salut', 'bonsoir', 'hello', 'coucou', 'hey'],
                'patterns': [r'^(bonjour|salut|bonsoir|hello|coucou|hey)']
            },
            'grossesse_generale': {
                'keywords': ['enceinte', 'grossesse', 'trimestre', 'mois', 'semaine', 'bébé', 'accouchement'],
                'patterns': [r'(je suis|je|suis) enceinte', r'combien de (mois|semaines|trimestres)']
            },
            'soins_prenatals': {
                'keywords': ['consultation', 'échographie', 'examen', 'médecin', 'sage-femme', 'gynécologue', 'prénatal'],
                'patterns': [r'(rendez-vous|consultation|examen) (médical|prénatal)', r'voir (le|un) (médecin|gynécologue)']
            },
            'nutrition_grossesse': {
                'keywords': ['manger', 'alimentation', 'nutrition', 'régime', 'aliment', 'nourriture', 'vitamines'],
                'patterns': [r'(quoi|que) manger', r'alimentation (pendant|durant) (la )?grossesse']
            },
            'vaccination': {
                'keywords': ['vaccin', 'vaccination', 'immunisation', 'piqûre'],
                'patterns': [r'(vaccin|vaccination|immunisation)', r'calendrier (vaccinal|de vaccination)']
            },
            'soins_postnatal': {
                'keywords': ['après', 'accouchement', 'postnatal', 'post-partum', 'allaitement', 'césarienne'],
                'patterns': [r'après (l\')?accouchement', r'soins? (postnatal|post-partum)']
            },
            'symptomes_alerte': {
                'keywords': ['douleur', 'saignement', 'fièvre', 'contractions', 'mal', 'urgence', 'problème'],
                'patterns': [r'(j\'ai|j\'ai des|j\'ai une) (douleurs?|fièvre|saignements?)', r'(c\'est|est-ce) (grave|urgent)']
            },
            'developpement_bebe': {
                'keywords': ['bébé', 'nouveau-né', 'nourrisson', 'développement', 'croissance', 'poids', 'taille'],
                'patterns': [r'(développement|croissance) (du|de mon|d\'un) bébé', r'mon bébé (a|fait|ne fait pas)']
            },
            'nutrition_bebe': {
                'keywords': ['allaitement', 'biberon', 'lait', 'diversification', 'alimentation bébé'],
                'patterns': [r'(allaiter|donner le sein|biberon)', r'alimentation (du|de mon) bébé']
            },
            'rendez_vous': {
                'keywords': ['rendez-vous', 'rdv', 'consultation', 'rappel', 'date'],
                'patterns': [r'(prendre|fixer|avoir) (un )?rendez-vous', r'(rappel|date) (de|du) rendez-vous']
            },
            'aide_generale': {
                'keywords': ['aide', 'aider', 'information', 'question', 'savoir'],
                'patterns': [r'(peux|pouvez)-tu (m\')?aider', r'j\'ai (une |des )?questions?']
            }
        }
    
    def preprocess_text(self, text):
        """Prétraiter le texte"""
        # Convertir en minuscules
        text = text.lower()
        
        # Tokeniser
        tokens = word_tokenize(text, language='french')
        
        # Retirer la ponctuation et les stopwords
        tokens = [token for token in tokens if token.isalpha() and token not in self.stop_words]
        
        # Stemming
        stems = [self.stemmer.stem(token) for token in tokens]
        
        return {
            'original_tokens': tokens,
            'stems': stems,
            'text': text
        }
    
    def calculate_intent_score(self, processed_text, intent_data):
        """Calculer le score d'une intention"""
        score = 0
        text = processed_text['text']
        stems = processed_text['stems']
        
        # Vérifier les patterns (regex)
        for pattern in intent_data.get('patterns', []):
            if re.search(pattern, text):
                score += 3  # Bonus important pour les patterns
        
        # Vérifier les mots-clés
        keywords = intent_data.get('keywords', [])
        for keyword in keywords:
            keyword_stem = self.stemmer.stem(keyword)
            if keyword_stem in stems:
                score += 2
            elif keyword in text:
                score += 1
        
        return score
    
    def classify_intent(self, user_message):
        """Classifier l'intention de l'utilisateur"""
        processed = self.preprocess_text(user_message)
        
        # Calculer les scores pour chaque intention
        intent_scores = {}
        for intent_name, intent_data in self.intents.items():
            score = self.calculate_intent_score(processed, intent_data)
            if score > 0:
                intent_scores[intent_name] = score
        
        # Trouver l'intention avec le score le plus élevé
        if intent_scores:
            best_intent = max(intent_scores.items(), key=lambda x: x[1])
            return {
                'intent': best_intent[0],
                'confidence': best_intent[1],
                'all_scores': intent_scores
            }
        
        # Aucune intention détectée
        return {
            'intent': 'inconnu',
            'confidence': 0,
            'all_scores': {}
        }
    
    def extract_entities(self, user_message):
        """Extraire des entités du message (dates, nombres, etc.)"""
        entities = {}
        
        # Extraire les nombres (pour âge, semaines de grossesse, etc.)
        numbers = re.findall(r'\b\d+\b', user_message)
        if numbers:
            entities['numbers'] = [int(n) for n in numbers]
        
        # Extraire les mentions de semaines/mois
        if re.search(r'(semaine|semaines|mois|trimestre)', user_message.lower()):
            entities['time_unit'] = True
        
        # Extraire les mentions d'âge
        age_pattern = r'(\d+)\s*(an|ans|mois|semaines?)'
        age_matches = re.findall(age_pattern, user_message.lower())
        if age_matches:
            entities['age'] = age_matches
        
        return entities

# Instance globale du classificateur
classifier = IntentClassifier()

def get_intent(message):
    """Fonction helper pour obtenir l'intention"""
    return classifier.classify_intent(message)

def get_entities(message):
    """Fonction helper pour extraire les entités"""
    return classifier.extract_entities(message)