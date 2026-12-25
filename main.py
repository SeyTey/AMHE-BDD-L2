from flask import Flask, render_template, request, redirect, url_for, session, flash
from random import randint
from passlib.context import CryptContext
from datetime import date, timedelta
import db

password_ctx = CryptContext(schemes=["bcrypt"])
app = Flask(__name__)
app.secret_key= b'e7c595a13e2c339e247272654256ebab0d5a14456159b4156cd833ab434c1fe1'

TABLES = {"Combattant": "Combattant", "Juge": "juge", "Arbitre": "arbitre"}
COLS = {"Combattant": "id_combattant", "Juge": "id_juge", "Arbitre": "id_arbitre"}

@app.route("/")
def rediriger():
    return redirect(url_for("accueil"))

@app.errorhandler(404)
def page_not_found(e):
    flash("Page introuvable, retour à l'accueil.")
    return redirect(url_for("accueil"))

@app.route("/accueil")
def accueil():
    if 'profil' in session.keys():
        print(session['profil'])
        return render_template("accueil.html", profil = session['profil'])
    return render_template("accueil.html", profil = (False))

@app.route("/clubs")
def clubs():
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT Club.* FROM club;')
            clubs = cur.fetchall()
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT id_Combattant FROM combattant JOIN club ON code = code_maitre_arme;')
            id_maitre_armes = cur.fetchall()
    lst_clubs = zip(clubs, id_maitre_armes)
    if 'profil' in session.keys():
        return render_template("clubs.html", club=lst_clubs, profil=session['profil'])
    return render_template("clubs.html", club=lst_clubs, profil=(False))

@app.route("/adherents")
def adherents():
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM Combattant ORDER BY id_Combattant;')
            lst_c = []
            for result in cur:
                if result.code_maitre_arme is None:
                    res = result[:-2]
                    lst_c.append(res)
                else:
                    lst_c.append((result))
    if 'profil' in session.keys():
        return render_template("adherents.html", combattant=lst_c, profil=session['profil'])
    return render_template("adherents.html", combattant=lst_c, profil=(False))

@app.route("/leaderboard")
def leaderboard():
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM vue_meilleurs_combattants;')
            lst_c = []
            for result in cur:
                lst_c.append((result[2], result[1], result[0], result[3], result[4]))
        with conn.cursor() as cur2:
            cur2.execute('SELECT * FROM vue_meilleurs_juges;')
            lst_j = []
            for result in cur2:
                lst_j.append(result)
        with conn.cursor() as cur3:
            cur3.execute('SELECT * FROM vue_meilleurs_arbitres;')
            lst_a = []
            for result in cur3:
                lst_a.append(result)
    if 'profil' in session.keys():
        return render_template("leaderboard.html", listcombat=lst_c, listjuge=lst_j, listarb= lst_a, profil=session['profil'])
    return render_template("leaderboard.html", listcombat=lst_c, listjuge=lst_j, listarb= lst_a, profil=(False))

@app.route("/tournoi")
def tournoi():
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM Tournoi ORDER BY idTournoi;')
            tournois = []
            for result in cur:
                tournoi = []
                for i in range(11):
                    tournoi.append(result[i])
                with conn.cursor() as cur2:
                    cur2.execute('SELECT count(*) FROM participe WHERE idtournoi = %s', (tournoi[0],))
                    tournoi.append(cur2.fetchone())
                    tournoi[11] = tournoi[11][0]
                tournois.append(tournoi)
    if 'profil' in session.keys():
        with db.connect() as conn:
            with conn.cursor() as cur:
                cur.execute('SELECT idtournoi FROM participe WHERE id_combattant = %s', (session['profil'][3],))
                list_in = []
                for result in cur:
                    list_in.append(result[0])
            with conn.cursor() as cur:
                cur.execute('SELECT DISTINCT id_arme FROM discipline NATURAL JOIN club NATURAL JOIN inscrire WHERE id_combattant = %s;', (session['profil'][3],))
                list_armes = []
                for result in cur:
                    list_armes.append(result[0])
        return render_template("tournoi.html", tournoi=tournois, profil=session['profil'], listes_armes=list_armes, tournois_participes= list_in)
    return render_template("tournoi.html", tournoi=tournois, profil=(False))

