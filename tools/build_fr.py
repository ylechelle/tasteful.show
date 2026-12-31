#!/usr/bin/env python3
"""Build the French pages (fr/*.html) from the English source pages.

Usage:  python3 tools/build_fr.py [site_dir]

The English pages are the source of truth. Edit them, then re-run this script.
Any visible English string with no French entry below is reported at the end,
so new copy never ships untranslated by accident.
"""
import re
import sys
from pathlib import Path

PAGES = ["index.html", "faq.html", "hardware.html", "partners.html"]
ASSETS = ["taste-mark.svg", "apple-touch-icon.png", "taste-icon-1024.png", "assets/stage-dither.png", "assets/hero.jpg", "assets/hero-portrait.jpg", "assets/yann.jpg", "assets/stage.css", "assets/stage.js"]

# Vocabulary: Show > Acts > Beats > Cues  ->  Show > Actes > Temps forts > Répliques
# Brand lines kept in English on purpose: "The Art of Story Telling, Enhanced" (spells TASTE)
# and the slide signature "Told with TASTE".

TEXT = {
    # ---------- shared ----------
    "How it works": "Comment ça marche",
    "Pricing": "Tarifs",
    "Hardware": "Matériel",
    "Get TASTE for Mac": "TASTE pour Mac",
    "hardware guide": "guide du matériel",
    "Hardware guide": "Guide du matériel",
    "Good": "Bien",
    "Best": "Idéal",
    "No.": "Non.",
    "No": "Non",
    # ---------- index ----------
    "TASTE is a Mac app for speakers. It listens as you talk and plays each moment of your story on cue: the image, the number, the line you want the room to remember. No clicker, no remote.":
        "TASTE est une app Mac pour les orateurs. Elle vous écoute et lance chaque moment de votre récit pile sur la réplique : l'image, le chiffre, la phrase que la salle doit retenir. Sans clicker, sans télécommande.",
    "Download on the Mac App Store": "Télécharger dans le Mac App Store",
    "Coming soon": "Bientôt",
    "See how a show comes together": "Voir comment se construit un show",
    "One story.": "Une histoire.",
    "Told live.": "Racontée en direct.",
    "Just the story.": "Juste l'histoire.",
    "Why TASTE": "Pourquoi TASTE",
    "On the free plan, every show opens and closes with a card the audience can scan to discover TASTE. The free plan publishes nothing about you or your show to the web. With Pro, the card points to your own link.":
        "Avec l'offre gratuite, chaque show s'ouvre et se ferme sur une carte que le public peut scanner pour découvrir TASTE. L'offre gratuite ne publie rien sur vous ni sur votre show. Avec Pro, la carte pointe vers votre propre lien.",
    "Voice cues and rehearsal are in both plans. The free plan stays on your Mac and puts nothing on the web. Pro takes your show beyond the room.":
        "Les répliques vocales et la répétition sont dans les deux offres. L'offre gratuite reste sur votre Mac et ne met rien en ligne. Pro emmène votre show au-delà de la salle.",
    "Nothing published online: your show stays on your Mac": "Rien n'est publié en ligne : votre show reste sur votre Mac",
    "Live, high-quality streaming of your show, with real-time translation": "Diffusion en direct de votre show en haute qualité, avec traduction en temps réel",
    "For coaches and moderators: dedicated tools and a marketplace": "Pour les coachs et les modérateurs : des outils dédiés et une place de marché",
    "No. The live show runs entirely on your Mac, and voice recognition is done locally. A connection is only needed if you prepare your script with a cloud AI, or, on Pro, to stream your show live.":
        "Non. Le show en direct tourne entièrement sur votre Mac, et la reconnaissance vocale se fait en local. Une connexion n'est utile que si vous préparez votre texte avec une IA dans le cloud ou, avec Pro, pour diffuser votre show en direct.",
    "The free plan never puts anything online. Live streaming with real-time translation, available with TASTE Pro, needs a connection.":
        "L'offre gratuite ne met jamais rien en ligne. La diffusion en direct avec traduction en temps réel, disponible avec TASTE Pro, demande une connexion.",
    "Pro will also bring dedicated tools for coaches and moderators, including a marketplace.":
        "Pro apportera aussi des outils dédiés aux coachs et aux modérateurs, avec une place de marché.",
    "Can I stream my show or translate it live?": "Puis-je diffuser mon show ou le traduire en direct ?",
    "Yes, with TASTE Pro: high-quality live streaming of your show, with real-time translation. The free plan stays entirely on your Mac and publishes nothing to the web.":
        "Oui, avec TASTE Pro : la diffusion en direct de votre show en haute qualité, avec traduction en temps réel. L'offre gratuite reste entièrement sur votre Mac et ne publie rien sur le web.",
    "Register for early access": "Inscrivez-vous en avant-première",
    "TASTE is coming to the Mac App Store. Register now to get it first.": "TASTE arrive sur le Mac App Store. Inscrivez-vous pour l'avoir en premier.",
    "Speech mode":
        "Mode discours",
    "Speech mode: your script as a teleprompter, to read along word for word":
        "Mode discours : votre texte en prompteur, à lire mot pour mot",
    "For the speeches you deliver word for word, with TASTE Pro. Your script appears as a teleprompter on your laptop, so you can read along while your beats play for the room.":
        "Pour les discours prononcés mot pour mot, avec TASTE Pro. Votre texte s'affiche en prompteur sur votre portable, pour le lire pendant que vos temps forts se jouent pour la salle.",
    "Can I read my speech word for word?":
        "Puis-je lire mon discours mot pour mot ?",
    "Soon, with TASTE Pro. Speech mode shows your script as a teleprompter on your laptop, so you can read along in front of it while your beats play for the room. Handy for formal speeches, where every word counts.":
        "Bientôt, avec TASTE Pro. Le mode discours affiche votre texte en prompteur sur votre portable : vous le lisez devant votre écran pendant que vos temps forts se jouent pour la salle. Idéal pour les discours officiels, où chaque mot compte.",
    # ---------- Dec 24: walkthrough, broadcast, scenes and visuals ----------
    "12 languages":
        "12 langues",
    ": high-quality sound, live captions and translation, and replays":
        " : un son de haute qualité, sous-titres et traduction en direct, et replays",
    "A small “Told with TASTE” mark on each visual":
        "Une discrète mention « Told with TASTE » sur chaque visuel",
    "After the show, its page becomes the replay: your scenes as chapters, and the full transcript to read along, copy, or play from any line.":
        "Après le show, sa page devient le replay : vos scènes en chapitres, et la transcription complète, à lire en écoutant, à copier, ou pour reprendre l'écoute à n'importe quelle phrase.",
    "Arabic":
        "Arabe",
    "Chinese":
        "Chinois",
    "Dutch":
        "Néerlandais",
    "English":
        "Anglais",
    "French":
        "Français",
    "German":
        "Allemand",
    "Italian":
        "Italien",
    "Japanese":
        "Japonais",
    "Korean":
        "Coréen",
    "Portuguese":
        "Portugais",
    "Russian":
        "Russe",
    "Spanish":
        "Espagnol",
    "Archive":
        "Archive",
    "Beyond the room":
        "Au-delà de la salle",
    "Bring your material: notes, a deck, a PDF. Set the duration, language and mood. Your storytelling coach proposes three story arcs that fit; pick one, and TASTE drafts the script. Or write every word yourself.":
        "Apportez votre matière : notes, présentation, PDF. Fixez la durée, la langue et le ton. Votre coach de storytelling propose trois arcs narratifs adaptés ; choisissez-en un, et TASTE rédige le texte. Ou écrivez chaque mot vous-même.",
    "Broadcast":
        "Diffusion",
    "Broadcast · TASTE Pro":
        "Diffusion · TASTE Pro",
    "Captions and translation":
        "Sous-titres et traduction",
    "Captions appear word by word as you speak, in the language spoken.":
        "Les sous-titres s'affichent mot à mot pendant que vous parlez, dans la langue parlée.",
    "Captured at 48 kHz from your stage microphone and streamed over WebRTC, in Opus at up to 48 kbps.":
        "Capté à 48 kHz sur votre micro de scène et diffusé en WebRTC, en Opus jusqu'à 48 kbit/s.",
    "Cue in: “it suddenly became clear”":
        "Réplique d'entrée : « l'évidence s'imposa »",
    "Cue out: “and that changed everything”":
        "Réplique de sortie : « et tout a changé »",
    "Draft scenes and visuals from your notes, mood and references. Use the AI built into your Mac, or bring your own API key. Same on every plan.":
        "Rédigez scènes et visuels à partir de vos notes, d'une ambiance et de références. Utilisez l'IA intégrée à votre Mac, ou votre propre clé d'API. Pareil dans toutes les offres.",
    "Every rehearsal gets a verdict: timing against your slot, tempo in words a minute, cues heard, and the detail scene by scene. Run it again until it says Great.":
        "Chaque filage reçoit un verdict : le timing par rapport à votre créneau, le tempo en mots par minute, les répliques entendues, et le détail scène par scène. Recommencez jusqu'à ce que tout soit au vert.",
    "Export a zip with the recording, the chapters, and the transcript as text and SRT subtitles, in the original language and every translation.":
        "Exportez un zip avec l'enregistrement, les chapitres, et la transcription en texte et en sous-titres SRT, dans la langue d'origine et dans chaque traduction.",
    "For captions and translation:":
        "Pour les sous-titres et la traduction :",
    "For the speeches you deliver word for word, with TASTE Pro. Your script appears as a teleprompter on your laptop, so you can read along while your visuals play for the room.":
        "Pour les discours prononcés mot pour mot, avec TASTE Pro. Votre texte s'affiche en prompteur sur votre portable, pour le lire pendant que vos visuels se jouent pour la salle.",
    "From first notes to Showtime":
        "Des premières notes au Showtime",
    "Hosted in Paris, private by design.":
        "Hébergé à Paris, confidentiel par conception.",
    "Keynotes, speeches, panels: everything in TASTE serves one goal, keeping your attention on the room.":
        "Keynotes, discours, tables rondes : tout, dans TASTE, sert un seul but, garder votre attention sur la salle.",
    "Keynotes, speeches, panels: you bring the story. TASTE helps you shape it, rehearse it and deliver it, then gets out of your way.":
        "Keynotes, discours, tables rondes : vous apportez l'histoire. TASTE vous aide à la construire, à la répéter et à la livrer, puis s'efface.",
    "Latency":
        "Latence",
    "Live":
        "En direct",
    "Live broadcast":
        "Diffusion en direct",
    "Available now":
        "Disponible",
    "Live transcription":
        "Transcription en direct",
    "Live translation":
        "Traduction en direct",
    "Made on your Mac in AAC at 128 kbps, 48 kHz, whatever the network does, and saved every few seconds as it goes.":
        "Réalisé sur votre Mac en AAC à 128 kbit/s, 48 kHz, quoi que fasse le réseau, et sauvegardé au fil de l'eau, toutes les quelques secondes.",
    "Nothing breaks. TASTE holds the current visual until you reach the next cue, and a single key press moves the show forward if you skip a section.":
        "Rien ne casse. TASTE garde le visuel en cours jusqu'à la réplique suivante, et une seule touche fait avancer le show si vous sautez un passage.",
    "On the free plan, the card points to TASTE and nothing about your show goes online. With Pro, it opens your show’s page, or your own link.":
        "Avec l'offre gratuite, la carte renvoie vers TASTE et rien de votre show n'est mis en ligne. Avec Pro, elle ouvre la page de votre show, ou votre propre lien.",
    "One checklist before you go on: scenes, opening cue, microphone, speech recognition, displays, rehearsal and timing. Arm the stage and say your first line. Everything runs on your Mac: no network, no AI service.":
        "Une seule liste de contrôle avant d'entrer en scène : scènes, réplique d'ouverture, micro, reconnaissance vocale, écrans, répétition et timing. Armez le plateau et dites votre première phrase. Tout tourne sur votre Mac : ni réseau, ni service d'IA.",
    "Panels: several speakers, each voice recognised and its visuals played on cue":
        "Tables rondes : plusieurs intervenants, chaque voix reconnue et ses visuels joués sur réplique",
    "Real time, like a call: listeners hear you as you speak, not a broadcast delay later.":
        "Temps réel, comme un appel : on vous entend pendant que vous parlez, sans le différé d'une diffusion classique.",
    "Recording":
        "Enregistrement",
    "Recording and replay":
        "Enregistrement et replay",
    "Rehearse: out loud, as often as you like":
        "Répétition : à voix haute, autant que vous voulez",
    "Run-throughs":
        "Filages",
    "Run-throughs: know where you stand":
        "Filages : savoir où vous en êtes",
    "Scene":
        "Scène",
    "Scene 3":
        "Scène 3",
    "Script":
        "Texte",
    "Script: acts, scenes and visuals":
        "Texte : actes, scènes et visuels",
    "Setup":
        "Préparation",
    "Setup: shape the story":
        "Préparation : construire l'histoire",
    "Showtime":
        "Showtime",
    "Showtime: walk on":
        "Showtime : entrez en scène",
    "Sound":
        "Son",
    "TASTE follows your voice in English and French at launch, with more to follow. Live captions and translation for your audience cover 12 languages.":
        "TASTE suit votre voix en anglais et en français au lancement, d'autres langues suivront. Les sous-titres et la traduction en direct pour votre public couvrent 12 langues.",
    "TASTE follows your voice, marks each cue as heard and shows what comes next, with a stage note for the moment. Keep the full script on screen, your cues only, or nothing at all.":
        "TASTE suit votre voix, coche chaque réplique entendue et montre la suivante, avec une note de mise en scène pour le moment. Gardez à l'écran le texte intégral, vos répliques seules, ou rien du tout.",
    "TASTE follows your words as you speak and brings each visual in on its cue. You can also tap a key to move on at any time.":
        "TASTE suit vos mots pendant que vous parlez et fait entrer chaque visuel sur sa réplique. Vous pouvez aussi avancer à tout moment d'une simple touche.",
    "TASTE is a Mac app for keynotes, speeches and panels. It listens as you talk and plays each moment of your story on cue: the image, the number, the line you want the room to remember. No clicker, no remote.":
        "TASTE est une app Mac pour les keynotes, les discours et les tables rondes. Elle vous écoute et lance chaque moment de votre récit pile sur la réplique : l'image, le chiffre, la phrase que la salle doit retenir. Sans clicker, sans télécommande.",
    "The discovery":
        "La découverte",
    "The live relay records nothing. Captions are processed in the EU and deleted after each show. Turn Replay off, or delete the show, and its replay and transcript go at once.":
        "Le relais du direct n'enregistre rien. Les sous-titres sont traités dans l'UE et supprimés après chaque show. Désactivez le replay, ou supprimez le show, et son replay comme sa transcription disparaissent aussitôt.",
    "The words that bring a visual on stage. A cue out, if you add one, clears it.":
        "Les mots qui font entrer un visuel. Une réplique de sortie, si vous en ajoutez une, le fait disparaître.",
    "Tough networks":
        "Réseaux difficiles",
    "Turn Broadcast on and your show gets its own page on tasteful.live. The code on your opening and closing cards takes the audience there: your live sound, captions in their own language, and the replay afterwards. Nothing to install, on any phone or laptop.":
        "Activez la diffusion et votre show a sa propre page sur tasteful.live. Le code de vos cartes d'ouverture et de clôture y mène le public : votre son en direct, des sous-titres dans sa langue, puis le replay. Rien à installer, sur n'importe quel téléphone ou ordinateur.",
    "Up to 3 languages per show, each sentence translated as soon as you finish it.":
        "Jusqu'à 3 langues par show, chaque phrase traduite dès que vous l'avez terminée.",
    "Up to 5,000 listeners per show, in any browser.":
        "Jusqu'à 5 000 auditeurs par show, dans n'importe quel navigateur.",
    "Visual":
        "Visuel",
    "Visuals fade, settle and hold like a film title. Pick a style for the whole show and every visual follows it.":
        "Les visuels apparaissent, se posent et tiennent comme un titre de film. Choisissez un style pour tout le show, et chaque visuel le suit.",
    "Voice cues for every visual":
        "Répliques vocales pour chaque visuel",
    "What the audience sees: an image, a number, a line, a clip. It replaces the slide.":
        "Ce que voit le public : une image, un chiffre, une phrase, un extrait. Il remplace la diapo.",
    "Where a venue blocks UDP, the stream falls back to TURN over TLS on port 443. If the sound still can’t get through, the page keeps following your scenes.":
        "Quand un lieu bloque l'UDP, le flux passe par TURN sur TLS, port 443. Si le son ne passe toujours pas, la page continue de suivre vos scènes.",
    "Where one idea plays out. It can hold no visual, one, or several.":
        "Là où se joue une idée. Elle peut contenir aucun visuel, un seul, ou plusieurs.",
    "Your talk in acts and scenes, timed to the second. Each visual sits beside the words that bring it on stage, its cue in, and if you like, the words that clear the stage, its cue out.":
        "Votre intervention en actes et en scènes, minutée à la seconde. Chaque visuel est placé à côté des mots qui le font entrer, sa réplique d'entrée, et si vous voulez, des mots qui le font sortir, sa réplique de sortie.",
    "Your whole talk, from its script to the closing card.":
        "Toute votre intervention, de son texte à la carte de clôture.",
    ". The free plan stays entirely on your Mac and publishes nothing to the web.":
        ". L'offre gratuite reste entièrement sur votre Mac et ne publie rien sur le web.",
    "AI can help you work on your script, your mood and your visuals. You stay in charge, and you can do without it entirely.":
        "L'IA peut vous aider à travailler votre texte, votre ambiance et vos visuels. Vous gardez la main, et vous pouvez totalement vous en passer.",
    "Absolutely. Full manual mode lets you write every scene, choose every visual and set every cue yourself, and it achieves great results. AI is there to speed up your preparation, never to replace your voice.":
        "Bien sûr. Le mode entièrement manuel vous laisse écrire chaque scène, choisir chaque visuel et fixer chaque réplique vous-même, avec d'excellents résultats. L'IA est là pour accélérer votre préparation, jamais pour remplacer votre voix.",
    "PowerPoint (.pptx), PDF and plain text. Your imported content becomes the raw material for your Show: you then decide what becomes a visual, and which words cue it in.":
        "PowerPoint (.pptx), PDF et texte brut. Le contenu importé devient la matière première de votre show : vous décidez ensuite ce qui devient un visuel, et quels mots le font entrer.",
    "Soon, with TASTE Pro. Speech mode shows your script as a teleprompter on your laptop, so you can read along in front of it while your visuals play for the room. Handy for formal speeches, where every word counts.":
        "Bientôt, avec TASTE Pro. Le mode discours affiche votre texte en prompteur sur votre portable : vous le lisez devant votre écran pendant que vos visuels se jouent pour la salle. Idéal pour les discours officiels, où chaque mot compte.",
    "Yes, with TASTE Pro: high-quality live sound, live captions and translation in 12 languages, and a replay afterwards. See the":
        "Oui, avec TASTE Pro : un son en direct de haute qualité, des sous-titres et la traduction en direct en 12 langues, et un replay ensuite. Voir les",
    "broadcast details":
        "détails de la diffusion",
    "Yes. Panels are a premium feature, included in TASTE Pro. TASTE recognises who is speaking and attributes each cue to the right person, so visuals land whoever says them.":
        "Oui. Les tables rondes sont une fonction premium, incluse dans TASTE Pro. TASTE reconnaît qui parle et attribue chaque réplique à la bonne personne : les visuels tombent juste, quel que soit l'intervenant.",
    "You don't start from a blank page. Import what you already have, then shape it into acts, scenes and visuals.":
        "Pas besoin de partir d'une page blanche. Importez ce que vous avez déjà, puis transformez-le en actes, scènes et visuels.",
    "Panels are a premium feature, included in TASTE Pro. TASTE recognises who is speaking and attributes each cue to the right person, so visuals land whoever says them.":
        "Les tables rondes sont une fonction premium, incluse dans TASTE Pro. TASTE reconnaît qui parle et attribue chaque réplique à la bonne personne : les visuels tombent juste, quel que soit l'intervenant.",
    "TASTE, step by step":
        "TASTE, étape par étape",
    "TASTE Setup: three story arcs proposed for a four-minute talk":
        "TASTE, Préparation : trois arcs narratifs proposés pour l'intervention",
    "TASTE Script: acts and scenes, with each visual beside its cue in and cue out":
        "TASTE, Texte : actes et scènes, chaque visuel à côté de ses répliques d'entrée et de sortie",
    "TASTE Rehearse: the script follows the voice, the visual on stage and the next cue":
        "TASTE, Répétition : le texte suit la voix, avec le visuel en scène et la réplique suivante",
    "TASTE Run-throughs: a rehearsal verdict with timing, tempo, cues heard and per-scene detail":
        "TASTE, Filages : le verdict d'une répétition, avec timing, tempo, répliques entendues et détail par scène",
    "TASTE Showtime: the checklist before the show, and the Arm the Stage button":
        "TASTE, Showtime : la liste de contrôle avant le show, et le bouton pour armer le plateau",
    "A wireless mic on your collar, your Mac backstage. You walk, you look at people, the show follows.":
        "Un micro sans fil au col, votre Mac en coulisses. Vous marchez, vous regardez les gens, le show suit.",
    "An image, a number, a line. Each fades in, settles and holds like a film title, then clears on its cue out.":
        "Une image, un chiffre, une phrase. Chacun apparaît, se pose et tient comme un titre de film, puis s'efface sur sa réplique de sortie.",
    "By design":
        "Par conception",
    "Cinematic visuals":
        "Des visuels de cinéma",
    "Dropouts":
        "Coupures",
    "Each scene change reaches listeners the moment it happens on stage, alongside the sound.":
        "Chaque changement de scène parvient aux auditeurs à l'instant où il se produit sur le plateau, avec le son.",
    "Everything on your Mac":
        "Tout sur votre Mac",
    "If your Mac loses the network, the room waits five minutes for it and TASTE reconnects by itself. The recording never stops.":
        "Si votre Mac perd le réseau, la salle virtuelle l'attend cinq minutes et TASTE se reconnecte tout seul. L'enregistrement ne s'arrête jamais.",
    "In":
        "Place à",
    "In sync":
        "Synchronisé",
    "Live sound, captions in 12 languages, translation and replays for everyone who couldn’t be there.":
        "Le son en direct, des sous-titres en 12 langues, la traduction et le replay pour tous ceux qui n'ont pas pu venir.",
    "On stage, speech recognition and cue tracking run on the Mac itself: no network, no AI service, nothing to fail.":
        "Sur scène, la reconnaissance vocale et le suivi des répliques tournent sur le Mac lui-même : ni réseau, ni service d'IA, rien qui puisse lâcher.",
    "On the free plan, the code on your cards points to TASTE and nothing about your show goes online. With Pro, it opens your show’s page, or your own link.":
        "Avec l'offre gratuite, le code de vos cartes renvoie vers TASTE et rien de votre show n'est mis en ligne. Avec Pro, il ouvre la page de votre show, ou votre propre lien.",
    "Out":
        "Fini",
    "Out with the deck. In with the story.":
        "Fini les diapos. Place au récit.",
    "Pro · Coming soon":
        "Pro · Bientôt",
    "Real time, like a call: one relay in Paris between your Mac and each listener, typically well under a second, never a broadcast delay.":
        "Temps réel, comme un appel : un seul relais, à Paris, entre votre Mac et chaque auditeur, généralement bien moins d'une seconde, jamais le différé d'une diffusion classique.",
    "Rehearsal with a verdict":
        "Des répétitions avec verdict",
    "Say it differently on the night: TASTE listens for the idea behind a cue, not the exact sentence.":
        "Dites-le autrement le jour J : TASTE écoute l'idée derrière la réplique, pas la phrase exacte.",
    "Slides were made for meetings, not for stories. They frame the speaker, the speech author and the audience inside a sequence of clicks. TASTE is designed the other way round: the people first, the technology backstage.":
        "Les diapos ont été faites pour les réunions, pas pour les récits. Elles enferment l'orateur, l'auteur du discours et le public dans une suite de clics. TASTE est conçu à l'inverse : les gens d'abord, la technologie en coulisses.",
    "Speech mode puts the script on a teleprompter, so the speaker reads the author’s words while the visuals play for the room.":
        "Le mode discours affiche le texte en prompteur : l'orateur lit les mots de l'auteur pendant que les visuels se jouent pour la salle.",
    "TASTE follows your voice word by word, marks each cue as heard and shows what comes next, with a stage note for the moment. Keep the full script on screen, your cues only, or nothing at all.":
        "TASTE suit votre voix mot à mot, coche chaque réplique entendue et montre la suivante, avec une note de mise en scène pour le moment. Gardez à l'écran le texte intégral, vos répliques seules, ou rien du tout.",
    "TASTE follows your words and brings each visual in on its cue. A key press is there if you ever need it.":
        "TASTE suit vos mots et fait entrer chaque visuel sur sa réplique. Une touche reste là, au cas où.",
    "The story":
        "Le récit",
    "The whole stage":
        "Tout le plateau",
    "Timing against your slot, tempo in words a minute, cues heard, scene by scene. Free, as often as you like.":
        "Le timing par rapport à votre créneau, le tempo en mots par minute, les répliques entendues, scène par scène. Gratuit, autant de fois que vous voulez.",
    "Up to 3 languages per show, each sentence translated as soon as you pause.":
        "Jusqu'à 3 langues par show, chaque phrase traduite dès que vous marquez une pause.",
    "Words, delivered as written":
        "Les mots, tels qu'ils ont été écrits",
    "You write acts and scenes, alone or with your AI storytelling coach. Visuals serve the story, not the other way round.":
        "Vous écrivez actes et scènes, seul ou avec votre coach de storytelling IA. Les visuels servent le récit, pas l'inverse.",
    "Your voice":
        "Votre voix",
    "a cloud between you and the room":
        "un cloud entre vous et la salle",
    "bullet points on a wall":
        "les puces projetées au mur",
    "guessing whether you are ready":
        "deviner si vous êtes prêt",
    "languages for live captions and translation":
        "langues pour les sous-titres et la traduction en direct",
    "listeners per show, in any browser":
        "auditeurs par show, dans n'importe quel navigateur",
    "memorising slide 14":
        "apprendre la diapo 14 par cœur",
    "the clicker in your hand":
        "le clicker à la main",
    "the deck that decides the order":
        "la présentation qui impose l'ordre",
    "the laptop at the lectern":
        "le portable au pupitre",
    "the room as the limit":
        "la salle pour seule limite",
    "the speech author’s text, lost in a deck":
        "le texte de l'auteur, perdu dans les diapos",
    "typically, from your voice to their ears":
        "en général, de votre voix à leurs oreilles",
    "5,000":
        "5 000",
    "AI for Setup: your own Mistral, OpenAI or Anthropic key, or the AI built into macOS":
        "L'IA pour la préparation : votre propre clé Mistral, OpenAI ou Anthropic, ou l'IA intégrée à macOS",
    "Bring your material: notes, a deck, a PDF. Set the duration, language and mood. Your storytelling coach, powered by your own Mistral, OpenAI or Anthropic key or by the AI built into macOS, proposes three story arcs that fit; pick one, and TASTE drafts the script. Or write every word yourself.":
        "Apportez votre matière : notes, présentation, PDF. Fixez la durée, la langue et le ton. Votre coach de storytelling, animé par votre propre clé Mistral, OpenAI ou Anthropic, ou par l'IA intégrée à macOS, propose trois arcs narratifs adaptés ; choisissez-en un, et TASTE rédige le texte. Ou écrivez chaque mot vous-même.",
    "During Setup, the AI you choose reads your material, proposes story arcs and drafts the script: Mistral, OpenAI or Anthropic with your own API key, or the AI built into macOS, free and offline but lighter. On stage, no AI service is used.":
        "Pendant la préparation, l'IA de votre choix lit votre matière, propose des arcs narratifs et rédige le texte : Mistral, OpenAI ou Anthropic avec votre propre clé d'API, ou l'IA intégrée à macOS, gratuite et hors ligne mais plus légère. Sur scène, aucun service d'IA n'est utilisé.",
    "More about AI":
        "En savoir plus sur l'IA",
    "Which AI helps me prepare?":
        "Quelle IA m'aide à préparer ?",
    "You write acts and scenes, alone or with an AI coach: Mistral, OpenAI or Anthropic with your own key, or the AI built into macOS. Visuals serve the story, not the other way round.":
        "Vous écrivez actes et scènes, seul ou avec un coach IA : Mistral, OpenAI ou Anthropic avec votre propre clé, ou l'IA intégrée à macOS. Les visuels servent le récit, pas l'inverse.",
    ", the language model built into macOS. It is free, private and works offline: nothing leaves your Mac. It is also the fallback whenever no key is set, so Setup always works.":
        ", le modèle de langage intégré à macOS. Gratuit, confidentiel et hors ligne : rien ne quitte votre Mac. C'est aussi la solution de repli quand aucune clé n'est configurée, si bien que la préparation fonctionne toujours.",
    ", where each provider has a link to the page that issues keys. Pick a default for all your shows, switch to another for a given show, and choose the model: TASTE suggests a few, and you can type any model ID.":
        ", où chaque fournisseur a un lien vers la page qui délivre les clés. Choisissez une IA par défaut pour tous vos shows, passez à une autre pour un show donné, et choisissez le modèle : TASTE en suggère quelques-uns, et vous pouvez saisir n'importe quel identifiant de modèle.",
    ". Google Gemini works too.":
        ". Google Gemini fonctionne aussi.",
    "A little, mostly in what they can read. Anthropic, OpenAI and Gemini read your PDFs as documents, charts and layout included, and look at your images. Mistral works from the text: PDFs as their extracted text, images through their captions.":
        "Un peu, surtout dans ce qu'ils savent lire. Anthropic, OpenAI et Gemini lisent vos PDF comme des documents, graphiques et mise en page compris, et regardent vos images. Mistral travaille à partir du texte : les PDF par leur texte extrait, les images par leurs légendes.",
    "Add your key in":
        "Ajoutez votre clé dans",
    "Anthropic (Claude)":
        "Anthropic (Claude)",
    "Apple Intelligence":
        "Apple Intelligence",
    "Coach chat:":
        "Discussion avec le coach :",
    "Digest and library:":
        "Synthèse et bibliothèque :",
    "Does it matter which provider I choose?":
        "Le choix du fournisseur change-t-il quelque chose ?",
    "Draft the script:":
        "Rédaction du texte :",
    "During Setup, AI helps you turn your material into a story, a script and its visuals. Bring your own key from Mistral, OpenAI or Anthropic, use the AI built into macOS, or do without it entirely. You stay in charge.":
        "Pendant la préparation, l'IA vous aide à transformer votre matière en récit, en texte et en visuels. Apportez votre propre clé Mistral, OpenAI ou Anthropic, utilisez l'IA intégrée à macOS, ou passez-vous-en complètement. Vous gardez la main.",
    "It needs a Mac that supports Apple Intelligence, with Apple Intelligence turned on in System Settings. Right after you turn it on, the model may still be downloading for a while.":
        "Il faut un Mac compatible avec Apple Intelligence, et Apple Intelligence activé dans les Réglages Système. Juste après l'activation, le modèle peut encore être en cours de téléchargement pendant un moment.",
    "It works through the Setup steps with you:":
        "Elle avance avec vous dans les étapes de la préparation :",
    "Its depth is limited. The model has a small context, so TASTE sends it about 5,000 characters of your sources at a time and asks it for shorter answers. Expect simpler story arcs and lighter drafts, and plan to edit more. For a big keynote built from long documents, a cloud provider does far more.":
        "Sa profondeur est limitée. Le modèle a un petit contexte : TASTE lui envoie environ 5 000 caractères de vos sources à la fois et lui demande des réponses plus courtes. Attendez-vous à des arcs plus simples et à des brouillons plus légers, et prévoyez de retoucher davantage. Pour une grande keynote construite à partir de longs documents, un fournisseur dans le cloud va bien plus loin.",
    "Mistral AI":
        "Mistral AI",
    "No key yet? TASTE uses the AI built into macOS instead (see below).":
        "Pas encore de clé ? TASTE utilise alors l'IA intégrée à macOS (voir plus bas).",
    "On stage, no AI service is used at all: Showtime runs entirely on your Mac.":
        "Sur scène, aucun service d'IA n'est utilisé : le Showtime tourne entièrement sur votre Mac.",
    "Only if you use a cloud AI. Working on your script with Mistral, OpenAI, Anthropic or Gemini goes through their API, so your Mac needs to be online during preparation.":
        "Seulement si vous utilisez une IA dans le cloud. Travailler votre texte avec Mistral, OpenAI, Anthropic ou Gemini passe par leur API : votre Mac doit donc être en ligne pendant la préparation.",
    "OpenAI":
        "OpenAI",
    "Settings › AI":
        "Réglages › IA",
    "Story arc:":
        "Arc narratif :",
    "TASTE can use":
        "TASTE peut utiliser",
    "The service you trust, with your own API key:":
        "Le service en qui vous avez confiance, avec votre propre clé d'API :",
    "They also take different amounts of material at once: up to about 600,000 characters of sources for Anthropic and Gemini, 400,000 for OpenAI and 200,000 for Mistral. That is plenty for most talks.":
        "Ils acceptent aussi plus ou moins de matière à la fois : jusqu'à environ 600 000 caractères de sources pour Anthropic et Gemini, 400 000 pour OpenAI et 200 000 pour Mistral. C'est largement assez pour la plupart des interventions.",
    "What about the AI built into macOS?":
        "Et l'IA intégrée à macOS ?",
    "What does an API key cost, and where is it kept?":
        "Combien coûte une clé d'API, et où est-elle conservée ?",
    "What does the AI do during Setup?":
        "Que fait l'IA pendant la préparation ?",
    "With Gemini, use a key from a Google project with billing turned on: on Google's free tier, what you send may be used to improve Google's products.":
        "Avec Gemini, utilisez une clé issue d'un projet Google avec la facturation activée : avec l'offre gratuite de Google, ce que vous envoyez peut servir à améliorer ses produits.",
    "With the AI built into macOS, your text stays on your Mac. With Mistral, OpenAI, Anthropic or Gemini, what you send is processed by that provider, under your own account and its terms. In manual mode, nothing leaves your Mac for AI purposes.":
        "Avec l'IA intégrée à macOS, votre texte reste sur votre Mac. Avec Mistral, OpenAI, Anthropic ou Gemini, ce que vous envoyez est traité par ce fournisseur, sous votre propre compte et selon ses conditions. En mode manuel, rien ne quitte votre Mac à des fins d'IA.",
    "Writing in full manual mode, or with the AI built into macOS, works offline. And whichever way you prepare, the":
        "En mode entièrement manuel, ou avec l'IA intégrée à macOS, tout fonctionne hors ligne. Et quelle que soit votre façon de préparer, le",
    "You pay the provider directly, at its own rates, for what you use while preparing. TASTE adds nothing on top, and it is the same on the free plan and on Pro.":
        "Vous payez directement le fournisseur, à ses propres tarifs, pour ce que vous utilisez pendant la préparation. TASTE n'ajoute rien, et c'est pareil avec l'offre gratuite et avec Pro.",
    "Your keys are stored in your Mac's Keychain, never in your show files, so a show you send to someone doesn't carry your key.":
        "Vos clés sont conservées dans le trousseau de votre Mac, jamais dans vos fichiers de show : un show que vous envoyez à quelqu'un n'emporte pas votre clé.",
    "ask for a stronger opening, a shorter act or a sharper line, at any point.":
        "demandez une ouverture plus forte, un acte plus court ou une phrase plus percutante, à tout moment.",
    "it reads your sources (notes, decks, PDFs, images) and builds a digest of what matters and a library of material for your visuals.":
        "elle lit vos sources (notes, présentations, PDF, images), en tire une synthèse de l'essentiel et une bibliothèque de matière pour vos visuels.",
    "it writes the script in acts and scenes, with the visuals and their cues. You edit every word.":
        "elle rédige le texte en actes et en scènes, avec les visuels et leurs répliques. Vous retouchez chaque mot.",
    "your storytelling coach proposes three structures that fit your material, mood and duration, with an opening hook and a closing line. You pick one.":
        "votre coach de storytelling propose trois structures adaptées à votre matière, à votre ton et à votre durée, avec une accroche d'ouverture et une phrase de fin. Vous en choisissez une.",
    "A small “Told with TASTE” mark and QR code in a corner of the screen during the show":
        "Une discrète mention « Told with TASTE » et un QR code dans un coin de l'écran pendant le show",
    "No TASTE branding: with Broadcast on, the QR code on stage opens your show’s page":
        "Sans la marque TASTE : avec la diffusion activée, le QR code à l'écran ouvre la page de votre show",
    "On the free plan, the QR code on stage points to TASTE and nothing about your show goes online. With Pro and Broadcast on, it opens your show’s page.":
        "Avec l'offre gratuite, le QR code à l'écran renvoie vers TASTE et rien de votre show n'est mis en ligne. Avec Pro et la diffusion activée, il ouvre la page de votre show.",
    "Partners":
        "Partenaires",
    "Producing a conference or a corporate event? A plan for organisers and agencies is on the way. Coach, moderator or speaker bureau? See":
        "Vous organisez une conférence ou un événement d'entreprise ? Une offre pour les organisateurs et les agences est en préparation. Coach, modérateur ou agence de conférenciers ? Voir",
    "Speech mode and the prompter: your script on your own screen, to read word for word or glance at":
        "Mode discours et prompteur : votre texte sur votre propre écran, à lire mot pour mot ou d'un coup d'œil",
    "Turn Broadcast on and your show gets its own page on tasteful.live. The QR code on stage takes the audience there: your live sound, captions in their own language, and the replay afterwards. Nothing to install, on any phone or laptop.":
        "Activez la diffusion et votre show a sa propre page sur tasteful.live. Le QR code à l'écran y mène le public : votre son en direct, des sous-titres dans sa langue, puis le replay. Rien à installer, sur n'importe quel téléphone ou ordinateur.",
    "Your whole talk, from its first line to its last.":
        "Toute votre intervention, de la première phrase à la dernière.",
    "hello@tasteful.show":
        "hello@tasteful.show",
    ". The hardware guide also answers most setup questions.":
        ". Le guide du matériel répond aussi à la plupart des questions d'installation.",
    "Write to us at":
        "Écrivez-nous à",
    "Yes, with TASTE Pro. Speech mode shows your script as a teleprompter on your laptop, so you can read along in front of it while your visuals play for the room. Handy for formal speeches, where every word counts. The prompter also works on its own, for any talk.":
        "Oui, avec TASTE Pro. Le mode discours affiche votre texte en prompteur sur votre portable : vous le lisez devant votre écran pendant que vos visuels se jouent pour la salle. Idéal pour les discours officiels, où chaque mot compte. Le prompteur fonctionne aussi seul, pour n'importe quelle intervention.",
    "TASTE for speakers, coaches, moderators and speaker bureaux":
        "TASTE pour les conférenciers, les coachs, les modérateurs et les agences de conférenciers",
    "What TASTE does for professional speakers, speaking coaches, moderators and speaker bureaux, and the TASTE directory, coming soon. Write to hello@tasteful.show.":
        "Ce que TASTE apporte aux conférenciers professionnels, aux coachs de prise de parole, aux modérateurs et aux agences de conférenciers, et l'annuaire TASTE, bientôt. Écrivez à hello@tasteful.show.",
    "Better stories, together.":
        "De meilleurs récits, ensemble.",
    "Behind every great talk there are other people: a coach who shapes it, a moderator who holds a panel together, a bureau that finds the stage. Here is what TASTE does for each of you.":
        "Derrière chaque grande intervention, il y a d'autres personnes : un coach qui la façonne, un modérateur qui tient la table ronde, une agence qui trouve la scène. Voici ce que TASTE apporte à chacun de vous.",
    "Speakers":
        "Conférenciers",
    "Coaches":
        "Coachs",
    "Moderators":
        "Modérateurs",
    "Speaker bureaux":
        "Agences de conférenciers",
    "The directory":
        "L'annuaire",
    "Professional speakers":
        "Conférenciers professionnels",
    "Your stage, without the deck":
        "Votre scène, sans les diapos",
    "You give the same talk in many rooms, sometimes a speech word for word. TASTE keeps your eyes on the audience, and Pro takes your talk beyond the room.":
        "Vous donnez la même intervention dans de nombreuses salles, parfois un discours mot pour mot. TASTE garde vos yeux sur le public, et Pro emmène votre intervention au-delà de la salle.",
    "Speech mode and the prompter":
        "Mode discours et prompteur",
    "Your script on your own screen, to read word for word or glance at, while your visuals play for the room.":
        "Votre texte sur votre propre écran, à lire mot pour mot ou d'un coup d'œil, pendant que vos visuels se jouent pour la salle.",
    "Broadcast and replays":
        "Diffusion et replays",
    "Each talk gets its own page: live sound, captions translated into up to 3 of 12 languages, and a replay with chapters afterwards.":
        "Chaque intervention a sa propre page : le son en direct, des sous-titres traduits dans jusqu'à 3 langues parmi 12, et un replay chapitré ensuite.",
    "Rehearsal with a verdict":
        "Des répétitions avec verdict",
    "Timing against your slot, tempo, cues heard, scene by scene. Run it again until it holds.":
        "Le timing par rapport à votre créneau, le tempo, les répliques entendues, scène par scène. Recommencez jusqu'à ce que tout tienne.",
    "Your brand on stage":
        "Votre marque à l'écran",
    "No TASTE mark on screen, and your own backgrounds.":
        "Pas de marque TASTE à l'écran, et vos propres fonds.",
    "Design partners":
        "Partenaires de conception",
    "We are inviting experienced speakers into the beta to shape what comes next. Every feature is open while TASTE is in beta.":
        "Nous invitons des conférenciers expérimentés dans la bêta pour façonner la suite. Toutes les fonctions sont ouvertes tant que TASTE est en bêta.",
    "Join as a speaker":
        "Rejoindre en tant que conférencier",
    "Speaking coaches":
        "Coachs de prise de parole",
    "Coach the story, not the slides":
        "Coachez le récit, pas les diapos",
    "TASTE gives you and your clients the same view of a talk: acts, scenes, cues and an honest verdict after every run-through. Soon, speakers will find you right inside the app.":
        "TASTE vous donne, à vous et à vos clients, la même vue d'une intervention : actes, scènes, répliques et un verdict honnête après chaque filage. Bientôt, les conférenciers vous trouveront directement dans l'app.",
    "A shared script":
        "Un texte partagé",
    "Acts and scenes, each visual tied to the words that bring it on. Work on the story itself, line by line.":
        "Actes et scènes, chaque visuel lié aux mots qui le font entrer. Travaillez le récit lui-même, ligne à ligne.",
    "Run-throughs to compare":
        "Des filages à comparer",
    "Each rehearsal comes back with its timing, tempo and cues heard, so progress is visible from one session to the next.":
        "Chaque répétition revient avec son timing, son tempo et les répliques entendues : les progrès se voient d'une séance à l'autre.",
    "Listed in the TASTE directory":
        "Référencé dans l'annuaire TASTE",
    "Speakers preparing a talk see coaches near them, in their language, in Setup.":
        "Les conférenciers qui préparent une intervention voient les coachs proches d'eux, dans leur langue, pendant la préparation.",
    "Apply as a coach":
        "Candidater en tant que coach",
    "A panel that flows":
        "Une table ronde qui coule de source",
    "TASTE recognises each voice on a panel, so every speaker brings on their own visuals and you keep the conversation moving.":
        "TASTE reconnaît chaque voix d'une table ronde : chaque intervenant fait entrer ses propres visuels, et vous gardez la conversation en mouvement.",
    "Panels":
        "Tables rondes",
    "Several speakers in one show, each voice recognised and each visual played on its owner’s cue.":
        "Plusieurs intervenants dans un même show, chaque voix reconnue et chaque visuel joué sur la réplique de son auteur.",
    "I am the moderator":
        "Je suis le modérateur",
    "On a panel show, one tick tells TASTE you lead it, and it stops suggesting moderators to you.":
        "Sur un show en table ronde, une case cochée indique à TASTE que vous l'animez, et il cesse de vous suggérer des modérateurs.",
    "Found for panels":
        "Trouvé pour les tables rondes",
    "Speakers preparing a panel see moderators near the venue, in the panel’s language, in Setup.":
        "Ceux qui préparent une table ronde voient les modérateurs proches du lieu, dans la langue de la table ronde, pendant la préparation.",
    "Apply as a moderator":
        "Candidater en tant que modérateur",
    "Give your speakers an edge":
        "Donnez une longueur d'avance à vos conférenciers",
    "Your speakers deliver talks that hold a room without a clicker, and your clients get more than a talk: a live page, translated captions and a replay.":
        "Vos conférenciers donnent des interventions qui tiennent une salle sans clicker, et vos clients obtiennent plus qu'une intervention : une page en direct, des sous-titres traduits et un replay.",
    "For your whole roster":
        "Pour tous vos conférenciers",
    "Bring TASTE to the speakers you represent, and set it up with them from their first show.":
        "Apportez TASTE aux conférenciers que vous représentez, et installez-le avec eux dès leur premier show.",
    "More for event clients":
        "Plus pour vos clients événementiels",
    "Broadcast pages, captions in 12 languages and replays to share with attendees after the event.":
        "Des pages de diffusion, des sous-titres en 12 langues et des replays à partager avec les participants après l'événement.",
    "Listed for talks and panels":
        "Référencé pour les interventions et les tables rondes",
    "Bureaux appear in Setup beside coaches for talks, and beside moderators for panels.":
        "Les agences apparaissent pendant la préparation à côté des coachs pour les interventions, et des modérateurs pour les tables rondes.",
    "Partnerships":
        "Partenariats",
    "We are opening partnerships with speaker bureaux. Terms are set together, case by case.":
        "Nous ouvrons des partenariats avec les agences de conférenciers. Les conditions se fixent ensemble, au cas par cas.",
    "Talk to us":
        "Parlons-en",
    "Coming soon":
        "Bientôt",
    "The TASTE directory":
        "L'annuaire TASTE",
    "A speaker preparing a show in TASTE will be able to find a real person to help, near them and in their language, at the moment they need one: during Setup.":
        "Un conférencier qui prépare un show dans TASTE pourra trouver une vraie personne pour l'aider, près de chez lui et dans sa langue, au moment où il en a besoin : pendant la préparation.",
    "Declare yourself":
        "Déclarez-vous",
    "In the app: coach, moderator, speaker bureau, or several. Your name, picture, links, city, country and working languages.":
        "Dans l'app : coach, modérateur, agence de conférenciers, ou plusieurs à la fois. Votre nom, votre photo, vos liens, votre ville, votre pays et vos langues de travail.",
    "Pitch in two languages":
        "Un pitch en deux langues",
    "A short pitch in English and in French, the languages TASTE speaks today.":
        "Un court pitch en anglais et en français, les langues que TASTE parle aujourd'hui.",
    "Confirm your email":
        "Confirmez votre e-mail",
    "You are listed once your address is confirmed. A switch takes you off the list, and back on, without losing anything.":
        "Vous êtes référencé dès que votre adresse est confirmée. Un interrupteur vous retire de la liste, et vous y remet, sans rien perdre.",
    "Get found":
        "Soyez trouvé",
    "Speakers see the nearest people first, among those who work in the show’s language.":
        "Les conférenciers voient d'abord les personnes les plus proches, parmi celles qui travaillent dans la langue du show.",
    "The speaker is preparing":
        "Le conférencier prépare",
    "TASTE suggests":
        "TASTE suggère",
    "A talk or a speech":
        "Une intervention ou un discours",
    "Coaches and speaker bureaux":
        "Des coachs et des agences de conférenciers",
    "A panel":
        "Une table ronde",
    "Moderators and speaker bureaux":
        "Des modérateurs et des agences de conférenciers",
    "Let’s talk.":
        "Parlons-en.",
    "Terms for coaches, moderators and speaker bureaux are being set with our first partners. Tell us who you are and what you need.":
        "Les conditions pour les coachs, les modérateurs et les agences de conférenciers se fixent avec nos premiers partenaires. Dites-nous qui vous êtes et ce dont vous avez besoin.",
    "Classic":
        "Classique",
    "Classic controls":
        "Commandes du mode Classique",
    "Classic · In every plan":
        "Classique · Dans toutes les offres",
    "Your slides, as they are":
        "Vos diapos, telles quelles",
    "Already have a deck? Drop its PDF on TASTE and present it the classic way, with a clicker or a click: every page in order, exactly as you made it. Nothing listens for cues, and nothing is added on screen, not even the TASTE mark. Start with the deck you have, and switch to voice when you are ready.":
        "Vous avez déjà vos diapos ? Déposez leur PDF sur TASTE et présentez-les à l'ancienne, avec un clicker ou un clic : chaque page dans l'ordre, telle que vous l'avez faite. Rien n'écoute vos répliques, et rien n'est ajouté à l'écran, pas même la marque TASTE. Commencez avec les diapos que vous avez, passez à la voix quand vous êtes prêt.",
    "Page Down":
        "Pg Suiv",
    "Page Up":
        "Pg Préc",
    "Next slide":
        "Diapo suivante",
    "Previous slide":
        "Diapo précédente",
    "Black screen":
        "Écran noir",
    "Click":
        "Clic",
    "On the audience’s screen: next slide":
        "Sur l'écran du public : diapo suivante",
    "Free, for as many shows as you like":
        "Gratuit, pour autant de shows que vous voulez",
    "Any PDF, page by page, with a plain cut":
        "N'importe quel PDF, page après page, en coupe franche",
    "Sharp on a 4K screen: each slide is drawn from the PDF at the screen’s own size":
        "Net sur un écran 4K : chaque diapo est dessinée depuis le PDF, à la taille de l'écran",
    "A presenter view: this slide, the next one, your notes at the size you like, and the clock":
        "Une vue présentateur : la diapo en cours, la suivante, vos notes à la taille que vous voulez, et l'horloge",
    "Your speaker notes, from the PowerPoint file if you add it beside the PDF":
        "Vos notes d'orateur, tirées du fichier PowerPoint si vous l'ajoutez à côté du PDF",
    "Rehearse with the time per slide, and a verdict on your timing":
        "Des répétitions avec le temps par diapo, et un verdict sur votre timing",
    "A shorter Setup, and no microphone needed: nothing listens":
        "Une préparation plus courte, et pas besoin de micro : rien n'écoute",
    "Voice when you are ready: one switch in Setup, and your voice brings on each slide, without importing the deck again":
        "La voix quand vous êtes prêt : un interrupteur dans la préparation, et votre voix fait venir chaque diapo, sans réimporter le fichier",
    "Classic with Pro":
        "Classique avec Pro",
    "Every Broadcast feature, for a simple PDF":
        "Toute la diffusion, pour un simple PDF",
    "Your show’s own page on tasteful.live, with your live sound for up to 5,000 listeners":
        "La page de votre show sur tasteful.live, avec votre son en direct pour jusqu'à 5 000 auditeurs",
    "Live captions, translated into up to 3 of 12 languages":
        "Des sous-titres en direct, traduits dans jusqu'à 3 langues parmi 12",
    "A replay with each slide as a chapter, and the full transcript":
        "Un replay où chaque diapo est un chapitre, avec la transcription complète",
    "An archive with the recording and SRT subtitles in every language":
        "Une archive avec l'enregistrement et les sous-titres SRT dans chaque langue",
    "Your show’s QR code in a corner, if you choose to put it there":
        "Le QR code de votre show dans un coin, si vous choisissez de l'y mettre",
    "Your slides stay in the room: listeners follow your voice, the captions and each slide’s title.":
        "Vos diapos restent dans la salle : les auditeurs suivent votre voix, les sous-titres et le titre de chaque diapo.",
    "Broadcast in detail":
        "La diffusion en détail",
    ": any PDF as it is, with a clicker, and no TASTE mark":
        " : n'importe quel PDF tel quel, avec un clicker, et sans marque TASTE",
    ": high-quality sound, live captions and translation, and replays, for voice shows and Classic alike":
        " : son de haute qualité, sous-titres et traduction en direct, et replays, pour les shows à la voix comme en Classique",
    ", then import the exported file into TASTE. To present it in Classic, export to PDF.":
        ", puis importez le fichier exporté dans TASTE. Pour le présenter en Classique, exportez en PDF.",
    "Can I present my slides as they are, with a clicker?":
        "Puis-je présenter mes diapos telles quelles, avec un clicker ?",
    "Yes, with Classic, in every plan. Drop a PDF on TASTE, or choose":
        "Oui, avec le mode Classique, dans toutes les offres. Déposez un PDF sur TASTE, ou choisissez",
    "Open":
        "Ouvrir",
    ", then present it page by page with a clicker, the arrow keys or a click on the audience’s screen. TASTE doesn’t listen for cues and adds nothing on screen, not even its own mark. You get a presenter view with the next slide, your notes and the clock, and rehearsals timed slide by slide.":
        ", puis présentez-le page après page avec un clicker, les flèches du clavier ou un clic sur l'écran du public. TASTE n'écoute pas vos répliques et n'ajoute rien à l'écran, pas même sa propre marque. Vous avez une vue présentateur avec la diapo suivante, vos notes et l'horloge, et des répétitions chronométrées diapo par diapo.",
    "Classic is a switch in":
        "Le mode Classique est un interrupteur dans",
    "Sources":
        "Sources",
    ". Turn it off later and your voice brings on each slide, without importing the deck again.":
        ". Désactivez-le plus tard et votre voix fait venir chaque diapo, sans réimporter le fichier.",
    "Can I broadcast a simple PDF presentation?":
        "Puis-je diffuser une simple présentation PDF ?",
    "Yes, with TASTE Pro. A Classic show gets everything Broadcast offers: a live page with your sound, captions translated into up to 3 languages, and a replay with each slide as a chapter. Your slides stay in the room: listeners follow your voice, the captions and each slide’s title.":
        "Oui, avec TASTE Pro. Un show en Classique profite de toute la diffusion : une page en direct avec votre son, des sous-titres traduits dans jusqu'à 3 langues, et un replay où chaque diapo est un chapitre. Vos diapos restent dans la salle : les auditeurs suivent votre voix, les sous-titres et le titre de chaque diapo.",
    "No. A Mac and its built-in microphone are enough to write and rehearse. On stage, a wearable mic keeps your voice clean and close, wherever you walk. In Classic, any presentation clicker that sends the arrow or Page keys will do.":
        "Non. Un Mac et son micro intégré suffisent pour écrire et répéter. Sur scène, un micro porté garde votre voix nette et proche, où que vous alliez. En mode Classique, n'importe quel clicker de présentation qui envoie les flèches ou les touches Page fait l'affaire.",
    "Your slides on listeners’ screens, in sync with the stage, if you choose to share them":
        "Vos diapos sur l'écran des auditeurs, en phase avec la scène, si vous choisissez de les partager",
    "Coming soon":
        "Bientôt",
    "Until then, your slides stay in the room: listeners follow your voice, the captions and each slide’s title.":
        "D'ici là, vos diapos restent dans la salle : les auditeurs suivent votre voix, les sous-titres et le titre de chaque diapo.",
    "Yes, with TASTE Pro. A Classic show gets everything Broadcast offers: a live page with your sound, captions translated into up to 3 languages, and a replay with each slide as a chapter.":
        "Oui, avec TASTE Pro. Un show en Classique profite de toute la diffusion : une page en direct avec votre son, des sous-titres traduits dans jusqu'à 3 langues, et un replay où chaque diapo est un chapitre.",
    "Coming soon: your slides on listeners’ screens, in sync with the stage, if you choose to share them. Until then, your slides stay in the room: listeners follow your voice, the captions and each slide’s title.":
        "Bientôt : vos diapos sur l'écran des auditeurs, en phase avec la scène, si vous choisissez de les partager. D'ici là, vos diapos restent dans la salle : les auditeurs suivent votre voix, les sous-titres et le titre de chaque diapo.",
    "Humans on stage.": "L'humain sur scène.",
    "Machines backstage.": "La machine en coulisses.",
    "For thirty years, speakers have served their slides. They click, they turn their back to the room, they read.":
        "Depuis trente ans, l'orateur est au service de ses slides. Il clique, tourne le dos à la salle, lit.",
    "AI will flood our screens and numb our senses. What will stay precious is what no machine can copy: a voice, a room, a moment shared.":
        "L'IA va inonder nos écrans et engourdir nos sens. Ce qui restera précieux, c'est ce qu'aucune machine ne peut copier : une voix, une salle, un moment partagé.",
    "So the technology should step back. It listens, it follows, it disappears.":
        "Alors la technologie doit s'effacer. Elle écoute, elle suit, elle disparaît.",
    "The speaker looks at the audience. The audience looks at the speaker. That’s the whole point.":
        "L'orateur regarde son public. Le public regarde l'orateur. Tout est là.",
    "Yann Lechelle on LinkedIn": "Yann Lechelle sur LinkedIn",
    "Live moments will matter": "Le direct comptera",
    "more": "davantage",
    ", not less.": ", pas moins.",
    "AI will saturate our screens and numb our senses. That is exactly why the room, the voice and the moment we share are about to become precious again.":
        "L'IA va saturer nos écrans et engourdir nos sens. C'est précisément pour cela que la salle, la voix et le moment partagé vont redevenir précieux.",
    "Eureka moment!": "Moment Eureka !",
    "The whole room sees it.": "Toute la salle le voit.",
    "Stop presenting. Start telling.": "Ne présentez plus. Racontez.",
    "Stop presenting.": "Ne présentez plus.",
    "Start telling.": "Racontez.",
    "No clicker. No remote.": "Sans clicker. Sans télécommande.",
    "See it in action": "Voir la démo",
    "Your voice runs the show": "Votre voix mène le show",
    "A show running in TASTE. The caption is the speaker; each red word is a cue.":
        "Un show joué dans TASTE. La légende, c'est l'orateur ; chaque mot en rouge est une réplique.",
    "Cue: “it suddenly became clear”": "Réplique : « l'évidence s'imposa »",
    "TASTE is a technologist’s answer: put the machine at the service of the room, so the speaker can look at the audience and nothing else.":
        "TASTE est une réponse de technologue : mettre la machine au service de la salle, pour que l'orateur ne regarde que son public.",
    "Designer of TASTE": "Concepteur de TASTE",
    "Your keynote, 15 minutes": "Votre keynote, 15 minutes",
    "The turning point": "Le tournant",
    "Listening": "À l'écoute",
    "Act 1, beat 1": "Acte 1, temps fort 1",
    "Replay": "Rejouer",
    "How a show comes together": "Comment se construit un show",
    "You bring the story. TASTE helps you stage it, rehearse it, and then gets out of your way.":
        "Vous apportez l'histoire. TASTE vous aide à la mettre en scène, à la répéter, puis s'efface.",
    "Tell the story": "Racontez l'histoire",
    "Write or paste your talk, then split it into acts. Rough notes are fine.":
        "Écrivez ou collez votre intervention, puis découpez-la en actes. De simples notes suffisent.",
    "Shape the beats": "Façonnez les temps forts",
    "Describe the mood, tone and visual world you want. TASTE drafts a beat for each key moment, and you edit until it feels like you.":
        "Décrivez l'ambiance, le ton et l'univers visuel que vous voulez. TASTE propose un temps fort pour chaque moment clé, et vous le retouchez jusqu'à ce qu'il vous ressemble.",
    "Rehearse": "Répétition",
    "Run the show out loud, as often as you like, free. TASTE learns how you say each cue and tells you where the pacing drags.":
        "Jouez le show à voix haute, aussi souvent que vous voulez, gratuitement. TASTE apprend comment vous dites chaque réplique et vous signale les passages où le rythme s'essouffle.",
    "Perform": "Showtime",
    "Walk on stage and talk. Each beat appears when you reach its cue, wherever you happen to be standing.":
        "Montez sur scène et parlez. Chaque temps fort apparaît quand vous arrivez à sa réplique, où que vous soyez sur le plateau.",
    "Think in shows, not slides": "Pensez show, pas diapos",
    "Slides make you click. TASTE gives you the vocabulary of the theatre, so you plan what the audience feels, moment by moment.":
        "Les diapos vous font cliquer. TASTE vous donne le vocabulaire du théâtre, pour concevoir ce que le public ressent, moment après moment.",
    "Show": "Show",
    "Your whole talk, from the first word to the closing card.": "Toute votre intervention, du premier mot à la carte de clôture.",
    "Act": "Acte",
    "A chapter of the story. Most talks have three or four.": "Un chapitre de l'histoire. La plupart des interventions en comptent trois ou quatre.",
    "Beat": "Temps fort",
    "One moment the audience sees: an image, a number, a line.": "Un moment que le public voit : une image, un chiffre, une phrase.",
    "Cue": "Réplique",
    "What you say that brings the beat on stage.": "Ce que vous dites pour faire entrer le temps fort en scène.",
    "Act 2": "Acte 2",
    "Built for the moment you walk on": "Pensé pour le moment où vous entrez en scène",
    "Everything in TASTE serves one goal: you look at the room, never at a laptop.":
        "Tout dans TASTE sert un seul but : vous regardez la salle, jamais un ordinateur.",
    "Your voice is the remote": "Votre voix est la télécommande",
    "TASTE follows your words as you speak and brings each beat in at its cue. You can also tap a key to move on at any time.":
        "TASTE suit vos mots pendant que vous parlez et fait entrer chaque temps fort sur sa réplique. Vous pouvez aussi avancer à tout moment d'une simple touche.",
    "Cues that forgive": "Des répliques indulgentes",
    "Say it differently on the night? TASTE listens for the idea behind a cue, not an exact sentence.":
        "Vous le dites autrement le jour J ? TASTE écoute l'idée derrière une réplique, pas une phrase exacte.",
    "Cinematic by default": "Cinématographique par défaut",
    "Beats fade, settle and hold like a film title. Pick a style for the whole show and every beat follows it.":
        "Les temps forts apparaissent, se posent et tiennent comme un titre de film. Choisissez un style pour tout le show, et chaque temps fort le suit.",
    "AI that preps with you": "Une IA qui prépare avec vous",
    "Draft beats from your notes, mood and references. Use the AI built into your Mac, or bring your own API key. Same on every plan.":
        "Rédigez des temps forts à partir de vos notes, d'une ambiance et de références. Utilisez l'IA intégrée à votre Mac, ou votre propre clé d'API. Dans toutes les formules.",
    "Any mic you trust": "Le micro de votre choix",
    "Works with your Mac's microphone, a wireless lavalier, or AirPods.": "Fonctionne avec le micro de votre Mac, un micro-cravate sans fil ou des AirPods.",
    "On the free plan, every show opens and closes with a card the audience can scan. It takes them to a page with your links and resources, so the conversation keeps going after you leave the stage.":
        "Avec la formule gratuite, chaque show s'ouvre et se termine par une carte que le public peut scanner. Elle mène à une page avec vos liens et ressources, pour que la conversation continue après votre sortie de scène.",
    "Thank you. Let’s keep talking.": "Merci. Restons en contact.",
    "Free to perform. Pro to make it yours.": "Gratuit pour jouer. Pro pour le faire vôtre.",
    "Voice cues and rehearsal are in both plans. Pro is for speakers who want their own brand on stage, or share it with others.":
        "Les répliques vocales et la répétition sont dans les deux formules. Pro s'adresse aux orateurs qui veulent leur propre marque sur scène, ou partager la scène avec d'autres.",
    "Free": "Gratuit",
    "for as many shows as you like": "pour autant de shows que vous voulez",
    "Voice cues for every beat": "Répliques vocales pour chaque temps fort",
    "Rehearsal mode, so you trust it before you walk on": "Mode répétition, pour avoir confiance avant d'entrer en scène",
    "A small “Told with TASTE” mark on each beat": "Une discrète mention « Told with TASTE » sur chaque temps fort",
    "Opening and closing cards with a scannable code": "Cartes d'ouverture et de clôture avec un code à scanner",
    "AI assistance: the AI built into your Mac, or your own API key": "Assistance IA : l'IA intégrée à votre Mac, ou votre propre clé d'API",
    "per year": "par an",
    "No TASTE branding, or a code that points to your own link": "Sans la marque TASTE, ou un code qui pointe vers votre propre lien",
    "Premium cinematic styles and your own backgrounds": "Styles cinématographiques premium et vos propres arrière-plans",
    "Panels: several speakers, each voice recognised and its beats played on cue":
        "Tables rondes : plusieurs intervenants, chaque voix reconnue et ses temps forts joués sur réplique",
    "If Pro lapses, your shows still play. The branding comes back.": "Si Pro expire, vos shows se jouent toujours. La marque TASTE revient.",
    "Producing a conference or a corporate event? A plan for organisers and agencies is on the way.":
        "Vous produisez une conférence ou un événement d'entreprise ? Une formule pour les organisateurs et les agences est en préparation.",
    "What happens if I go off script?": "Et si je m'écarte du texte ?",
    "Nothing breaks. TASTE holds the current beat until you reach the next cue, and a single key press moves the show forward if you skip a section.":
        "Rien ne casse. TASTE garde le temps fort en cours jusqu'à la réplique suivante, et une seule touche fait avancer le show si vous sautez un passage.",
    "Do I need special hardware?": "Faut-il un matériel particulier ?",
    "No. A Mac and its built-in microphone are enough to start. On stage, a wearable mic keeps your voice clean: AirPods Pro 3 work well, and DJI Mic 3 lets your Mac stay backstage. See the":
        "Non. Un Mac et son micro intégré suffisent pour commencer. Sur scène, un micro porté garde votre voix nette : les AirPods Pro 3 fonctionnent bien, et le DJI Mic 3 permet de laisser votre Mac en coulisses. Voir le",
    "Do I need an internet connection on stage?": "Faut-il une connexion internet sur scène ?",
    "No. The live show runs entirely on your Mac, and voice recognition is done locally. A connection is only needed if you prepare your script with a cloud AI.":
        "Non. Le show en direct tourne entièrement sur votre Mac, et la reconnaissance vocale se fait en local. Une connexion n'est utile que si vous préparez votre texte avec une IA dans le cloud.",
    "Which languages does TASTE understand?": "Quelles langues TASTE comprend-il ?",
    "English and French at launch. More languages will follow.": "L'anglais et le français au lancement. D'autres langues suivront.",
    "Is there an iPhone or Windows version?": "Existe-t-il une version iPhone ou Windows ?",
    "TASTE starts on the Mac. iPad and other platforms are on the roadmap.": "TASTE démarre sur Mac. L'iPad et d'autres plateformes sont prévus.",
    "All questions": "Toutes les questions",
    "Your next talk, on cue.": "Votre prochaine intervention, au mot près.",
    "TASTE is coming to the Mac App Store. Download it the day it launches.": "TASTE arrive sur le Mac App Store. Téléchargez-le dès le jour du lancement.",
    # ---------- faq ----------
    "TASTE FAQ: hardware, setup, imports and AI": "FAQ TASTE : matériel, réglages, import et IA",
    "Frequently asked questions": "Questions fréquentes",
    "Before you walk on.": "Avant d'entrer en scène.",
    "What you need, how to set it up, what you can bring in, and how AI fits into the craft. Short answers, so you can get back to your story.":
        "Ce qu'il vous faut, comment tout régler, ce que vous pouvez importer, et la place de l'IA dans le métier. Des réponses courtes, pour revenir vite à votre histoire.",
    "Importing": "Import",
    "AI assistance": "Assistance IA",
    "Solo &amp; panels": "Solo et tables rondes",
    "Affiliate disclosure": "Transparence sur l'affiliation",
    "TASTE runs on your Mac and follows your voice. The only gear worth adding is a microphone you can wear on stage.":
        "TASTE tourne sur votre Mac et suit votre voix. Le seul équipement à ajouter : un micro que vous pouvez porter sur scène.",
    "The TASTE hardware guide": "Le guide du matériel TASTE",
    "Recommended mics, side-by-side comparison, setup steps and a show-day checklist.": "Micros recommandés, comparatif, étapes d'installation et check-list du jour J.",
    "No. A Mac and its built-in microphone are enough to write and rehearse. On stage, a wearable mic keeps your voice clean and close, wherever you walk.":
        "Non. Un Mac et son micro intégré suffisent pour écrire et répéter. Sur scène, un micro porté garde votre voix nette et proche, où que vous alliez.",
    "Which microphone do you recommend?": "Quel micro recommandez-vous ?",
    "Good: AirPods Pro 3.": "Bien : AirPods Pro 3.",
    "Great at catching your voice, and you may already own a pair. Earbuds on stage create some visual dissonance, and Bluetooth keeps your Mac within roughly 10 metres.":
        "Excellents pour capter votre voix, et vous en avez peut-être déjà une paire. Des écouteurs sur scène créent une petite dissonance visuelle, et le Bluetooth garde votre Mac dans un rayon d'environ 10 mètres.",
    "Best: DJI Mic 3.": "Idéal : DJI Mic 3.",
    "A discreet clip-on transmitter with long-distance radio resilience, so your Mac can stay backstage or in the back office.":
        "Un émetteur discret à clipser, avec une liaison radio robuste à longue distance : votre Mac peut rester en coulisses ou en back-office.",
    "Compare them in the": "Comparez-les dans le",
    "What do I need to run TASTE?": "De quoi ai-je besoin pour utiliser TASTE ?",
    "A Mac. TASTE launches on macOS first, and a Mac with Apple silicon (M1 or later) is recommended for smooth voice following and for the built-in Mac AI.":
        "Un Mac. TASTE sort d'abord sur macOS, et un Mac avec puce Apple (M1 ou ultérieure) est recommandé pour un suivi vocal fluide et pour l'IA intégrée au Mac.",
    "You also need a way to show your Show to the room: the venue's projector or screen, connected by HDMI, USB-C or AirPlay.":
        "Il vous faut aussi de quoi montrer votre show à la salle : le projecteur ou l'écran du lieu, relié en HDMI, USB-C ou AirPlay.",
    "During the live show, TASTE works entirely on your Mac. Voice recognition runs locally, so no network connection is required.":
        "Pendant le show en direct, TASTE fonctionne entièrement sur votre Mac. La reconnaissance vocale tourne en local : aucune connexion réseau n'est nécessaire.",
    "Venue Wi-Fi can fail without warning, and your show won't notice: no lag, no dropouts. Your voice also stays on your Mac while you speak.":
        "Le Wi-Fi du lieu peut lâcher sans prévenir, votre show ne s'en apercevra pas : ni latence, ni coupure. Et votre voix reste sur votre Mac pendant que vous parlez.",
    "Can I use another microphone, or the venue's own?": "Puis-je utiliser un autre micro, ou celui du lieu ?",
    "Yes. Any microphone your Mac sees as an audio input works with TASTE, including a feed from the venue's mixing desk through a USB audio interface. See":
        "Oui. Tout micro que votre Mac reconnaît comme entrée audio fonctionne avec TASTE, y compris un signal venant de la console de mixage du lieu via une interface audio USB. Voir la",
    "setup": "mise en place",
    "in the hardware guide.": "dans le guide du matériel.",
    "Bring your existing material": "Apportez vos supports existants",
    "You don't start from a blank page. Import what you already have, then shape it into Acts, Beats and Cues.":
        "Pas besoin de partir d'une page blanche. Importez ce que vous avez déjà, puis transformez-le en actes, temps forts et répliques.",
    "PowerPoint decks": "Présentations PowerPoint",
    "Slides exported as PDF, or any document": "Diapos exportées en PDF, ou tout document",
    "Plain text: your script or rough notes": "Texte brut : votre texte ou vos notes",
    "Keynote files: convert first (see below)": "Fichiers Keynote : à convertir d'abord (voir ci-dessous)",
    "Which files can I import?": "Quels fichiers puis-je importer ?",
    "PowerPoint (.pptx), PDF and plain text. Your imported content becomes the raw material for your Show: you then decide what becomes a Beat, and which words become its Cue.":
        "PowerPoint (.pptx), PDF et texte brut. Le contenu importé devient la matière première de votre show : vous décidez ensuite ce qui devient un temps fort, et quels mots deviennent sa réplique.",
    "Can I import my Apple Keynote files?": "Puis-je importer mes fichiers Apple Keynote ?",
    "Not directly. Native Keynote files need to be converted first. In Keynote, choose":
        "Pas directement. Les fichiers Keynote natifs doivent d'abord être convertis. Dans Keynote, choisissez",
    "File": "Fichier",
    "Export To": "Exporter vers",
    "or": "ou",
    ", then import the exported file into TASTE.": ", puis importez le fichier exporté dans TASTE.",
    "Do I need slides at all?": "Faut-il forcément des diapos ?",
    "No. Many speakers start from a script or a few notes in a text file. TASTE is built for stories, not slide decks.":
        "Non. Beaucoup d'orateurs partent d'un texte ou de quelques notes dans un fichier texte. TASTE est conçu pour les histoires, pas pour les diaporamas.",
    "AI is your assistant, not the author": "L'IA vous assiste, elle n'écrit pas à votre place",
    "AI can help you work on your script, your mood and your beats. You stay in charge, and you can do without it entirely.":
        "L'IA peut vous aider à travailler votre texte, votre ambiance et vos temps forts. Vous gardez la main, et vous pouvez totalement vous en passer.",
    "Which AI can I use?": "Quelle IA puis-je utiliser ?",
    "Use your best AI to work on your script:": "Utilisez votre meilleure IA pour travailler votre texte :",
    ", or any provider with an": ", ou tout fournisseur proposant une",
    "OpenAI-compatible API": "API compatible OpenAI",
    ". Add your own API key in TASTE's settings and pick the model you trust.":
        ". Ajoutez votre propre clé d'API dans les réglages de TASTE et choisissez le modèle qui vous inspire confiance.",
    "Do I need an internet connection to prepare my show?": "Faut-il une connexion internet pour préparer mon show ?",
    "Only if you use a cloud AI. Working on your script with Mistral, Anthropic, OpenAI, Google or another provider goes through their API, so your Mac needs to be online during preparation.":
        "Seulement si vous utilisez une IA dans le cloud. Travailler votre texte avec Mistral, Anthropic, OpenAI, Google ou un autre fournisseur passe par leur API : votre Mac doit donc être en ligne pendant la préparation.",
    "Writing in full manual mode, or with the AI built into your Mac, works offline. And whichever way you prepare, the":
        "L'écriture en mode entièrement manuel, ou avec l'IA intégrée à votre Mac, fonctionne hors ligne. Et quelle que soit votre préparation, le",
    "live show runs locally, with no connection required": "show en direct tourne en local, sans connexion",
    "Is there AI built in?": "Y a-t-il une IA intégrée ?",
    "Yes. By default, TASTE offers some limited assistance using the AI embedded in your Mac. It's free and works on your machine, but mileage will vary. For serious script work, we recommend connecting one of the providers above.":
        "Oui. Par défaut, TASTE propose une assistance limitée grâce à l'IA intégrée à votre Mac. Elle est gratuite et fonctionne sur votre machine, mais les résultats varient. Pour un vrai travail sur le texte, nous recommandons de connecter l'un des fournisseurs ci-dessus.",
    "Can I use TASTE without any AI?": "Puis-je utiliser TASTE sans aucune IA ?",
    "Absolutely. Full manual mode lets you write every beat and choose every cue yourself, and it achieves great results. AI is there to speed up your preparation, never to replace your voice.":
        "Bien sûr. Le mode entièrement manuel vous laisse écrire chaque temps fort et choisir chaque réplique vous-même, avec d'excellents résultats. L'IA est là pour accélérer votre préparation, jamais pour remplacer votre voix.",
    "Where does my script go when I use AI?": "Où va mon texte quand j'utilise l'IA ?",
    "With the built-in Mac AI, your text stays on your Mac. When you connect an external provider, the text you send is processed by that provider, under your own account and its terms. In manual mode, nothing leaves your Mac for AI purposes.":
        "Avec l'IA intégrée au Mac, votre texte reste sur votre Mac. Si vous connectez un fournisseur externe, le texte envoyé est traité par ce fournisseur, sous votre propre compte et selon ses conditions. En mode manuel, rien ne quitte votre Mac pour l'IA.",
    "Solo talks and panels": "Interventions en solo et tables rondes",
    "TASTE follows one voice on every plan. Panels with several voices are a premium feature.":
        "TASTE suit une voix dans toutes les formules. Les tables rondes à plusieurs voix sont une fonction premium.",
    "Does TASTE work for a single speaker?": "TASTE fonctionne-t-il pour un seul intervenant ?",
    "Yes. Single-speaker shows are the core of TASTE and work on every plan, free included.":
        "Oui. Les shows à un seul intervenant sont le cœur de TASTE et fonctionnent dans toutes les formules, gratuite comprise.",
    "Can I use TASTE for a panel with several speakers?": "Puis-je utiliser TASTE pour une table ronde à plusieurs intervenants ?",
    "Yes. Panels are a premium feature, included in TASTE Pro. TASTE recognises who is speaking and attributes each cue to the right person, so beats land whoever says them.":
        "Oui. Les tables rondes sont une fonction premium, incluse dans TASTE Pro. TASTE reconnaît qui parle et attribue chaque réplique à la bonne personne : les temps forts tombent juste, quel que soit l'intervenant.",
    "Give each panellist their own microphone: see": "Donnez à chaque intervenant son propre micro : voir les",
    "panel kits": "kits pour tables rondes",
    "Is there an iPhone, iPad or Windows version?": "Existe-t-il une version iPhone, iPad ou Windows ?",
    "TASTE starts on the Mac. Other platforms are on the roadmap.": "TASTE démarre sur Mac. D'autres plateformes sont prévues.",
    "Some links on this site point to products on Amazon. If you buy through them, we may earn a commission. It costs you nothing extra.":
        "Certains liens de ce site renvoient vers des produits sur Amazon. Si vous achetez par leur intermédiaire, nous pouvons toucher une commission. Cela ne vous coûte rien de plus.",
    "We only recommend hardware we have tested with TASTE on stage, and we would recommend the same gear without the link. TASTE is not sponsored by, endorsed by or affiliated with Apple or DJI.":
        "Nous ne recommandons que du matériel testé sur scène avec TASTE, et nous recommanderions le même équipement sans le lien. TASTE n'est ni sponsorisé ni approuvé par Apple ou DJI, et n'est pas affilié à ces sociétés.",
    "AirPods Pro is a trademark of Apple Inc. DJI and DJI Mic are trademarks of SZ DJI Technology Co., Ltd. Amazon and the Amazon logo are trademarks of Amazon.com, Inc. or its affiliates.":
        "AirPods Pro est une marque d'Apple Inc. DJI et DJI Mic sont des marques de SZ DJI Technology Co., Ltd. Amazon et le logo Amazon sont des marques d'Amazon.com, Inc. ou de ses filiales.",
    "Still have a question?": "Une autre question ?",
    "A contact address is coming soon. Until then, the hardware guide answers most setup questions.":
        "Une adresse de contact arrive bientôt. En attendant, le guide du matériel répond à la plupart des questions d'installation.",
    "Read the hardware guide": "Lire le guide du matériel",
    "Back to TASTE": "Retour à TASTE",
    # ---------- hardware ----------
    "TASTE hardware guide: gear for the stage": "Guide du matériel TASTE : l'équipement pour la scène",
    "Gear for the stage.": "L'équipement pour la scène.",
    "TASTE follows your voice, so the one piece of gear that matters is a microphone you can wear. Pick the right one and your Mac can stay out of sight while you own the whole stage.":
        "TASTE suit votre voix : le seul équipement qui compte est un micro que vous pouvez porter. Choisissez le bon, et votre Mac reste hors de vue pendant que vous occupez toute la scène.",
    "Top-down plan of a venue: stage, audience and control room, showing where the Mac can sit with each microphone":
        "Plan vu du dessus d'une salle : scène, public et régie, avec l'emplacement possible du Mac pour chaque micro",
    "Stage": "Scène",
    "You, hands free": "Vous, mains libres",
    "Audience": "Public",
    "Control room": "Régie",
    "or back office": "ou back-office",
    "Mac at the stage edge": "Mac en bord de scène",
    "Mac out of sight": "Mac hors de vue",
    "Two setups we recommend": "Deux installations que nous recommandons",
    "Both work beautifully with TASTE. The choice comes down to the size of the room, and how invisible you want the technology to be.":
        "Les deux fonctionnent parfaitement avec TASTE. Le choix dépend de la taille de la salle, et du degré de discrétion que vous voulez pour la technique.",
    "Great at catching your voice, and you may already own a pair.": "Excellents pour capter votre voix, et vous en avez peut-être déjà une paire.",
    "Clear voice pickup": "Captation nette de la voix",
    "close to your mouth, even when you turn away from the audience.": "au plus près de la bouche, même quand vous vous détournez du public.",
    "Trade-off:": "Le compromis :",
    "earbuds on stage create some visual dissonance, and Bluetooth keeps your Mac within roughly 10 metres.":
        "des écouteurs sur scène créent une petite dissonance visuelle, et le Bluetooth garde votre Mac dans un rayon d'environ 10 mètres.",
    "View on Amazon": "Voir sur Amazon",
    "Our pick for best performance and effect: a discreet clip-on transmitter and a receiver that plugs into your Mac over USB-C.":
        "Notre choix pour la meilleure performance et le meilleur effet : un émetteur discret à clipser et un récepteur qui se branche sur votre Mac en USB-C.",
    "Long-distance radio resilience:": "Liaison radio robuste à longue distance :",
    "up to 400 m of range in open, interference-free conditions, with automatic hopping between 2.4 and 5 GHz.":
        "jusqu'à 400 m de portée en terrain dégagé et sans interférences, avec bascule automatique entre 2,4 et 5 GHz.",
    "Your Mac can stay backstage": "Votre Mac peut rester en coulisses",
    ", in the control room or the back office.": ", en régie ou en back-office.",
    "Ready for panels:": "Prêt pour les tables rondes :",
    "one receiver handles several transmitters, one per speaker.": "un seul récepteur gère plusieurs émetteurs, un par intervenant.",
    "The Amazon links above are affiliate links. As an Amazon Associate, the publisher earns from qualifying purchases.":
        "Les liens Amazon ci-dessus sont des liens affiliés. En tant que Partenaire Amazon, l'éditeur réalise un bénéfice sur les achats remplissant les conditions requises.",
    "As an Amazon Associate, the publisher earns from qualifying purchases.":
        "En tant que Partenaire Amazon, l'éditeur réalise un bénéfice sur les achats remplissant les conditions requises.",
    "Full disclosure": "En savoir plus",
    "Side by side": "Côte à côte",
    "The short version: AirPods Pro 3 for smaller rooms and rehearsals, DJI Mic 3 for keynotes, big halls and panels.":
        "En bref : AirPods Pro 3 pour les petites salles et les répétitions, DJI Mic 3 pour les keynotes, les grandes salles et les tables rondes.",
    "Feature": "Critère",
    "Connects to your Mac": "Connexion au Mac",
    "USB-C receiver": "Récepteur USB-C",
    "Range": "Portée",
    "Roughly 10 m": "Environ 10 m",
    "Up to 400 m in open, interference-free conditions": "Jusqu'à 400 m en terrain dégagé, sans interférences",
    "Where your Mac sits": "Où placer votre Mac",
    "Near the stage": "Près de la scène",
    "Backstage, control room or back office": "Coulisses, régie ou back-office",
    "Look on stage": "Allure sur scène",
    "Earbuds visible": "Écouteurs visibles",
    "A small clip on your collar": "Un petit clip au col",
    "Built in": "Intégré",
    "Panels": "Tables rondes",
    "Not recommended": "Déconseillé",
    "One transmitter per speaker": "Un émetteur par intervenant",
    "Backup recording": "Enregistrement de secours",
    "Internal 32-bit float recording": "Enregistrement interne 32 bits flottant",
    "Best for": "Idéal pour",
    "Small to mid-sized rooms, rehearsals": "Petites et moyennes salles, répétitions",
    "Keynotes, large halls, panels": "Keynotes, grandes salles, tables rondes",
    "Set it up": "Installation",
    "Ten minutes of preparation on the day saves the show.": "Dix minutes de préparation le jour J sauvent le show.",
    "DJI Mic 3 with your Mac": "DJI Mic 3 avec votre Mac",
    "Plug the": "Branchez le",
    "receiver into your Mac over USB-C": "récepteur sur votre Mac en USB-C",
    ", then select DJI Mic 3 as the input in TASTE's audio settings.": ", puis sélectionnez DJI Mic 3 comme entrée dans les réglages audio de TASTE.",
    "Clip the transmitter on your collar or neckline, about a hand's width below your chin, away from necklaces, lanyards and rustling fabric.":
        "Clipsez l'émetteur au col ou à l'encolure, environ une main sous le menton, loin des colliers, des cordons de badge et des tissus qui froissent.",
    "Turn": "Activez",
    "noise cancellation on": "la réduction de bruit",
    "in loud halls, and check in rehearsal that your voice still sounds natural.": "dans les salles bruyantes, et vérifiez en répétition que votre voix reste naturelle.",
    "Keep": "Laissez",
    "internal recording on": "l'enregistrement interne activé",
    "as a backup: a clean copy of your talk, handy for replays.": "en secours : une copie propre de votre intervention, pratique pour les replays.",
    "Charge everything the night before. A transmitter lasts about 8 hours and the receiver about 10.":
        "Chargez tout la veille. Un émetteur tient environ 8 heures et le récepteur environ 10.",
    "AirPods Pro 3 with your Mac": "AirPods Pro 3 avec votre Mac",
    "Pair them with the Mac you will present from, then select them as the input in TASTE's audio settings.":
        "Jumelez-les avec le Mac depuis lequel vous présentez, puis sélectionnez-les comme entrée dans les réglages audio de TASTE.",
    "In the AirPods settings on your Mac, set": "Dans les réglages des AirPods sur votre Mac, sous",
    "Connect to This Mac": "Connecter à ce Mac",
    "to": "et choisissez",
    "When Last Connected to This Mac": "S'il s'agit du dernier appareil utilisé",
    ", so they don't jump to your iPhone mid-talk.": ", pour qu'ils ne basculent pas sur votre iPhone en pleine intervention.",
    "Use": "Utilisez le",
    "Transparency mode": "mode Transparence",
    ", so you hear the room, the laughs and the questions.": ", pour entendre la salle, les rires et les questions.",
    "Leave your iPhone backstage, or in a Focus mode, so no call can steal the connection.":
        "Laissez votre iPhone en coulisses, ou en mode Concentration, pour qu'aucun appel ne vole la connexion.",
    "Stay within Bluetooth range of your Mac, roughly 10 metres with no walls in between.":
        "Restez à portée Bluetooth de votre Mac : environ 10 mètres, sans mur entre vous.",
    "The venue's own microphone": "Le micro du lieu",
    "Often possible. Ask the AV team for a clean feed of your mic from their mixing desk, and connect it to your Mac through a USB audio interface. Select that interface as TASTE's input, then run a soundcheck in rehearsal mode.":
        "Souvent possible. Demandez à l'équipe technique un signal propre de votre micro depuis sa console, et reliez-le à votre Mac via une interface audio USB. Sélectionnez cette interface comme entrée de TASTE, puis faites une balance en mode répétition.",
    "Your Mac": "Votre Mac",
    "TASTE launches on macOS. A Mac with": "TASTE sort sur macOS. Un Mac avec",
    "Apple silicon (M1 or later)": "puce Apple (M1 ou ultérieure)",
    "is recommended for smooth voice following and for the built-in Mac AI.": "est recommandé pour un suivi vocal fluide et pour l'IA intégrée au Mac.",
    "You also need a way to show your Show to the room: the venue's projector or screen, connected by HDMI, USB-C or AirPlay. Keep a keyboard within reach: a single key press moves the show forward if you ever need it.":
        "Il vous faut aussi de quoi montrer votre show à la salle : le projecteur ou l'écran du lieu, relié en HDMI, USB-C ou AirPlay. Gardez un clavier à portée de main : une seule touche fait avancer le show en cas de besoin.",
    "Panels: one mic per voice": "Tables rondes : un micro par voix",
    "Panels are a premium feature, included in TASTE Pro. TASTE recognises who is speaking and attributes each cue to the right person, so beats land whoever says them.":
        "Les tables rondes sont une fonction premium, incluse dans TASTE Pro. TASTE reconnaît qui parle et attribue chaque réplique à la bonne personne : les temps forts tombent juste, quel que soit l'intervenant.",
    "Give each panellist their own transmitter. A DJI Mic 3 kit with two transmitters covers a duo; DJI's system takes up to four transmitters on one receiver, with extra transmitters bought separately.":
        "Donnez à chaque intervenant son propre émetteur. Un kit DJI Mic 3 à deux émetteurs couvre un duo ; le système DJI accepte jusqu'à quatre émetteurs sur un récepteur, les émetteurs supplémentaires étant vendus séparément.",
    "Speaker 1": "Intervenant 1",
    "Transmitter 1": "Émetteur 1",
    "Speaker 2": "Intervenant 2",
    "Transmitter 2": "Émetteur 2",
    "Speaker 3": "Intervenant 3",
    "Optional": "Facultatif",
    "One receiver on your Mac": "Un récepteur sur votre Mac",
    "Show-day checklist": "Check-list du jour J",
    "Tick it off backstage. Your progress stays in this browser.": "Cochez au fur et à mesure en coulisses. Votre progression reste dans ce navigateur.",
    "Start over": "Recommencer",
    "Hardware questions": "Questions sur le matériel",
    "Do I need special hardware to use TASTE?": "Faut-il un matériel particulier pour utiliser TASTE ?",
    "No. Your Mac's built-in microphone is perfect for writing and rehearsing at your desk. On stage, a wearable mic keeps your voice clean and close, whatever the room sounds like and wherever you walk.":
        "Non. Le micro intégré de votre Mac est parfait pour écrire et répéter à votre bureau. Sur scène, un micro porté garde votre voix nette et proche, quelle que soit l'acoustique de la salle et où que vous alliez.",
    "Can I use another wireless or wired microphone?": "Puis-je utiliser un autre micro, sans fil ou filaire ?",
    "Yes. Any microphone your Mac sees as an audio input works with TASTE, directly over USB or through an audio interface. The two setups above are simply the ones we recommend.":
        "Oui. Tout micro que votre Mac reconnaît comme entrée audio fonctionne avec TASTE, directement en USB ou via une interface audio. Les deux installations ci-dessus sont simplement celles que nous recommandons.",
    "Can I use a handheld microphone?": "Puis-je utiliser un micro à main ?",
    "It works, but you lose the magic of having both hands free to tell your story. A clip-on transmitter is the better fit for TASTE.":
        "Ça marche, mais vous perdez la magie d'avoir les deux mains libres pour raconter votre histoire. Un émetteur à clipser convient mieux à TASTE.",
    "More questions about imports, AI and pricing are in the": "Les autres questions sur l'import, l'IA et les tarifs sont dans la",
    "full FAQ": "FAQ complète",
    "The Amazon links on this page are affiliate links. If you buy through them, we may earn a commission. It costs you nothing extra.":
        "Les liens Amazon de cette page sont des liens affiliés. Si vous achetez par leur intermédiaire, nous pouvons toucher une commission. Cela ne vous coûte rien de plus.",
    "Gear ready. Story next.": "Matériel prêt. Place à l'histoire.",
    "TASTE is coming to the Mac App Store.": "TASTE arrive sur le Mac App Store.",
    "Read the FAQ": "Lire la FAQ",
}

