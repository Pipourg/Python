Nom des auteurs: Ilies AIT BOUARIB William DEBROSSE Malchaz FAROYAN

Notre outil sauvegarde les dossiers listés dans config.json dans un dossier daté (sauvegardes/backup_AAAAMMJJ_HHMMSS), il ignore les fichiers exclus (*.tmp, .git et __pycache__), indexe chaque fichier dans une base SQLite (backup.db), analyse la dernière sauvegarde et écrit ses logs dans la console et dans backup.log.

Les commandes sont à tester depuis /exercices  

uv sync
uv run pytest            
uv run ruff check        

# Fichiers de test (dont un doublon et un fichier exclu)
mkdir -p a_sauvegarder/images
echo "bonjour" > a_sauvegarder/notes.txt
echo "image" > a_sauvegarder/images/photo.jpg
cp a_sauvegarder/images/photo.jpg a_sauvegarder/images/copie_photo.jpg
echo "temporaire" > a_sauvegarder/brouillon.tmp

uv run exfinal sauvegarder           
uv run exfinal top --nombre 2        
uv run exfinal extensions            
uv run exfinal doublons              
uv run exfinal top --config absent.json  
uv run exfinal --help