@app.route('/inscrire_tournoi', methods=['POST'])
def inscrire_tournoi():
    tournoi = request.form.get('tournoi')
    id_comb = request.form.get('identifiant')
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO participe (id_combattant, idtournoi) VALUES (%s, %s);", (id_comb, tournoi,))
    return redirect(url_for('tournoi'))

@app.route("/discipline")
def discipline():
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM discipline;')
            disicplines = cur.fetchall()
    if 'profil' in session.keys():
        return render_template("discipline.html", discipline=disicplines, profil=session['profil'])
    return render_template("discipline.html", discipline=disicplines, profil=(False))

@app.route("/connexion", methods=["POST","GET"])
def connexion():
    if 'profil' in session.keys():
        return render_template("connexion.html", profil=session['profil'])
    return render_template("connexion.html", profil=(False))

@app.route("/inscription_site", methods=["POST"])
def inscription_site():
    role = request.form.get("role")
    nom = request.form.get("nom")
    prenom = request.form.get("prenom")
    genre = request.form.get("genre")
    passw = request.form.get("psw")
    passw2 = request.form.get("conf_psw")
    naissance = request.form.get("date_naissance")
    print(role,nom,prenom,genre,passw,passw2, naissance)
    if role not in ("combattant", "juge", "arbitre") or genre not in ("M","F") or passw != passw2:
        return redirect(url_for("connexion"))
    with db.connect() as conn:
        with conn.cursor() as cur:
            trole = role.capitalize()
            idrole = COLS[trole]
            requete = f'SELECT MAX({idrole}) FROM {trole};'
            cur.execute(requete)
            id_exi = cur.fetchone()
            id_exi = id_exi[0]
            print(id_exi, type(id_exi))
        with conn.cursor() as cur2:
            requete = f"INSERT INTO {trole} ({idrole},nom, prenom, date_de_naissance, sexe, hash_mdp) VALUES (%s, %s, %s, %s, %s, %s);"
            hash_pw = password_ctx.hash(passw) 
            cur2.execute(requete, (id_exi+1, nom, prenom, naissance, genre, hash_pw))
            session["profil"] = (True, prenom + ' ' + nom, trole, id_exi+1)
    return redirect(url_for("profil"))

@app.route("/verifie_connexion", methods=["POST"])
def verifier():
    identifiant = request.form.get("identifiant")
    role = request.form.get("role")
    passw = request.form.get("motdepasse")
    atrib = "id_"+role
    if role not in ("combattant", "juge", "arbitre"):
        return redirect(url_for("connexion"))
    with db.connect() as conn:
        with conn.cursor() as cur:
            demande = f'SELECT hash_mdp FROM {role} WHERE {atrib} = %s;'
            try:
                cur.execute(demande ,(identifiant,))
                resultat = cur.fetchone()
            except db.psycopg2.errors.InvalidTextRepresentation:
                return redirect(url_for("connexion"))
    if (resultat[0] and password_ctx.verify(passw, resultat[0])):
        with db.connect() as conn:
            with conn.cursor() as cur:
                demande = f'SELECT nom, prenom FROM {role} WHERE {atrib} = %s;'
                cur.execute(demande, (identifiant,))
                result = cur.fetchone()
        session["profil"] = (True, result[1] + " " + result[0], role.capitalize(), identifiant)
        return redirect(url_for("accueil"))
    return redirect(url_for("connexion"))

@app.route("/armes")
def armes():
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM arme;')
            armes = cur.fetchall()
    if 'profil' in session.keys():
        return render_template("armes.html", arme=armes, profil=session['profil'])
    return render_template("armes.html", arme=armes, profil=(False))