ATTR = {
    "Stop presenting. Start telling. TASTE is a Mac app that listens as you talk and plays each moment of your story on cue. No clicker, no remote.":
        "Ne présentez plus. Racontez. TASTE est une app Mac qui vous écoute et lance chaque moment de votre récit pile sur la réplique. Sans clicker, sans télécommande.",
    "TASTE: a speaker on a red round rug in a full theatre. Stop presenting. Start telling.":
        "TASTE : un orateur sur un tapis rouge rond, dans un théâtre plein. Ne présentez plus. Racontez.",
    "TASTE is a Mac app for speakers. It listens as you talk and plays each beat of your story on cue. No clicker, no remote.":
        "TASTE est une app Mac pour les orateurs. Elle vous écoute et lance chaque temps fort de votre récit sur sa réplique. Sans clicker, sans télécommande.",
    "TASTE home": "Accueil TASTE",
    "Main": "Principal",
    "Topics": "Rubriques",
    "Compare setups": "Comparer les installations",
    "Demo: a talk playing in TASTE": "Démo : une intervention jouée dans TASTE",
    "Example closing card with a QR code and the line Told with TASTE": "Exemple de carte de clôture avec un QR code et la mention Told with TASTE",
    "TASTE app icon": "Icône de l'app TASTE",
    "Everything you need to run TASTE on stage: recommended microphones, Mac settings, what you can import, how AI fits in, and our affiliate disclosure.":
        "Tout ce qu'il faut pour utiliser TASTE sur scène : micros recommandés, réglages du Mac, ce que vous pouvez importer, la place de l'IA, et notre transparence sur l'affiliation.",
    "The microphones we recommend for TASTE, how to set them up with your Mac, and a show-day checklist. Hands free, no remote.":
        "Les micros que nous recommandons pour TASTE, comment les installer avec votre Mac, et une check-list du jour J. Mains libres, sans télécommande.",
}

