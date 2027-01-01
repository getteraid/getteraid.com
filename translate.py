"""Makes fr/index.html and es/index.html from index.html (English).

Run it after every change to index.html:  python translate.py
It stops and names any text that has no translation yet. The words in the picture
of the app window are the app's own, from its texts.py.
"""
import re
import hashlib
import subprocess
from datetime import date
import json
from html import escape
from pathlib import Path

HERE = Path(__file__).parent

# English: (French, Spanish)
TEXT = {
    "Features": ("Fonctions", "Funciones"),
    "How it works": ("Comment ça marche", "Cómo funciona"),
    "Questions": ("Questions", "Preguntas"),
    "Download": ("Télécharger", "Descargar"),
    "Save YouTube videos and Spotify songs": ("Enregistrez des vidéos YouTube et des chansons Spotify", "Guarda vídeos de YouTube y canciones de Spotify"),
    "to your PC": ("sur votre PC", "en tu PC"),
    "Free for Windows 10 &amp; 11": ("Gratuit pour Windows 10 et 11", "Gratis para Windows 10 y 11"),
    "Save YouTube videos in up to 4K and turn Spotify playlists into audio files with matching tracks from YouTube Music.": (
        "Enregistrez des vidéos YouTube jusqu’en 4K et transformez vos playlists Spotify en fichiers audio, avec les titres correspondants trouvés sur YouTube Music.",
        "Guarda vídeos de YouTube hasta en 4K y convierte listas de Spotify en archivos de audio con las canciones correspondientes de YouTube Music."),
    "Download for Windows": ("Télécharger pour Windows", "Descargar para Windows"),
    "See the features": ("Voir les fonctions", "Ver las funciones"),
    "Windows 10 and 11, 64-bit": ("Windows 10 et 11, 64 bits", "Windows 10 y 11, 64 bits"),
    "The videos and album shown are made up. Getteraid does not host or supply any content. Only save videos and music that are yours or that you have permission to download.": (
        "Les vidéos et l’album affichés sont fictifs. Getteraid n’héberge et ne fournit aucun contenu. N’enregistrez que des vidéos et de la musique qui vous appartiennent ou que vous avez l’autorisation de télécharger.",
        "Los vídeos y el álbum que se muestran son ficticios. Getteraid no aloja ni ofrece contenido. Guarda solo vídeos y música que sean tuyos o que tengas permiso para descargar."),
    "Everything is on one screen": ("Tout est sur un seul écran", "Todo en una sola pantalla"),
    "The marked part is cut from the saved file": ("La partie hachurée est retirée du fichier", "La parte rayada se quita del archivo"),
    "From 360p up to 4K": ("De 360p à la 4K", "Desde 360p hasta 4K"),
    "Set the highest resolution you want, or take the best one the video has. You can also save only the audio, as M4A or MP3.": (
        "Fixez la résolution maximale, ou prenez la meilleure disponible pour la vidéo. Vous pouvez aussi n’enregistrer que l’audio, en M4A ou en MP3.",
        "Fija la resolución máxima que quieras o usa la mejor que tenga el vídeo. También puedes guardar solo el audio, en M4A o MP3."),
    "Skip sponsors": ("Sans les parties sponsorisées", "Sin patrocinios"),
    "Cuts out sponsor segments that viewers have reported to SponsorBlock.": (
        "Retire les passages sponsorisés que les spectateurs ont signalés à SponsorBlock.",
        "Quita los segmentos patrocinados que los espectadores han señalado en SponsorBlock."),
    "Songs, albums and playlists from Spotify links": ("Chansons, albums et playlists depuis un lien Spotify", "Canciones, álbumes y listas con enlaces de Spotify"),
    "Getteraid reads the track list from Spotify, finds each song on YouTube Music and saves that audio with its title and cover.": (
        "Getteraid lit la liste des titres sur Spotify, trouve chaque chanson sur YouTube Music et enregistre cet audio avec son titre et sa pochette.",
        "Getteraid lee la lista de canciones en Spotify, busca cada una en YouTube Music y guarda ese audio con su título y su portada."),
    "A queue that remembers": ("Une file d’attente qui se souvient", "Una cola que se conserva"),
    "Paste as many links as you like, one per line. Close the app and the list is there next time.": (
        "Collez autant de liens que vous voulez, un par ligne. Fermez l’application, la liste sera là la prochaine fois.",
        "Pega todos los enlaces que quieras, uno por línea. Cierra la aplicación y la lista seguirá ahí la próxima vez."),
    "Subtitles inside the video": ("Sous-titres dans la vidéo", "Subtítulos dentro del vídeo"),
    "English, every language or your own list, built into the MP4.": (
        "Anglais, toutes les langues ou votre propre liste, intégrés au MP4.",
        "Inglés, todos los idiomas o tu propia lista, incluidos en el MP4."),
    "Whole playlists": ("Playlists entières", "Listas completas"),
    "Turn on one switch and a playlist link saves every video in it. Press Sync later to get only what was added.": (
        "Activez une option, et un lien de playlist enregistre toutes ses vidéos. Plus tard, cliquez sur « Synchroniser » pour télécharger seulement les ajouts.",
        "Activa una opción y el enlace de una lista guardará todos sus vídeos. Más adelante, pulsa «Sincronizar» para descargar solo lo nuevo."),
    "Details before you start": ("Les détails avant de commencer", "Los detalles antes de empezar"),
    "Each video shows its picture, length and estimated size in the queue.": (
        "Chaque vidéo affiche son image, sa durée et sa taille estimée dans la file d’attente.",
        "Cada vídeo muestra su imagen, duración y tamaño estimado en la cola."),
    "Tidy files": ("Des fichiers bien rangés", "Archivos ordenados"),
    "The title, details and thumbnail are saved in the file, in the folder you pick.": (
        "Le titre, les informations et la miniature sont enregistrés dans le fichier, dans le dossier choisi.",
        "El título, los datos y la miniatura se guardan en el archivo, en la carpeta que elijas."),
    "Update with a button": ("Mise à jour en un clic", "Actualiza con un botón"),
    "Getteraid looks for new versions when it opens, also of yt-dlp and spotDL, the downloaders inside. Press Update to install them.": (
        "À l’ouverture, Getteraid recherche les nouvelles versions, y compris celles de yt-dlp et de spotDL, les outils de téléchargement intégrés. Cliquez sur « Mettre à jour » pour les installer.",
        "Al abrirse, Getteraid busca nuevas versiones, también de yt-dlp y spotDL, las herramientas de descarga incluidas. Pulsa «Actualizar» para instalarlas."),
    "Three steps to a saved file": ("Trois étapes, et c’est enregistré", "Tres pasos y archivo guardado"),
    "Paste a link": ("Collez un lien", "Pega un enlace"),
    "Copy it from YouTube or Spotify and press Add. You can type a search instead.": (
        "Copiez-le depuis YouTube ou Spotify et cliquez sur « Ajouter ». Vous pouvez aussi taper une recherche.",
        "Cópialo de YouTube o Spotify y pulsa «Añadir». También puedes escribir una búsqueda."),
    "Choose how to save it": ("Choisissez les réglages", "Elige cómo guardarlo"),
    "Pick the resolution or song format, and the folder. Your choices stay set for next time.": (
        "Choisissez la résolution ou le format audio, et le dossier. Vos choix sont conservés pour la prochaine fois.",
        "Elige la resolución o el formato de audio, y la carpeta. Tus ajustes se conservan para la próxima vez."),
    "Press Start downloads": ("Cliquez sur « Lancer les téléchargements »", "Pulsa «Iniciar descargas»"),
    "Watch the speed and time left, then open the folder from the app.": (
        "Suivez la vitesse et le temps restant, puis ouvrez le dossier depuis l’application.",
        "Mira la velocidad y el tiempo restante, y abre la carpeta desde la aplicación."),
    "Download Getteraid": ("Télécharger Getteraid", "Descargar Getteraid"),
    "Run the setup file and open Getteraid from the Start menu. You don’t need to be an administrator.": (
        "Lancez le fichier d’installation, puis ouvrez Getteraid depuis le menu Démarrer. Pas besoin d’être administrateur.",
        "Ejecuta el instalador y abre Getteraid desde el menú Inicio. No necesitas ser administrador."),
    "Version": ("Version", "Versión"),
    "File size": ("Taille", "Tamaño"),
    "32 MB": ("32 Mo", "32 MB"),
    "Works on": ("Compatible", "Compatible"),
    "Languages": ("Langues", "Idiomas"),
    "English, French and Spanish. The setup screens are in English": (
        "Français, anglais et espagnol. L’installation est en anglais", "Español, inglés y francés. La instalación está en inglés"),
    "First start": ("Au premier lancement", "Primer inicio"),
    "Downloads ffmpeg and Deno once, about 140 MB, unless your PC has them": (
        "Télécharge une seule fois ffmpeg et Deno, environ 140 Mo, sauf si votre PC les a déjà",
        "Descarga ffmpeg y Deno una sola vez, unos 140 MB, salvo que tu PC ya los tenga"),
    "Windows says it protected my PC. What do I do?": (
        "Windows dit avoir protégé mon ordinateur. Que faire ?", "Windows dice que protegió mi PC. ¿Qué hago?"),
    "Windows shows this for apps that aren’t signed with a paid certificate, and Getteraid isn’t. If you downloaded it from getteraid.com, choose More info, then Run anyway.": (
        "Windows affiche ce message pour les applications qui ne sont pas signées avec un certificat payant, et Getteraid ne l’est pas. Si vous l’avez téléchargé sur getteraid.com, choisissez « Informations complémentaires », puis « Exécuter quand même ».",
        "Windows muestra este aviso con las aplicaciones que no están firmadas con un certificado de pago, y Getteraid no lo está. Si lo descargaste de getteraid.com, elige «Más información» y luego «Ejecutar de todas formas»."),
    "Does the music come from Spotify?": ("La musique vient-elle de Spotify ?", "¿La música viene de Spotify?"),
    "No. The song list comes from Spotify and the audio comes from YouTube Music or YouTube, at about 128 kbps. With a cookies.txt file from a YouTube Music Premium account it goes up to 256 kbps. Now and then the match can be a different version of a song.": (
        "Non. La liste des titres vient de Spotify et l’audio vient de YouTube Music ou de YouTube, à environ 128 kbit/s. Avec un fichier cookies.txt d’un compte YouTube Music Premium, il monte jusqu’à 256 kbit/s. Il arrive que la chanson trouvée soit une autre version.",
        "No. La lista de canciones viene de Spotify y el audio viene de YouTube Music o YouTube, a unos 128 kbps. Con un archivo cookies.txt de una cuenta de YouTube Music Premium llega hasta 256 kbps. A veces la canción encontrada puede ser otra versión."),
    "Which videos and songs may I download?": ("Quelles vidéos et chansons puis-je télécharger ?", "¿Qué vídeos y canciones puedo descargar?"),
    "Your own, and those you have permission to save. YouTube’s and Spotify’s terms limit downloading, and copyright rules differ by country, so check what applies to you.": (
        "Les vôtres, et celles que vous avez l’autorisation d’enregistrer. Les conditions de YouTube et de Spotify limitent le téléchargement, et le droit d’auteur varie selon les pays. Vérifiez ce qui s’applique à vous.",
        "Los tuyos y los que tengas permiso para guardar. Las condiciones de YouTube y Spotify limitan las descargas, y los derechos de autor varían según el país. Comprueba qué se aplica en tu caso."),
    "A download stopped working. How do I fix it?": ("Un téléchargement ne marche plus. Que faire ?", "Una descarga dejó de funcionar. ¿Cómo lo arreglo?"),
    "The queue says why it failed and has a Retry button. If it fails again, press Check next to yt-dlp, or spotDL for Spotify links, install the update and retry.": (
        "La file d’attente indique la cause de l’échec et propose un bouton « Réessayer ». Si l’échec se répète, cliquez sur « Vérifier » à côté de yt-dlp, ou de spotDL pour les liens Spotify, installez la mise à jour et réessayez.",
        "La cola indica por qué falló y tiene un botón «Reintentar». Si vuelve a fallar, pulsa «Buscar» junto a yt-dlp, o junto a spotDL si el enlace es de Spotify, instala la actualización y reinténtalo."),
    "How do I get a newer version?": ("Comment obtenir une version plus récente ?", "¿Cómo consigo una versión más reciente?"),
    "Getteraid tells you about a new version when it opens. Press Update to install it. You can also press About, then Check for updates.": (
        "Getteraid vous signale une nouvelle version à l’ouverture. Cliquez sur « Mettre à jour » pour l’installer. Vous pouvez aussi cliquer sur « À propos », puis sur « Rechercher des mises à jour ».",
        "Getteraid te avisa al abrirse cuando hay una nueva versión. Pulsa «Actualizar» para instalarla. También puedes pulsar «Acerca de» y luego «Buscar actualizaciones»."),
    "How do I remove Getteraid?": ("Comment désinstaller Getteraid ?", "¿Cómo desinstalo Getteraid?"),
    "Uninstall it from Windows Settings, under Apps. Your downloads stay where they are.": (
        "Désinstallez-le depuis les Paramètres de Windows, dans Applications. Vos téléchargements restent à leur place.",
        "Desinstálalo desde la Configuración de Windows, en Aplicaciones. Tus descargas se quedan donde están."),
    "Support Getteraid": ("Soutenir Getteraid", "Apoya Getteraid"),
    "If the app is useful to you, you can leave a tip on Ko-fi, or send Bitcoin or Ethereum.": (
        "Si l’application vous est utile, vous pouvez laisser un pourboire sur Ko-fi ou envoyer des bitcoins ou de l’ether.",
        "Si la aplicación te resulta útil, puedes dejar una propina en Ko-fi o enviar bitcoin o ether."),
    "Tip on Ko-fi": ("Laisser un pourboire sur Ko-fi", "Dejar una propina en Ko-fi"),
    "Bitcoin network (BTC)": ("Réseau Bitcoin (BTC)", "Red Bitcoin (BTC)"),
    "Ethereum mainnet (ETH)": ("Réseau principal Ethereum (ETH)", "Red principal de Ethereum (ETH)"),
    "Show Bitcoin QR code": ("Afficher le code QR Bitcoin", "Mostrar el código QR de Bitcoin"),
    "Hide Bitcoin QR code": ("Masquer le code QR Bitcoin", "Ocultar el código QR de Bitcoin"),
    "Show Ethereum QR code": ("Afficher le code QR Ethereum", "Mostrar el código QR de Ethereum"),
    "Hide Ethereum QR code": ("Masquer le code QR Ethereum", "Ocultar el código QR de Ethereum"),
    "Copy": ("Copier", "Copiar"),
    "Bitcoin and Ethereum payments can’t be reversed. Check the address before you send.": (
        "Les paiements en Bitcoin et en Ethereum sont irréversibles. Vérifiez l’adresse avant d’envoyer.",
        "Los pagos con Bitcoin y Ethereum no se pueden revertir. Comprueba la dirección antes de enviar."),
    "Built with yt-dlp, spotDL, ffmpeg and Deno. Getteraid is not affiliated with or endorsed by YouTube, Google or Spotify.": (
        "Créé avec yt-dlp, spotDL, ffmpeg et Deno. Getteraid n’est ni affilié à YouTube, Google ou Spotify, ni approuvé par eux.",
        "Creado con yt-dlp, spotDL, ffmpeg y Deno. Getteraid no está afiliado a YouTube, Google ni Spotify, ni cuenta con su respaldo."),
    "Release notes": (
        "Notes de version",
        "Notas de la versión"),
    "Show Bitcoin and Ethereum addresses": ("Afficher les adresses Bitcoin et Ethereum", "Mostrar las direcciones de Bitcoin y Ethereum"),
    "Hide Bitcoin and Ethereum addresses": ("Masquer les adresses Bitcoin et Ethereum", "Ocultar las direcciones de Bitcoin y Ethereum"),
    "Contact:": ("Contact :", "Contacto:"),
}

