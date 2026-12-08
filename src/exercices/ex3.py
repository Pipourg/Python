def main():
	n = int(input("Nombre de reines : "))

	plateau = [["-"] * n for i in range(n)]
	nb_reines = 0

	for l in range(n):
    		for c in range(n):
        		if plateau[l][c] == "-":
            			for i in range(n):
                			for j in range(n):
                    				if i == l or j == c or abs(i - l) == abs(j - c):
                        				if plateau[i][j] == "-":
                            					plateau[i][j] = "O"
            			plateau[l][c] = "X"
            			nb_reines += 1

	for ligne in plateau:
    		print(" ".join(ligne))

	print(nb_reines, "reines posées sur", n)