# Raw substitutions: scripts, prices, and anything split across markup.
RAW = [
    # social cards and canonical: French URL, French card, French locale
    ('<link rel="canonical" href="https://tasteful.show/', '<link rel="canonical" href="https://tasteful.show/fr/'),
    ('<meta property="og:url" content="https://tasteful.show/', '<meta property="og:url" content="https://tasteful.show/fr/'),
    ('https://tasteful.show/assets/og.jpg', 'https://tasteful.show/assets/og-fr.jpg'),
    ('property="og:locale" content="en_US"', 'property="og:locale" content="fr_FR"'),
    ('property="og:locale:alternate" content="fr_FR"', 'property="og:locale:alternate" content="en_US"'),
    # index demo
    ('text: "And then,", cue: "it suddenly became clear,", after: "the whole room saw it."',
     'text: "Et soudain,", cue: "l\'évidence s\'imposa,", after: "toute la salle l\'a vu."'),
    ('text: "So stop presenting,", cue: "start telling.", after: ""',
     'text: "Alors ne présentez plus,", cue: "racontez.", after: ""'),
    ('text: "Nothing between you, the room and", cue: "the story."',
     'text: "Rien entre vous, la salle et", cue: "l\'histoire."'),
    ('"Act 1, beat 1"', '"Acte 1, temps fort 1"'),
    # walkthrough screenshots: the French app on the French pages
    ('assets/screens/en/', '../assets/screens/fr/'),
    ('"Act " + line.act + ", beat 1"', '"Acte " + line.act + ", temps fort 1"'),
    ('"Listening"', '"À l\'écoute"'),
    ('"Cue heard: "', '"Réplique entendue : "'),
    ('<div class="price">€0</div>', '<div class="price">0 €</div>'),
    ('<div class="price">€149</div>', '<div class="price">149 €</div>'),
    # hardware plan captions
    ('"With AirPods Pro 3, your voice travels over Bluetooth, so your Mac stays within roughly 10 metres: at the lectern or the edge of the stage."',
     '"Avec les AirPods Pro 3, votre voix passe en Bluetooth : votre Mac reste dans un rayon d\'environ 10 mètres, au pupitre ou en bord de scène."'),
    ('"With DJI Mic 3, the radio link reaches far beyond the stage. Your Mac can sit in the control room or the back office, out of the audience\'s sight."',
     '"Avec le DJI Mic 3, la liaison radio porte bien au-delà de la scène. Votre Mac peut rester en régie ou en back-office, hors de la vue du public."'),
    # hardware checklist
    ('"Mic charged: transmitter, receiver or AirPods"', '"Micro chargé : émetteur, récepteur ou AirPods"'),
    ('"Mac plugged into power"', '"Mac branché sur secteur"'),
    ('"Do Not Disturb turned on"', '"Mode Ne pas déranger activé"'),
    ('"Video-call apps quit, so nothing grabs the mic"', '"Applis de visio fermées, pour que rien ne prenne le micro"'),
    ('"Right input selected in TASTE\'s audio settings"', '"Bonne entrée sélectionnée dans les réglages audio de TASTE"'),
    ('"Venue display connected and resolution checked"', '"Écran du lieu branché et résolution vérifiée"'),
    ('"Soundcheck run in rehearsal mode, in the room"', '"Balance faite en mode répétition, dans la salle"'),
    ('"Keyboard within reach, just in case"', '"Clavier à portée de main, au cas où"'),
    ('"Water on stage"', '"De l\'eau sur scène"'),
    ('"You\'re ready. Break a leg."', '"Vous êtes prêt. Merde, comme on dit au théâtre !"'),
    ('`${done.length} of ${items.length} done`', '`${done.length} sur ${items.length} cochés`'),
]