HISTORY = {
    "New": ("Nouveauté", "Nuevo"),
    "Improved": ("Amélioration", "Mejora"),
    "Fixed": ("Correction", "Corrección"),
    "Latest": ("Dernière version", "Última versión"),
    "What’s new in Getteraid for Windows.": ("Les nouveautés de Getteraid pour Windows.", "Novedades de Getteraid para Windows."),
    "January 1, 2027": ("1er janvier 2027", "1 de enero de 2027"),
    "Paste several links at once, one per line.": (
        "Collez plusieurs liens à la fois, un par ligne.",
        "Pega varios enlaces a la vez, uno por línea."),
    "A finished playlist in the queue has a Sync button that downloads only what was added since. It works with YouTube, YouTube Music and Spotify playlists. If you remove the playlist from the queue, Getteraid forgets what it already has, but your files stay.": (
        "Une playlist terminée dans la file a un bouton « Synchroniser », qui télécharge seulement ce qui a été ajouté depuis. Il fonctionne avec les playlists YouTube, YouTube Music et Spotify. Si vous retirez la playlist de la file, Getteraid oublie ce qu’il a déjà téléchargé, mais vos fichiers restent.",
        "Una lista terminada en la cola tiene un botón «Sincronizar» que descarga solo lo que se añadió después. Funciona con listas de YouTube, YouTube Music y Spotify. Si quitas la lista de la cola, Getteraid olvida lo que ya descargó, pero tus archivos se conservan."),
    "When it opens, Getteraid checks for new versions of itself, yt-dlp and spotDL. Press Update or Later. You can turn this off in About.": (
        "À l’ouverture, Getteraid recherche les nouvelles versions de l’application, de yt-dlp et de spotDL. Choisissez « Mettre à jour » ou « Plus tard ». Vous pouvez désactiver cette recherche dans « À propos ».",
        "Al abrirse, Getteraid busca nuevas versiones de la aplicación, de yt-dlp y de spotDL. Elige «Actualizar» o «Más tarde». Puedes desactivarlo en «Acerca de»."),
    "What’s new in About opens these release notes.": (
        "« Nouveautés », dans « À propos », ouvre ces notes de version.",
        "«Novedades», en «Acerca de», abre estas notas de la versión."),
    "A playlist no longer counts as failed because some of its videos are unavailable.": (
        "Une playlist n’est plus marquée comme échouée parce que certaines de ses vidéos sont indisponibles.",
        "Una lista ya no aparece como fallida porque algunos de sus vídeos no estén disponibles."),
    "December 29, 2026": (
        "29 décembre 2026",
        "29 de diciembre de 2026"),
    "December 27, 2026": (
        "27 décembre 2026",
        "27 de diciembre de 2026"),
    "Save only the audio of a YouTube video, as M4A or MP3. Choose it under Format.": (
        "Enregistrez seulement l’audio d’une vidéo YouTube, en M4A ou en MP3. Choisissez-le sous « Format ».",
        "Guarda solo el audio de un vídeo de YouTube, en M4A o MP3. Elígelo en «Formato»."),
    "A failed download now says why in plain words.": (
        "Un téléchargement qui échoue indique maintenant pourquoi, en termes simples.",
        "Una descarga que falla ahora indica el motivo con palabras sencillas."),
    "Each failed download has its own Retry button.": (
        "Chaque téléchargement échoué a son propre bouton « Réessayer ».",
        "Cada descarga fallida tiene su propio botón «Reintentar»."),
    "The app is now in English, French and Spanish. Change the language in the menu above About.": (
        "L’application est maintenant en français, en anglais et en espagnol. Changez la langue dans le menu au-dessus de « À propos ».",
        "La aplicación ya está en español, inglés y francés. Cambia el idioma en el menú que está encima de «Acerca de»."),
    "Update from inside the app: press About, then Check for updates.": (
        "Mettez à jour depuis l’application : cliquez sur « À propos », puis sur « Rechercher des mises à jour ».",
        "Actualiza desde la aplicación: pulsa «Acerca de» y luego «Buscar actualizaciones»."),
    "The first version: YouTube videos up to 4K, songs from Spotify links, and a queue that remembers.": (
        "La première version : vidéos YouTube jusqu’en 4K, chansons de liens Spotify et file d’attente qui se souvient.",
        "La primera versión: vídeos de YouTube hasta en 4K, canciones de enlaces de Spotify y una cola que recuerda."),
}