@app.route("/profil")
def profil():
    demandes_tournois, tournoi, disciplines, demandes, clubs, clubs_inscrit, liste_t = [], [], [], [], [], [], []
    combattant_maitre_arme = [False, False] # 1er pour savoir si c'est un Combattant et 2eme pour savoir si c'est un maitre d'arme
    if 'profil' in session.keys():
        with db.connect() as conn:
            with conn.cursor() as cur:
                role = "id_"+session['profil'][2]
                demande = f"SELECT * FROM {session['profil'][2]} WHERE {role} = %s;"
                cur.execute(demande, (session['profil'][3],))
                profil_connexion = cur.fetchall()
        if role == "id_Combattant":
            combattant_maitre_arme[0] = True
            with db.connect() as conn:
                with conn.cursor() as cur:
                    # sélectionner le code maitre d'arme s'il y en a un
                    cur.execute('SELECT code_maitre_arme FROM Combattant WHERE id_Combattant = %s;', (session['profil'][3],))
                    maitre_arme = cur.fetchall()
            if maitre_arme[0][0] is not None:
                combattant_maitre_arme[1] = True
                with db.connect() as conn:
                    with conn.cursor() as cur:
                        # sélectionner les messages, demandes d'adhésions
                        cur.execute("SELECT * FROM demandes_adhesion WHERE code_club = %s AND statut = 'en attente';", (maitre_arme[0][0],))
                        demandes = cur.fetchall()
                with db.connect() as conn:
                    with conn.cursor() as cur:
                        # sélectionner les messages, demandes de participations au tournois des Juges et Arbitres
                        cur.execute("SELECT * FROM demande_participation_tournoi_aj WHERE statut = 'en attente' AND idtournoi in (SELECT idtournoi FROM Tournoi WHERE code_createur = %s);", (maitre_arme[0][0],))
                        demandes_tournois = cur.fetchall()
                with db.connect() as conn:
                    with conn.cursor() as cur:
                        # sélectionner les tournois créés par le club de l'utilisateur
                        cur.execute("SELECT idtournoi, nb_limite_participants FROM tournoi WHERE code_createur = %s", (maitre_arme[0][0],))
                        liste_t = []
                        for result in cur:
                            tournoi = []
                            for i in range(2):
                                tournoi.append(result[i])
                            liste_t.append(tournoi)
                    for tour in liste_t:
                        with conn.cursor() as cur:
                            cur.execute("SELECT count(id_combattant) FROM participe WHERE idtournoi = %s", (tour[0],))
                            val = cur.fetchone()
                            tour.append(val[0])
                # Clubs où un Combattant peut s'inscrire
                with db.connect() as conn:
                    with conn.cursor() as cur:
                        cur.execute("SELECT code, nom FROM Club WHERE code NOT IN (SELECT Club.code FROM Club JOIN demandes_adhesion ON demandes_adhesion.code_club=Club.code JOIN Combattant ON Club.code=Combattant.code_maitre_arme WHERE demandes_adhesion.id_Combattant = %s AND statut IN  ('en attente', 'accepte', 'refuse')) AND code NOT IN (SELECT DISTINCT code FROM Inscrire WHERE id_Combattant = %s);", (session['profil'][3], session['profil'][3]))
                        clubs = cur.fetchall()
                # Clubs où un Combattant est inscrit
                with db.connect() as conn:
                    with conn.cursor() as cur:
                        cur.execute("SELECT code, nom, date_de_debut, type_de_licence, num_licence FROM Club NATURAL JOIN Inscrire WHERE id_Combattant = %s;", (session['profil'][3],))
                        for result in cur:
                            if date.today() - result.date_de_debut > timedelta(days=365):
                                clubs_inscrit.append((result, 2))
                            elif date.today() - result.date_de_debut > timedelta(days=350):
                                clubs_inscrit.append((result, 1))
                            else:
                                clubs_inscrit.append((result, 0))
            else:
                with db.connect() as conn:
                    with conn.cursor() as cur:
                        cur.execute('SELECT style, nom_arme FROM Discipline NATURAL JOIN Arme;')
                        disciplines = cur.fetchall()
                # Clubs où un Combattant peut s'inscrire
                with db.connect() as conn:
                    with conn.cursor() as cur:
                        cur.execute("SELECT code, nom FROM Club WHERE code NOT IN (SELECT Club.code FROM Club JOIN demandes_adhesion ON demandes_adhesion.code_club=Club.code JOIN Combattant ON Club.code=Combattant.code_maitre_arme WHERE demandes_adhesion.id_Combattant = %s AND statut IN  ('en attente', 'accepte', 'refuse')) AND code NOT IN (SELECT DISTINCT code FROM Inscrire WHERE id_Combattant = %s);", (session['profil'][3], session['profil'][3]))
                        clubs = cur.fetchall()
                # Clubs où un Combattant est inscrit
                with db.connect() as conn:
                    with conn.cursor() as cur:
                        cur.execute("SELECT code, nom, date_de_debut, type_de_licence, num_licence FROM Club NATURAL JOIN Inscrire WHERE id_Combattant = %s;", (session['profil'][3],))
                        for result in cur:
                            if date.today() - result.date_de_debut > timedelta(days=365):
                                clubs_inscrit.append((result, 2))
                            elif date.today() - result.date_de_debut > timedelta(days=350):
                                clubs_inscrit.append((result, 1))
                            else:
                                clubs_inscrit.append((result, 0))
        else:
            with db.connect() as conn:
                with conn.cursor() as cur:
                    role = "demande_participation_tournoi_aj.id_"+session['profil'][2]
                    demande = f'SELECT code_createur, nom, idTournoi FROM Tournoi JOIN Club ON Club.code=Tournoi.code_createur WHERE idTournoi not in (SELECT Tournoi.idTournoi FROM Tournoi JOIN demande_participation_tournoi_aj ON demande_participation_tournoi_aj.idTournoi=Tournoi.idTournoi WHERE {role} = %s);'
                    cur.execute(demande, (int(session['profil'][3]),))
                    tournoi = cur.fetchall()

        return render_template("profil.html", profil_con=profil_connexion, profil=session['profil'], maitre=combattant_maitre_arme, discipline=disciplines, demande=demandes, club=clubs, tournois=tournoi, demandes_tournoi=demandes_tournois, clubs_inscrits=clubs_inscrit, tournoicree=liste_t)
    return redirect(url_for("connexion"))

