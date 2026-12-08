import random
import time
def main():
	choix_user = int(input())
	nombre_random = random.randint(1, 10)

	while choix_user != nombre_random:
    		if choix_user > 10 or choix_user < 1:
        		print('Votre nombre doit être compris entre 1 et 10')
    		elif choix_user - nombre_random >= 4 or choix_user - nombre_random  <= -4:
        		print('tu gèles')
    		elif choix_user - nombre_random == 3 or choix_user - nombre_random == -3:
        		print('tu refroidis')
    		elif choix_user - nombre_random == 2 or choix_user - nombre_random == -2:
        		print('tu chauffes')
    		else:
        		print('tu brules')
    		choix_user = int(input())
	print('c bon')