# The words in the picture of the app window, as the app shows them
WINDOW = {
    "Log": ("Journal", "Registro"),
    "Updates": ("Mises à jour", "Actualizaciones"),
    "Check": ("Vérifier", "Buscar"),
    "English": ("Anglais", "Inglés"),   # subtitles
    "About": ("À propos", "Acerca de"),
    "Paste YouTube or Spotify links, one per line, or type a search": (
        "Collez des liens YouTube ou Spotify, un par ligne, ou tapez une recherche",
        "Pega enlaces de YouTube o Spotify, uno por línea, o escribe una búsqueda"),
    "Add": ("Ajouter", "Añadir"),
    "Max resolution": ("Résolution maximale", "Resolución máxima"),
    "Best available": ("La meilleure disponible", "La mejor disponible"),
    "Format": ("Format", "Formato"),
    "Subtitles": ("Sous-titres", "Subtítulos"),
    "Save to": ("Enregistrer dans", "Guardar en"),
    "Browse": ("Parcourir", "Examinar"),
    "Open": ("Ouvrir", "Abrir"),
    "Thumbnail and info": ("Miniature et informations", "Miniatura y datos"),
    "Skip sponsors": ("Sans les sponsors", "Sin patrocinios"),
    "Whole playlist": ("Playlist entière", "Lista completa"),
    "Sunset drive along the coast": ("Coucher de soleil sur la côte", "Atardecer por la costa"),
    "12:34 · about 326 MB · Open Roads": ("12:34 · environ 326 Mo · Routes ouvertes", "12:34 · aprox. 326 MB · Rutas abiertas"),
    "Building a cabin in the mountains": ("Construire un chalet en montagne", "Construir una cabaña en la montaña"),
    "18:44 · about 510 MB · Workshop Weekly": ("18:44 · environ 510 Mo · L’Atelier", "18:44 · aprox. 510 MB · El Taller"),
    "64%": ("64 %", "64 %"),
    "Night Drive": ("Route de nuit", "Ruta nocturna"),
    "10 songs · 40:50 · The Example Band": ("10 chansons · 40:50 · Le Groupe Exemple", "10 canciones · 40:50 · La Banda Ejemplo"),
    "Done": ("Terminé", "Listo"),
    "Waiting": ("En attente", "En espera"),
    "Clear queue": ("Vider la file", "Vaciar la cola"),
    "Downloading 2 of 3": ("Téléchargement 2 sur 3", "Descargando 2 de 3"),
    "Stop": ("Arrêter", "Detener"),
    "Start downloads": ("Lancer les téléchargements", "Iniciar descargas"),
}

