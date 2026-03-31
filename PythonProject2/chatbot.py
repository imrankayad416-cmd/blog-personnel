from langdetect import detect, DetectorFactory

# Pour obtenir des résultats cohérents
DetectorFactory.seed = 0

def chatbot_langue():
    print("Bonjour ! Je suis votre chatbot détecteur de langue. Tape 'quit' pour quitter.")
    while True:
        texte = input("Vous: ")
        if texte.lower() == "quit":
            print("Chatbot: À bientôt !")
            break
        try:
            langue = detect(texte)
            print(f"Chatbot: La langue détectée est {langue}")
        except:
            print("Chatbot: Désolé, je n'ai pas pu détecter la langue.")

chatbot_langue()

