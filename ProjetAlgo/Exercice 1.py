#  Premiere Question: On définit le graphe g1
# chaque sommet pointe vers la liste de ses voisins
g1 = {
    0: [1, 2, 5],
    1: [0, 3],
    2: [0, 3, 4],
    3: [1, 2, 4],
    4: [2, 3],
    5: [0]
}

# Étape 1 : compter le nombre de sommets
n = len(g1)  # n = 6

# Étape 2 : créer une matrice vide  n ligne, remplie de 0
matrice = []
for i in range(n):
    ligne = [0, 0, 0, 0, 0, 0]
    matrice.append(ligne)

# Étape 3 : On parcours chaque sommet et ces arrets ensuite on remplit la matrice avec des 1
for sommet, arrets in g1.items():
    for arret in arrets :
        matrice[sommet][arret] = 1

# Affichage
print("Matrice d'adjacence :")
print("Sommet 0 :", matrice[0])
print("Sommet 1 :", matrice[1])
print("Sommet 2 :", matrice[2])
print("Sommet 3 :", matrice[3])
print("Sommet 4 :", matrice[4])
print("Sommet 5 :", matrice[5])


# CONNEXION DES SOMMETS

print("Connexions des sommets :")
for sommet, arrets in g1.items():
    print("Le Sommet", sommet, "est bien connecté à :", arrets)

# Deuxieme question : Cree g2 a partir de g1
g2 = {}
for i in range(n):
    g2[i] = matrice[i]
# Affichage de g2
print(g2)