# Text that is the same in every language
SAME = re.compile(r"[\d.p]+|Getteraid|M4A|MP3|MP4|Opus|FLAC|OGG|Bitcoin|Ethereum|bc1\w+|0x\w+|support@getteraid\.com|\.|YouTube|Spotify|yt-dlp|spotDL|C:\\Getteraid\\Download\\YouTube|EN|FR|ES|English|Français|Español")

# Parts of the code: titles, descriptions, labels for screen readers and the words on the Copy buttons
CODE = {
    "A free Windows app that saves YouTube videos in up to 4K, and songs from Spotify links as audio files.": (
        "Une application Windows gratuite qui enregistre les vidéos YouTube jusqu’en 4K et les chansons de liens Spotify en fichiers audio.",
        "Una aplicación gratuita de Windows que guarda vídeos de YouTube hasta en 4K y canciones de enlaces de Spotify como archivos de audio."),
    "The words “Save YouTube videos and Spotify songs to your PC” above the Getteraid window": (
        "Les mots « Save YouTube videos and Spotify songs to your PC » au-dessus de la fenêtre de Getteraid",
        "Las palabras «Save YouTube videos and Spotify songs to your PC» encima de la ventana de Getteraid"),
    '"url": "https://getteraid.com/"': ('"url": "https://getteraid.com/fr/"', '"url": "https://getteraid.com/es/"'),
    "<title>Getteraid – Free YouTube Video &amp; Music Downloader for Windows": (
        "<title>Getteraid – Téléchargeur gratuit de vidéos et musique YouTube pour Windows", "<title>Getteraid – Descargador gratis de vídeos y música de YouTube para Windows"),
    'og:title" content="Getteraid – Free YouTube Video &amp; Music Downloader for Windows"': (
        'og:title" content="Getteraid – Téléchargeur gratuit de vidéos et musique YouTube pour Windows"', 'og:title" content="Getteraid – Descargador gratis de vídeos y música de YouTube para Windows"'),
    "Getteraid is a Windows app that saves YouTube videos as MP4 and songs from Spotify links as M4A or MP3. Paste a link, pick the quality and press Start.": (
        "Getteraid est une application Windows qui enregistre les vidéos YouTube en MP4 et les chansons de liens Spotify en M4A ou MP3. Collez un lien, choisissez la qualité et lancez le téléchargement.",
        "Getteraid es una aplicación de Windows que guarda vídeos de YouTube en MP4 y canciones de enlaces de Spotify en M4A o MP3. Pega un enlace, elige la calidad e inicia la descarga."),
    "A Windows app that saves YouTube videos and songs from Spotify links to your PC.": (
        "Une application Windows qui enregistre sur votre PC les vidéos YouTube et les chansons de liens Spotify.",
        "Una aplicación de Windows que guarda en tu PC vídeos de YouTube y canciones de enlaces de Spotify."),
    'aria-label="Main"': ('aria-label="Menu principal"', 'aria-label="Menú principal"'),
    'aria-label="The Getteraid window with two videos and an album in its queue. One is downloading."': (
        'aria-label="La fenêtre de Getteraid avec deux vidéos et un album dans la file d’attente. Un téléchargement est en cours."',
        'aria-label="La ventana de Getteraid con dos vídeos y un álbum en la cola. Uno se está descargando."'),
    'aria-label="Song formats"': ('aria-label="Formats audio"', 'aria-label="Formatos de audio"'),
    'aria-label="Copy the Bitcoin address"': ('aria-label="Copier l’adresse Bitcoin"', 'aria-label="Copiar la dirección de Bitcoin"'),
    'aria-label="Copy the Ethereum address"': ('aria-label="Copier l’adresse Ethereum"', 'aria-label="Copiar la dirección de Ethereum"'),
    'alt="Bitcoin address QR code"': ('alt="Code QR de l’adresse Bitcoin"', 'alt="Código QR de la dirección de Bitcoin"'),
    'alt="Ethereum address QR code"': ('alt="Code QR de l’adresse Ethereum"', 'alt="Código QR de la dirección de Ethereum"'),
    '"✓ Copied" : "Copy"': ('"✓ Copié" : "Copier"', '"✓ Copiado" : "Copiar"'),
    "Bitcoin address copied.": ("Adresse Bitcoin copiée.", "Dirección de Bitcoin copiada."),
    "Ethereum address copied.": ("Adresse Ethereum copiée.", "Dirección de Ethereum copiada."),
    "Copy failed. Select the address and copy it manually.": (
        "Échec de la copie. Sélectionnez l’adresse et copiez-la manuellement.",
        "No se pudo copiar. Selecciona la dirección y cópiala manualmente."),
    'textContent = "Copy"': ('textContent = "Copier"', 'textContent = "Copiar"'),
    'i < now ? "Done" : i === now ? done + "%" : "Waiting"': (
        'i < now ? "Terminé" : i === now ? done + "\u00a0%" : "En attente"', 'i < now ? "Listo" : i === now ? done + "\u00a0%" : "En espera"'),
    '`Downloading ${now + 1} of ${rows.length}` : "All done"': (
        '`Téléchargement ${now + 1} sur ${rows.length}` : "Tout est terminé"', '`Descargando ${now + 1} de ${rows.length}` : "Todo listo"'),
    '<span class="pick" style="grid-column:1/-1">English': (
        '<span class="pick" style="grid-column:1/-1">Français', '<span class="pick" style="grid-column:1/-1">Español'),
    '<html lang="en">': ('<html lang="fr">', '<html lang="es">'),
    'rel="canonical" href="https://getteraid.com/"': ('rel="canonical" href="https://getteraid.com/fr/"', 'rel="canonical" href="https://getteraid.com/es/"'),
    'og:url" content="https://getteraid.com/"': ('og:url" content="https://getteraid.com/fr/"', 'og:url" content="https://getteraid.com/es/"'),
    '<summary aria-label="Language: English">EN<': ('<summary aria-label="Langue : français">FR<', '<summary aria-label="Idioma: español">ES<'),
    'href="./" lang="en" aria-current="page"': ('href="../" lang="en"', 'href="../" lang="en"'),
    'href="fr/" lang="fr"': ('href="./" lang="fr" aria-current="page"', 'href="../fr/" lang="fr"'),
    'href="es/" lang="es"': ('href="../es/" lang="es"', 'href="./" lang="es" aria-current="page"'),
    'url(inter.woff2)': ('url(../inter.woff2)',) * 2,
    'href="favicon.ico"': ('href="../favicon.ico"',) * 2,
    'href="Getteraid-Setup': ('href="../Getteraid-Setup',) * 2,
}