@app.route("/creation_club", methods=["POST"])
def creation_club():
    code_clubs = get_code_clubs()
    code =  request.form.get("code")
    if code in code_clubs:
        flash('Le code du club indiqué est déjà utilisé par un autre club.')
        return redirect(url_for("profil"))
    nom = request.form.get("nom")
    adresse = request.form.get("adresse")
    discipline = request.form.get("id_discipline")
    identifiant = request.form.get('id_maitre_arme')
    if (len(code) != 5) or (len(nom) > 60 or len(nom) < 1) or (len(adresse) > 100 or len(adresse) < 1) or (len(discipline) < 1):
        flash('*Veuillez à bien remplir de manière conforme chaque champs.')
        return redirect(url_for("profil"))
    style, nom_arme = request.form["id_discipline"].split("|")
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT id_discipline FROM Discipline NATURAL JOIN Arme WHERE nom_arme = %s AND style = %s;', (nom_arme, style))
            id_discipline = cur.fetchone()[0]
    # Ajouter le club
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO Club(code, nom, adresse, id_discipline) VALUES (%s, %s ,%s ,%s)", (code, nom, adresse, id_discipline))
    # Relier le club au maitre d'arme
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE Combattant SET code_maitre_arme = %s WHERE id_Combattant = %s;", (code, identifiant))
    return redirect(url_for("clubs"))

def get_code_clubs():
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT code FROM Club;')
            code_clubs = cur.fetchone()[0]
    return code_clubs
    
@app.route("/accepter_club", methods=["POST"])
def accepter_club():
    id_demande = request.form.get("id_demande")
    id_Combattant = request.form.get("id_Combattant")
    id_maitre_arme = request.form.get("id_maitre_arme")
    type_licence = request.form.get("type_licence")
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT code_maitre_arme FROM Combattant WHERE id_Combattant = %s;", (id_maitre_arme,))
            code_club = cur.fetchone()
    num_licence = randint(10**14, 10**15-1)
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO Inscrire(id_Combattant, code, num_licence, type_de_licence, date_de_debut) VALUES (%s, %s, %s ,%s ,%s)", (id_Combattant, code_club[0], num_licence, type_licence, date.today()))
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE demandes_adhesion SET statut = 'accepte' WHERE id_demande = %s;", (id_demande,))
    return redirect(url_for('profil'))

@app.route("/refuser_club", methods=["POST"])
def refuser_club():
    id_demande = request.form.get("id_demande")
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE demandes_adhesion SET statut = 'refuse' WHERE id_demande = %s;", (id_demande,))
    return redirect(url_for('profil'))