# Strings deliberately left in English (brand and product names).
KEEP = {
    "TASTE", "FAQ", "EN", "Yann Lechelle", "Pro", "Premium", "Questions", "Bluetooth", "PowerPoint", "PDF", "France",
    "TASTE: The Art of Story Telling, Enhanced", "The Art of Story Telling, Enhanced", "Told with TASTE",
    "AirPods Pro 3", "DJI Mic 3", "Mistral, Anthropic, OpenAI, Google", ".pptx", ".pdf", ".txt", ".key",
}


def typo(s):
    """French typography: non-breaking spaces before high punctuation and inside guillemets."""
    s = re.sub(r" ([:;?!»])", lambda m: (" " if m.group(1) in ":»" else " ") + m.group(1), s)
    s = s.replace("« ", "«\u00a0")
    return re.sub(r"(?<=\w)'(?=\w)", "\u2019", s)  # typographic apostrophe


def norm(s):
    return " ".join(s.split())


def map_text(chunk, missing):
    def repl(m):
        raw = m.group(1)
        key = norm(raw)
        if not key:
            return m.group(0)
        if key in TEXT:
            lead = raw[: len(raw) - len(raw.lstrip())]
            trail = raw[len(raw.rstrip()):]
            return ">" + lead + typo(TEXT[key]) + trail + "<"
        if re.search(r"[A-Za-z]{2}", key) and key not in KEEP and not key.startswith("&") and "©" not in key:
            missing.add(key)
        return m.group(0)
    return re.sub(r">([^<>]+)<", repl, chunk)