def translate(page, number):
    missing, used = [], set()

    def translated(part, texts):
        def text(match):
            words = match[1].strip()
            if words in texts:
                used.add(words)
                return match[0].replace(words, texts[words][number])
            if words and not SAME.fullmatch(words):
                missing.append(words)
            return match[0]
        return re.sub(r">([^<>]+)<", text, part)

    for english, others in CODE.items():
        if page.count(english) != 1:
            raise SystemExit(f"Expected once in index.html, found {page.count(english)} times: {english}")
        page = page.replace(english, others[number])
    start, script = page.index("<header>"), page.rindex("<script>")
    window, after = page.index('<div class="bar">'), page.index('<p class="small note">')
    page = (
        page[:start] + translated(page[start:window], TEXT) + translated(page[window:after], WINDOW)
        + translated(page[after:script], TEXT) + page[script:]
    )
    missing += [f"no longer on the page: {words}" for words in (TEXT.keys() | WINDOW.keys()) - used]
    if missing:
        raise SystemExit("Fix these in translate.py:\n  " + "\n  ".join(missing))
    return page


history = json.loads((HERE / "history.json").read_text(encoding="utf-8"))
manifest = json.loads((HERE / "latest.json").read_text(encoding="utf-8"))
if history[0]["version"] != manifest["version"]:
    raise SystemExit("The newest entry in history.json must match latest.json")