@app.route("/creation_tournoi", methods=["GET"])
def creation_tournoi():
    identifiant = request.args.get("identifiant")
    if identifiant is None:
        return redirect(url_for('connexion'))
    correspondance = {"A": "(Avantage à l'attaquant)", "D": "(Double point)", "N": "(Nul)"}
    types = []
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT type_arbitrage FROM Tournoi;")
            for result in cur:
                if (result[0][0], correspondance[result[0][0]]) not in types:
                    types.append((result[0][0], correspondance[result[0][0]]))

    # type de tournoi
    correspondance1 = {"S": "(Simple élimination)", "D": "(Double élimination)", "R": "(Round robin)"}
    types1 = []
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT type_tournoi FROM Tournoi;")
            for result in cur:
                if (result[0][0], correspondance1[result[0][0]]) not in types1:
                    types1.append((result[0][0], correspondance1[result[0][0]]))

    # Niveau de protection
    protection = []
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT niveau_protection FROM Tournoi;")
            for result in cur:
                if (str(result[0]) + "N") not in protection:
                    protection.append(str(result[0]) + "N")

    return render_template('creation_tournoi.html', profil=session['profil'], type=types, type1=types1, protection=protection, aujourdhui=date.today())

@app.route("/creer_tournoi", methods=["POST"])
def creer_tournoi():
    id_maitre_arme = request.form.get("id_maitre_arme")
    type_arbitrage = request.form.get("type_arbitrage")
    nb_participant = request.form.get("nombre_participant")
    type_tournoi = request.form.get("type_tournoi")
    cashprize = request.form.get("cashprize")
    frais_d_inscription = request.form.get("frais_d_inscription")
    niveau_protection = request.form.get("niveau_protection")
    adresse = request.form.get("adresse")
    date_tournoi = request.form.get("date_tournoi")
    cashprize, frais_d_inscription = tester_erreurs(cashprize, frais_d_inscription)
    if (date_tournoi < str(date.today()) or (len(adresse) > 100 or len(adresse) < 1) or (len(niveau_protection) < 1)
            or (len(type_tournoi) < 1) or (len(type_arbitrage) < 1) or (int(nb_participant) < 2 or int(nb_participant) > 25)
            or cashprize < 0 or frais_d_inscription < 0):
        flash('*Veuillez à bien remplir de manière conforme chaque champs.')
        return redirect(url_for("creation_tournoi", identifiant=id_maitre_arme))
    niveau_protection = niveau_protection[:-1]
    # Code du club créateur
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute(f'SELECT code_maitre_arme FROM Combattant WHERE id_combattant = {id_maitre_arme};')
            code_createur = cur.fetchone()
    # Id de l'arme
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute(f'SELECT id_Arme FROM Discipline NATURAL JOIN Club JOIN Combattant ON Club.code = Combattant.code_maitre_arme WHERE id_combattant = {id_maitre_arme};')
            id_arme = cur.fetchone()
    # Chercher une clé idTournoi disponible
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT idTournoi FROM Tournoi ORDER BY idTournoi DESC LIMIT 1;')
            idTournoi = cur.fetchone()
    # Ajouter le tournoi
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO Tournoi(idTournoi, type_arbitrage, nb_limite_participants, type_tournoi, cashprize, frais_d_inscription, niveau_protection, lieu, date, code_createur, id_Arme) VALUES (%s, %s, %s ,%s ,%s, %s, %s ,%s ,%s, %s, %s)", (idTournoi[0] + 1, type_arbitrage, nb_participant, type_tournoi, cashprize, frais_d_inscription, niveau_protection, adresse, date_tournoi, code_createur, id_arme))

    return redirect(url_for('tournoi'))

def tester_erreurs(cashprize, frais_d_inscription):
    """
    Permet de mettre cashprize et frais_d_insciption sous la bonne forme (au cas où il est écrit '50€')
    """
    try:
        cashprize = int(cashprize)
    except ValueError:
        try:
            cashprize = int(cashprize[:-1])
        except ValueError:
            cashprize = -1
    try:
        frais_d_inscription = int(frais_d_inscription)
    except ValueError:
        try:
            frais_d_inscription = int(frais_d_inscription[:-1])
        except ValueError:
            frais_d_inscription = -1
    return cashprize, frais_d_inscription

