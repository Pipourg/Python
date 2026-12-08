def main():
	texte = "Aux echecs la dame peut se deplacer dans toutes les directions dans un nombre illimite de cases"

	texte = texte.lower()
	compte = {}

	for lettre in texte:
    		if lettre >= "a" and lettre <= "z":
        		if lettre in compte:
            			compte[lettre] += 1
        		else:
            			compte[lettre] = 1

	maxi = max(compte.values())

	for lettre in sorted(compte):
    		largeur = compte[lettre] * 40 // maxi
    		print(lettre, ":", "■" * largeur, compte[lettre])