version = manifest["version"]
installer = manifest["file"]
if not re.fullmatch(r"\d+\.\d+\.\d+", version) or installer != f"Getteraid-Setup-v{version}.exe":
    raise SystemExit("Unexpected installer name or version")
if hashlib.sha256((HERE / installer).read_bytes()).hexdigest() != manifest["sha256"]:
    raise SystemExit("Installer checksum does not match latest.json")
for entry in history:
    date.fromisoformat(entry["iso"])
if len({item["version"] for item in history}) != len(history):
    raise SystemExit("Duplicate release version")


def software(page):
    def update(match):
        data = json.loads(match[1])
        data.update(softwareVersion=version, releaseNotes=data["url"]+"releases/",
                    datePublished=history[0]["iso"], downloadUrl="https://getteraid.com/"+installer)
        return '<script type="application/ld+json">\n' + json.dumps(data, ensure_ascii=False, indent=1) + '\n</script>'
    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', update, page, count=1, flags=re.S)


source = (HERE / "index.html").read_text(encoding="utf-8")
source = re.sub(r'(?<=id="get" href=")[^"]+', installer, source)
source = re.sub(r'(?<=<dt>Version</dt><dd>)[\d.]+', version, source)
source = software(source)
(HERE / "index.html").write_text(source, encoding="utf-8", newline="\n")
for number, language in enumerate(("fr", "es")):
    folder = HERE / language
    folder.mkdir(exist_ok=True)
    made = software(translate(source, number))
    # French puts a space that doesn't break before these marks
    if language == "fr":
        made = re.sub(r"(?<=[\w»]) (?=[?!:;»](?:[\s<\"]|\.|,))", "\u00a0", made[: made.rindex("<script>")]).replace("« ", "«\u00a0") + made[made.rindex("<script>"):]
    (folder / "index.html").write_text(made, encoding="utf-8", newline="\n")
    print(f"{language}/index.html is ready")

