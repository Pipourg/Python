import random
import time

def main():
	choix_user = int(input())
	nombre_random = random.randint(1, 10)

	while choix_user != nombre_random:
    		if choix_user < nombre_random:
        		print('c plus')
    		elif choix_user > nombre_random:
        		print('c moins')
    		choix_user = int(input())
	print('c bon')
	time.sleep(5)