@app.route("/deconnexion")
def deconnexion():
    session.pop("profil")
    return redirect(url_for("accueil"))

@app.route("/modifier_profil", methods=["GET"])
def modifier_profil():
    identifiant = request.args.get("identifiant")
    if identifiant is None:
        return redirect(url_for('connexion'))
    role = request.args.get("role")
    with db.connect() as conn:
        with conn.cursor() as cur:
            id_role = "id_"+role
            demande = f"SELECT * FROM {session['profil'][2]} WHERE {id_role} = {identifiant};"
            cur.execute(demande)
            resultat = cur.fetchone()

    sexes = []
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT sexe FROM Combattant;")
            for result in cur:
                if result not in sexes and result[0] != resultat[4]:
                    sexes.append(result)

    return render_template("modifier_profil.html", profil=session['profil'], choix=sexes, defaut=resultat)

@app.route("/modifier_motdepasse", methods=["GET"])
def modifier_motdepasse():
    identifiant = request.args.get("identifiant")
    if identifiant is None:
        return redirect(url_for('connexion'))
    return render_template("modifier_mdp.html", profil=session['profil'])

@app.route("/modification_mdp", methods=["POST"])
def modification_mdp():
    role = request.form.get("role")
    id_role = "id_"+role
    identifiant = request.form.get("identifiant")
    oldmdp = request.form.get("oldpwd")
    newmdp = request.form.get("newpwd")
    newmdp2 = request.form.get("newpwd2")
    if (newmdp != newmdp2):
        flash("Veuillez rentrer le meme mot de passe dans la confirmation")
        return redirect(url_for("modifier_motdepasse"))
    with db.connect() as conn:
        with conn.cursor() as cur:
            demande = f"SELECT hash_mdp FROM {role} WHERE {id_role} = %s;"
            cur.execute(demande, (identifiant,))
            passverif = cur.fetchone()
            passverif = passverif[0]
        if not password_ctx.verify(oldmdp, passverif) :
            flash("Mot de passe incorrect")
            return redirect(url_for("modifier_motdepasse"))
        with conn.cursor() as cur2:
            hashnew = password_ctx.hash(newmdp)
            demande = f'UPDATE {role} SET hash_mdp = %s WHERE {id_role} = %s'
            cur2.execute(demande, (hashnew, identifiant,))
    flash("Mot de passe modifié")
    return redirect(url_for('profil'))

@app.route("/modification_profil", methods=["POST"])
def modification_profil():
    role = request.form.get("role")
    id_role = "id_"+role
    identifiant = request.form.get("identifiant")
    nom = request.form.get("nom")
    prenom = request.form.get("Prenom")
    date_naissance = request.form.get("date_naissance")
    sexe = request.form.get("Sexe")
    sexes = []
    with db.connect() as conn:
        with conn.cursor() as cur:
            demande = f"SELECT sexe FROM {role};"
            cur.execute(demande)
            for result in cur:
                if result not in sexes:
                    sexes.append(result)
    sexes1 = []
    for i in range(len(sexes)):
        sexes1.append(sexes[i][0])

    if ((len(nom) < 1 or len(nom) > 60) or (len(prenom) < 1 or len(prenom) > 30) or
            date_naissance > str(date.today()) or sexe not in sexes1):
        flash('*Veuillez à bien remplir de manière conforme chaque champs.')
        return redirect(url_for('modifier_profil', role=role, identifiant=identifiant))

    with db.connect() as conn:
        with conn.cursor() as cur:
            demande = f'UPDATE {role} SET nom = %s, prenom = %s, date_de_naissance = %s, sexe = %s WHERE {id_role} = %s;'
            cur.execute(demande, (nom, prenom, date_naissance, sexe, identifiant))

    session["profil"] = (True, prenom + " " + nom, role.capitalize(), identifiant)
    return redirect(url_for('profil'))