# Generate the release archive using the same navigation, typography and download handler.
def archive(page, language, number):
    def label(key):
        words = TEXT if key in TEXT else HISTORY
        text = key if language == "en" else words[key][number]
        if language == "fr":  # Spaces that don't break, as on the French homepage
            text = re.sub(r" (?=[?!:;»])", "\u00a0", text).replace("« ", "«\u00a0")
        return escape(text)

    home = "/" if language == "en" else f"/{language}/"
    title = label("Release notes")
    intro = label("What’s new in Getteraid for Windows.")
    seo_title, description = {
        "en": ("Getteraid Release Notes – Latest Updates & Version History",
               "Explore Getteraid updates, new features, bug fixes and improvements for the free YouTube video and music downloader for Windows."),
        "fr": ("Getteraid – Notes de version et historique des mises à jour",
               "Découvrez les nouveautés, les correctifs et les améliorations de Getteraid, le logiciel gratuit pour télécharger des vidéos YouTube et de la musique sous Windows."),
        "es": ("Getteraid – Notas de la versión e historial de actualizaciones",
               "Descubre las novedades, correcciones y mejoras de Getteraid, la aplicación gratuita para descargar vídeos de YouTube y música en Windows."),
    }[language]
    head = page[:page.index('<script type="application/ld+json">')]
    head = re.sub(r'<title>.*?</title>', f'<title>{escape(seo_title)}</title>', head)
    head = re.sub(r'og:title" content="[^"]+"', f'og:title" content="{escape(seo_title)}"', head)
    head = re.sub(r'description" content="[^"]+"', f'description" content="{escape(description)}"', head)
    head = re.sub(r'getteraid.com/((?:fr/|es/)?)"', r'getteraid.com/\1releases/"', head)
    head = re.sub(r'href="[^"]*favicon.ico"', 'href="/favicon.ico"', head)
    url = "https://getteraid.com" + home
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Getteraid", "item": url},
        {"@type": "ListItem", "position": 2, "name": title, "item": url+"releases/"},
    ]}
    head += '<script type="application/ld+json">\n' + json.dumps(crumbs, ensure_ascii=False, indent=1) + '\n</script>\n'
    shell = page[page.index("<style>"):page.index("<main")]
    shell = re.sub(r'url\([^)]*inter.woff2\)', 'url(/inter.woff2)', shell)
    shell = shell.replace('</head>', '<link rel="stylesheet" href="/releases/archive.css">\n</head>')
    shell = shell.replace('href="#', f'href="{home}#').replace('<use href="'+home+'#', '<use href="#')
    for code, path in (("en", "/"), ("fr", "/fr/"), ("es", "/es/")):
        shell = re.sub(f'href="[^"]+" lang="{code}"', f'href="{path}releases/" lang="{code}"', shell)

    download = re.search(r'<a class="btn main" id="get".*?</a>', page)[0]
    if manifest["file"] not in download:
        raise SystemExit("Download button does not match latest.json")
    download = re.sub(r'href="[^"]+\.exe"', f'href="/{manifest["file"]}"', download)
    blocks = [f'<main class="archive wrap" id="top"><p class="trail"><a href="{home}">Getteraid</a> / {title}</p><h1>{title}</h1><p class="lead">{intro}</p>']
    for i, entry in enumerate(history):
        version = "v" + entry["version"]
        date = label(entry["date"])
        stamp = f'<time datetime="{entry["iso"]}">{date}</time>'
        changes = "".join(f'<li><b>{label(kind)}</b><span>{label(note)}</span></li>'
                          for kind, note in entry["changes"])
        link = f'<a href="#{version}">{version}</a>'
        if i == 0:
            blocks.append(f'''<article id="{version}">
 <h2>{link} <small>{label("Latest")}</small></h2>{stamp}
 <ul>{changes}</ul>
 {download}
</article>''')
        else:
            blocks.append(f'''<details id="{version}">
 <summary><span>{version} {stamp}</span></summary>
 <ul>{changes}</ul>{link}
</details>''')
    footer = page[page.index("<footer>"):page.index(" // Copy buttons")]
    footer = footer.replace('href="#top"', f'href="{home}"').replace('href="releases/"', 'href="#top"')
    footer = footer.replace(' if (location.hash === "#notes") location.replace("releases/");', """
 function revealVersion() {
  const target = document.getElementById(location.hash.slice(1));
  if (target?.matches(".archive details")) target.open = true;
 }
 addEventListener("hashchange", revealVersion);
 revealVersion();
 """.rstrip())
    return head + shell + "\n".join(blocks) + "\n</main>\n" + footer + "}\n</script>\n</body>\n</html>\n"


