"""
Script pour télécharger les ressources NLTK nécessaires
Exécuter ce script une seule fois après l'installation
"""

import nltk
import ssl

# Résoudre les problèmes de certificat SSL si nécessaire
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# Liste des ressources NLTK à télécharger
resources = [
    'punkt',           # Tokenizer
    'stopwords',       # Mots vides (français)
    'averaged_perceptron_tagger',  # POS tagger
    'wordnet',         # Base lexicale
]

def download_nltk_resources():
    """Télécharger toutes les ressources NLTK nécessaires"""
    print("📥 Téléchargement des ressources NLTK...")
    
    for resource in resources:
        try:
            nltk.data.find(f'tokenizers/{resource}')
            print(f"✅ {resource} déjà installé")
        except LookupError:
            try:
                nltk.data.find(f'corpora/{resource}')
                print(f"✅ {resource} déjà installé")
            except LookupError:
                try:
                    print(f"📥 Téléchargement de {resource}...")
                    nltk.download(resource, quiet=False)
                    print(f"✅ {resource} installé avec succès")
                except Exception as e:
                    print(f"❌ Erreur lors du téléchargement de {resource}: {e}")
    
    print("\n✅ Toutes les ressources NLTK sont prêtes !")
    print("Vous pouvez maintenant lancer l'application avec : python app.py")

if __name__ == "__main__":
    download_nltk_resources()