@app.route("/rejoindre_club", methods=['POST'])
def rejoindre_club():
    code = request.form.get("code")
    nom = request.form.get("nom")
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT type_de_licence FROM Inscrire;")
            types = []
            for result in cur:
                if (result, "Tournoi") not in types and (result, "Entrainement") not in types:
                    if result[0] == "T":
                        types.append((result, "Tournoi"))
                    else:
                        types.append((result, "Entrainement"))
    return render_template("postuler_club.html", profil=session['profil'], nom=nom, code=code, types_l=types)

@app.route("/envoyer_demande", methods=['POST'])
def envoyer_demande():
    code = request.form.get("code")
    id_combattant = request.form.get("id_combattant")
    message = request.form.get("message")
    nom, prenom = request.form["nom_prenom"].split(" ")
    licence = request.form.get("licence")
    if len(licence) < 1:
        return redirect(url_for('profil'))
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT id_demande FROM demandes_adhesion ORDER BY id_demande DESC LIMIT 1;')
            nb = cur.fetchone()
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO demandes_adhesion(id_demande, id_combattant, nom, prenom, message_de_demande, code_club, type_de_licence) VALUES (%s, %s ,%s ,%s ,%s ,%s, %s)", (nb[0] + 1, id_combattant, nom, prenom, message, code, licence))

    return redirect(url_for('profil'))

@app.route("/postuler_tournoi", methods=['POST'])
def postuler_tournoi():
    idTournoi = request.form.get("idTournoi")
    return render_template("postuler_tournoi.html", profil=session['profil'], code=idTournoi)

@app.route("/envoyer_demande_tournoi", methods=['POST'])
def envoyer_demande_tournoi():
    idTournoi = request.form.get("idTournoi")
    message = request.form.get("message")
    if session['profil'][2] == 'Juge':
        id_Juge = session['profil'][3]
        id_Arbitre = None
    else:
        id_Juge = None
        id_Arbitre = session['profil'][3]
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT id_demande FROM demande_participation_tournoi_aj ORDER BY id_demande DESC LIMIT 1;')
            nb = cur.fetchone()
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO demande_participation_tournoi_aj(id_demande, idtournoi, id_juge, id_Arbitre, message_de_demande) VALUES (%s, %s ,%s ,%s ,%s)", (nb[0] + 1, idTournoi, id_Juge, id_Arbitre, message))

    return redirect(url_for('profil'))

@app.route("/modif_tournoi", methods=['POST', 'GET'])
def modif_tournoi():
    if request.method == 'POST':
        idtour = request.form.get("tournoi")
    else:
        idtour = request.args.get("tournoi")
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT Duel.id_duel, c1.id_combattant AS id1, c1.score AS score1, c2.score AS score2, c2.id_combattant AS id2, id_arbitre FROM Duel JOIN combat AS c1 ON Duel.id_duel = c1.id_duel JOIN combat AS c2 ON Duel.id_duel = c2.id_duel AND c1.id_combattant < c2.id_combattant WHERE idtournoi = %s;", (idtour,))
            liste_d = []
            for result in cur:
                d = []
                for i in range(1,6):
                    d.append(result[i])
                with conn.cursor() as cur2:
                    cur2.execute("SELECT id_juge FROM juge_les_combats WHERE id_duel = %s", (result[0],))
                    lst_result = cur2.fetchall()
                    liste_a = []
                    for i in lst_result:
                        liste_a.append(str(i[0]))
                jg = ','.join(liste_a)
                d.append(jg)
                liste_d.append(d)
        with conn.cursor() as cur:
            cur.execute("SELECT DISTINCT id_combattant, nom, prenom FROM participe NATURAL JOIN combattant WHERE idtournoi = %s;", (idtour,))
            list_p = []
            for result in cur:
                list_p.append((result[0], str(result[0]) + ' - ' + result[1] + ' ' + result[2]))
        with conn.cursor() as cur:
            cur.execute("SELECT id_arbitre, nom, prenom FROM (SELECT * FROM demande_participation_tournoi_aj WHERE id_arbitre IS NOT NULL) NATURAL JOIN Arbitre WHERE idtournoi = %s AND statut = 'accepte';", (idtour,))
            list_a = []
            for result in cur:
                list_a.append((result[0], str(result[0]) + ' - ' + result[1] + ' ' + result[2]))
            print(list_a)
        with conn.cursor() as cur:
            cur.execute("SELECT id_juge, nom, prenom FROM (SELECT * FROM demande_participation_tournoi_aj WHERE id_juge IS NOT NULL) NATURAL JOIN Juge WHERE idtournoi = %s AND statut = 'accepte';", (idtour,))
            list_j = []
            for result in cur:
                list_j.append((result[0], str(result[0]) + ' - ' + result[1] + ' ' + result[2]))
            print(list_j)
    return render_template("add_duel.html", profil=session['profil'], listeduels = liste_d, participants = list_p, arbitres = list_a, juges = list_j, tournoi = idtour)