for number, language in enumerate(("fr", "es", "en")):
    root = HERE if language == "en" else HERE / language
    folder = root / "releases"
    folder.mkdir(exist_ok=True)
    page = archive((root / "index.html").read_text(encoding="utf-8"), language, number)
    (folder / "index.html").write_text(page, encoding="utf-8", newline="\n")


# Keep unchanged URLs' dates even if the generator runs again on a later day.
def update_date(match):
    path = match[2] + "index.html"
    if not (HERE / ".git").exists():
        raise SystemExit("Run translate.py from a Git checkout for accurate sitemap dates")
    previous = subprocess.run(["git", "show", "HEAD:" + path], cwd=HERE, capture_output=True)
    unchanged = previous.returncode == 0 and previous.stdout.replace(b"\r\n", b"\n") == (HERE / path).read_bytes().replace(b"\r\n", b"\n")
    if match[3] and unchanged:
        return match[0]
    return match[1] + "\n  <lastmod>" + date.today().isoformat() + "</lastmod>"


sitemap = HERE / "sitemap.xml"
xml = re.sub(r"(<loc>https://getteraid\.com/([^<]*)</loc>)(\s*<lastmod>[^<]*</lastmod>)?",
             update_date, sitemap.read_text(encoding="utf-8"))
sitemap.write_text(xml, encoding="utf-8", newline="\n")
