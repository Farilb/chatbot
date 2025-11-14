import random
import json

class ResponseGenerator:
    def __init__(self):
        """Initialiser le générateur de réponses"""
        
        # Base de connaissances médicales (à enrichir avec des sources validées)
        self.responses = {
            'salutation': [
                "Bonjour ! 👋 Je suis ravie de vous accompagner. Comment puis-je vous aider aujourd'hui ?",
                "Bonjour ! Bienvenue sur votre assistant santé maternelle et infantile. Que puis-je faire pour vous ?",
                "Salut ! Je suis là pour répondre à toutes vos questions sur la maternité et la santé infantile. 😊"
            ],
            
            'grossesse_generale': {
                'intro': "Félicitations pour votre grossesse ! 🤰",
                'content': """
Voici quelques informations importantes :

**Les trimestres de grossesse :**
• 1er trimestre (semaines 1-13) : Formation des organes vitaux
• 2ème trimestre (semaines 14-27) : Croissance et développement
• 3ème trimestre (semaines 28-40) : Préparation à la naissance

**Signes à surveiller :**
• Saignements anormaux
• Douleurs abdominales intenses
• Absence de mouvements du bébé
• Fièvre persistante

⚠️ En cas de doute, consultez immédiatement un professionnel de santé.

Quelle semaine de grossesse êtes-vous ?
"""
            },
            
            'soins_prenatals': {
                'intro': "Les consultations prénatales sont essentielles ! 🏥",
                'content': """
**Calendrier recommandé des consultations :**
• 1ère consultation : Avant 12 semaines
• Ensuite : Une consultation par mois
• Échographies : 3 au minimum (12, 22 et 32 semaines)

**Examens importants :**
• Tests sanguins (groupe sanguin, rubéole, toxoplasmose)
• Dépistage du diabète gestationnel (24-28 semaines)
• Test de streptocoque B (35-37 semaines)

**Documents à préparer :**
• Carnet de grossesse
• Carte vitale et mutuelle
• Résultats des examens précédents

Avez-vous déjà pris votre premier rendez-vous ?
"""
            },
            
            'nutrition_grossesse': {
                'intro': "Une bonne nutrition est essentielle pendant la grossesse ! 🥗",
                'content': """
**Aliments recommandés :**
• Fruits et légumes frais (5 portions/jour)
• Protéines : viande bien cuite, poisson, œufs, légumineuses
• Produits laitiers (calcium)
• Céréales complètes
• Eau (1,5 à 2 litres/jour)

**Aliments à éviter :**
• Viande et poisson crus (sushi, carpaccio)
• Fromages au lait cru
• Alcool et tabac (absolument interdits)
• Caféine (limiter à 200mg/jour)
• Foie (excès de vitamine A)

**Suppléments recommandés :**
• Acide folique (vitamine B9) : 400-800 μg/jour
• Vitamine D
• Fer (si nécessaire)

Avez-vous des questions spécifiques sur votre alimentation ?
"""
            },
            
            'vaccination': {
                'intro': "Les vaccinations protègent votre enfant ! 💉",
                'content': """
**Calendrier vaccinal (premiers mois) :**

**À la naissance :**
• BCG (selon les recommandations)
• Hépatite B (1ère dose)

**2 mois :**
• DTCoq-Polio-Hib (diphtérie, tétanos, coqueluche, polio, haemophilus)
• Pneumocoque
• Hépatite B (2ème dose)

**4 mois :**
• DTCoq-Polio-Hib (2ème dose)
• Pneumocoque (2ème dose)

**6 mois :**
• Hépatite B (3ème dose)

**11 mois :**
• DTCoq-Polio-Hib (3ème dose)
• Pneumocoque (3ème dose)

**12 mois :**
• ROR (rougeole, oreillons, rubéole)
• Méningocoque C

⚠️ Ce calendrier est indicatif. Consultez votre médecin pour un suivi personnalisé.

Quel âge a votre enfant ?
"""
            },
            
            'soins_postnatal': {
                'intro': "La période post-accouchement nécessite une attention particulière ! 🤱",
                'content': """
**Soins pour la maman :**
• Repos : Dormez quand bébé dort
• Hygiène : Soins du périnée, douche quotidienne
• Alimentation : Équilibrée et hydratation
• Activité : Reprise progressive après 6 semaines
• Suivi : Visite postnatale à 6-8 semaines

**Signes d'alerte :**
• Fièvre supérieure à 38°C
• Saignements abondants
• Douleurs pelviennes intenses
• Symptômes de dépression post-partum

**Allaitement :**
• À la demande (8-12 fois/jour)
• Position confortable
• Hydratation de la maman
• Aide si difficultés (sage-femme, consultante en lactation)

Comment vous sentez-vous depuis l'accouchement ?
"""
            },
            
            'symptomes_alerte': {
                'intro': "⚠️ ATTENTION - Symptômes nécessitant une consultation :",
                'content': """
**CONSULTEZ IMMÉDIATEMENT si vous avez :**

**Pendant la grossesse :**
• Saignements vaginaux importants
• Douleurs abdominales sévères
• Contractions régulières avant terme
• Perte de liquide (rupture de la poche des eaux)
• Absence de mouvements du bébé pendant 24h
• Maux de tête violents avec troubles visuels
• Fièvre supérieure à 38,5°C

**Après l'accouchement :**
• Saignements très abondants (plus qu'une serviette/heure)
• Fièvre supérieure à 38°C
• Douleurs pelviennes intenses
• Écoulement vaginal malodorant
• Seins très douloureux, rouges, chauds

**Pour le bébé :**
• Fièvre (température > 38°C)
• Refus de s'alimenter
• Léthargie inhabituelle
• Pleurs inconsolables
• Difficultés respiratoires
• Vomissements répétés

🚨 EN CAS D'URGENCE : Appelez le 15 (SAMU) ou rendez-vous aux urgences !

Décrivez-moi vos symptômes pour que je puisse mieux vous orienter.
"""
            },
            
            'developpement_bebe': {
                'intro': "Le développement de bébé se fait progressivement ! 👶",
                'content': """
**Étapes du développement (repères moyens) :**

**0-3 mois :**
• Suit les objets du regard
• Sourit en réponse
• Tient sa tête brièvement

**4-6 mois :**
• Se retourne
• Rit aux éclats
• Saisit les objets

**7-9 mois :**
• S'assoit sans aide
• Babille (ba-ba, da-da)
• Rampe ou se déplace

**10-12 mois :**
• Se met debout avec appui
• Dit quelques mots
• Comprend des consignes simples

**13-18 mois :**
• Marche seul
• Dit 10-20 mots
• Commence à manger seul

⚠️ Chaque enfant se développe à son rythme. Ces repères sont indicatifs.

Quel âge a votre bébé et quelle est votre question ?
"""
            },
            
            'nutrition_bebe': {
                'intro': "L'alimentation de bébé évolue avec son âge ! 🍼",
                'content': """
**0-6 mois : Lait exclusivement**
• Allaitement maternel recommandé
• Ou lait infantile 1er âge
• À la demande (8-12 tétées/jour au début)

**6-12 mois : Diversification alimentaire**
• Introduction progressive des aliments
• Commencer par légumes et fruits cuits
• Puis céréales, viandes, poissons
• Continuer le lait (maternel ou 2ème âge)

**Ordre d'introduction (vers 6 mois) :**
1. Légumes cuits mixés
2. Fruits cuits ou écrasés
3. Céréales sans gluten puis avec gluten
4. Viandes et poissons bien cuits
5. Œuf (jaune puis blanc)
6. Produits laitiers adaptés

**Aliments interdits avant 1 an :**
• Miel (risque botulisme)
• Lait de vache entier
• Fruits à coques entiers
• Sel et sucre ajoutés

Quel âge a votre bébé et où en êtes-vous dans la diversification ?
"""
            },
            
            'rendez_vous': {
                'intro': "Je peux vous aider avec vos rendez-vous ! 📅",
                'content': """
**Gestion des rendez-vous médicaux :**

Je peux vous aider à :
• Vous rappeler les dates importantes
• Suivre le calendrier de vos consultations
• Noter vos prochains rendez-vous

**Rendez-vous importants :**
• Consultations prénatales mensuelles
• Échographies (12, 22, 32 semaines)
• Visite postnatale (6-8 semaines après accouchement)
• Vaccinations du bébé
• Visites pédiatriques régulières

Pour activer les rappels, j'aurais besoin de :
• Votre semaine de grossesse (si enceinte)
• L'âge de votre bébé (si né)
• Les dates de vos prochains rendez-vous

Souhaitez-vous configurer des rappels ?
"""
            },
            
            'aide_generale': [
                """Je peux vous aider avec de nombreux sujets ! Voici ce que je peux faire :

📋 **Informations sur la grossesse**
• Trimestres et étapes
• Symptômes normaux et signes d'alerte
• Préparation à l'accouchement

🏥 **Soins médicaux**
• Calendrier des consultations
• Examens prénatals
• Soins postnataux

🍎 **Nutrition**
• Alimentation pendant la grossesse
• Diversification alimentaire
• Allaitement

💉 **Vaccinations**
• Calendrier vaccinal
• Rappels importants

👶 **Développement de bébé**
• Étapes du développement
• Soins quotidiens

Que souhaitez-vous savoir plus précisément ?"""
            ],
            
            'inconnu': [
                "Je ne suis pas sûr de bien comprendre votre question. Pouvez-vous reformuler ou préciser ce que vous souhaitez savoir ?",
                "Je n'ai pas bien compris. Voici quelques sujets sur lesquels je peux vous aider : grossesse, nutrition, vaccinations, soins du bébé. Que voulez-vous savoir ?",
                "Pardon, je n'ai pas saisi. Posez-moi une question sur la santé maternelle ou infantile, je ferai de mon mieux pour vous répondre ! 😊"
            ]
        }
    
    def generate_response(self, intent, entities=None, user_context=None):
        """Générer une réponse basée sur l'intention détectée"""
        
        # Récupérer la réponse pour cette intention
        response_data = self.responses.get(intent)
        
        if response_data is None:
            response_data = self.responses['inconnu']
        
        # Si c'est une liste, choisir aléatoirement
        if isinstance(response_data, list):
            return random.choice(response_data)
        
        # Si c'est un dictionnaire avec intro et content
        if isinstance(response_data, dict):
            intro = response_data.get('intro', '')
            content = response_data.get('content', '')
            return f"{intro}\n\n{content}"
        
        return str(response_data)
    
    def personalize_response(self, response, user_profile):
        """Personnaliser la réponse avec les infos de l'utilisateur"""
        if not user_profile:
            return response
        
        # Remplacer les placeholders si nécessaire
        # Exemple : {name}, {week}, etc.
        # À implémenter selon vos besoins
        
        return response

# Instance globale du générateur
generator = ResponseGenerator()

def get_response(intent, entities=None, user_context=None):
    """Fonction helper pour générer une réponse"""
    return generator.generate_response(intent, entities, user_context)