def clean_redondance(liste):
    newliste = []
    for l in liste:
        if not (l in newliste):
            newliste.append(l)
    return newliste

@app.route("/ajout_duel", methods=['POST'])
def ajout_duel():
    opp1 = request.form.get("adv1")
    score1 = request.form.get("score1")
    score2 = request.form.get("score2")
    opp2 = request.form.get("adv2")
    referee = request.form.get("arb")
    idtour = request.form.get("tournoi")
    juges = []
    for i in range(1,5):
        juges.append(request.form.get("jug"+str(i)))
    if (opp1 == "" or opp2 == "" or referee == "" or "" in juges):
        flash("Un champ est manquant")
        return redirect(url_for("modif_tournoi", tournoi=idtour))
    if opp1 == opp2 or verifier_juges(juges):
        flash("Veuillez remplir le formulaire de manière cohérente avec une personne différente par choix")
        return redirect(url_for("modif_tournoi", tournoi=idtour))
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT max(id_duel) FROM duel")
            maxduel = cur.fetchone()
            maxduel = int(maxduel[0]) + 1
        with conn.cursor() as cur:
            cur.execute("INSERT INTO duel VALUES (%s,%s,%s)", (maxduel,referee,idtour))
        with conn.cursor() as cur:
            cur.execute("INSERT INTO combat VALUES (%s,%s,%s)", (opp1, maxduel, score1))
        with conn.cursor() as cur:
            cur.execute("INSERT INTO combat VALUES (%s,%s,%s)", (opp2, maxduel, score2))
        juges = clean_redondance(juges)
        for juge in juges:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO juge_les_combats VALUES (%s,%s)",(maxduel, juge))
    return redirect(url_for("profil"))

def verifier_juges(juges):
    for i in range(len(juges)):
        for j in range(i, len(juges)):
            if juges[i] == juges[j]:
                return True
    return False

@app.route("/accepter_tournoi", methods=['POST'])
def accepter_tournoi():
    id_demande = request.form.get("id_demande")
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE demande_participation_tournoi_aj SET statut = 'accepte' WHERE id_demande = %s;", (id_demande,))
    return redirect(url_for('profil'))

@app.route("/refuser_tournoi", methods=['POST'])
def refuser_tournoi():
    id_demande = request.form.get("id_demande")
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE demande_participation_tournoi_aj SET statut = 'refuse' WHERE id_demande = %s;", (id_demande,))
    return redirect(url_for('profil'))

@app.route("/renouveler_licence", methods=['POST'])
def renouveler_licence():
    code = request.form.get("code")
    valeur_renouvelement = request.form.get("valeur_renouvelement")
    id_Combattant = request.form.get("id_Combattant")
    type_licence = request.form.get("type_licence")
    num_licence = request.form.get("num_licence")
    if valeur_renouvelement == '2':
        # Supprimer la licence puis en remettre une avec un code différent car périmée
        with db.connect() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM Inscrire WHERE id_Combattant = %s AND code = %s;", (id_Combattant, code))
        num_licence = randint(10**14, 10**15-1)
        with db.connect() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO Inscrire(id_Combattant, code, num_licence, type_de_licence, date_de_debut) VALUES (%s, %s, %s ,%s ,%s)", (id_Combattant, code, num_licence, type_licence, date.today()))
    else:
        # Renouveler la licence le même code de licence
        with db.connect() as conn:
            with conn.cursor() as cur:
                cur.execute("UPDATE Inscrire SET date_de_debut = %s WHERE id_Combattant = %s AND code = %s;", (date.today(), id_Combattant, code))
    return redirect(url_for('profil'))

if __name__ == '__main__':
    app.run()
