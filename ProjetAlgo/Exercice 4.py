g1 = {
    0: [1, 2, 5],
    1: [0, 3],
    2: [0, 3, 4],
    3: [1, 2, 4],
    4: [2, 3],
    5: [0]
}

def degre_sortant(voisins, i):
    # condition d'arrêt : si on a parcouru toute la liste
    if i == len(voisins):
        return 0
    # on compte 1 + le reste de la liste
    return 1 + degre_sortant(voisins, i + 1)




# on appelle la fonction pour chaque sommet
for sommet, voisins in g1.items():
    degre = degre_sortant(voisins, 0)
    print("Sommet", sommet, "→ degré sortant =", degre)