def map_attrs(chunk, missing):
    def repl(m):
        name, val = m.group(1), m.group(2)
        if val in ATTR:
            return f'{name}="{typo(ATTR[val])}"'
        if val in TEXT:
            return f'{name}="{typo(TEXT[val])}"'
        return m.group(0)
    return re.sub(r'\b(alt|aria-label|title|content)="([^"]*)"', repl, chunk)


def build(src):
    missing = set()
    html = src
    for old, new in RAW:
        if old not in html:
            continue
        html = html.replace(old, typo(new))
    # Language plumbing: drop the browser-language redirect, flip the switcher, fix asset paths.
    html = re.sub(r'<script id="lang-detect">.*?</script>\n?', "", html, flags=re.S)
    html = html.replace('<html lang="en">', '<html lang="fr">')
    html = re.sub(r'<a class="lang"[^>]*>FR</a>',
                  '<a class="lang" href="../{page}" hreflang="en" lang="en" aria-label="English version" '
                  "onclick=\"try{localStorage.setItem('taste-lang','en')}catch(e){}\">EN</a>", html)
    for a in ASSETS:
        html = html.replace(f'"{a}"', f'"../{a}"')
    # Early-access buttons: tasteful.live picks its language from the URL only, French lives under /fr.
    html = html.replace('href="https://tasteful.live"', 'href="https://tasteful.live/fr"')
    # Translate text and attributes outside <script>/<style>.
    parts = re.split(r"(<(?:script|style)\b.*?</(?:script|style)>)", html, flags=re.S)
    out = []
    for p in parts:
        if p.startswith("<script") or p.startswith("<style"):
            out.append(p)
        else:
            out.append(map_attrs(map_text(p, missing), missing))
    return "".join(out), missing


def main():
    site = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent)
    (site / "fr").mkdir(exist_ok=True)
    all_missing = {}
    for page in PAGES:
        html, missing = build((site / page).read_text(encoding="utf-8"))
        html = html.replace("{page}", page)
        (site / "fr" / page).write_text(html, encoding="utf-8")
        if missing:
            all_missing[page] = sorted(missing)
    for page, items in all_missing.items():
        print(f"[untranslated] {page}:")
        for s in items:
            print("   ", s)
    if not all_missing:
        print("fr/ built, no untranslated strings.")


if __name__ == "__main__":
    main()
