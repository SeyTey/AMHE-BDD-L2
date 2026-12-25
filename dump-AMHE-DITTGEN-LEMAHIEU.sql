SET client_min_messages TO WARNING;
DROP TABLE IF EXISTS Arme CASCADE;
DROP TABLE IF EXISTS Discipline CASCADE;
DROP TABLE IF EXISTS Arbitre CASCADE;
DROP TABLE IF EXISTS Club CASCADE;
DROP TABLE IF EXISTS Combattant CASCADE;
DROP TABLE IF EXISTS Tournoi CASCADE;
DROP TABLE IF EXISTS Duel CASCADE;
DROP TABLE IF EXISTS Combat CASCADE;
DROP TABLE IF EXISTS Juge CASCADE;
DROP TABLE IF EXISTS Juge_les_combats CASCADE;
DROP TABLE IF EXISTS Participe CASCADE;
DROP TABLE IF EXISTS Inscrire CASCADE;
DROP TABLE IF EXISTS demandes_adhesion CASCADE;
DROP TABLE IF EXISTS demande_participation_tournoi_aj CASCADE;


CREATE TABLE Arbitre (
  PRIMARY KEY (id_Arbitre),
  id_Arbitre        serial,
  nom               VARCHAR(30),
  prenom            VARCHAR(30),
  date_de_naissance date,
  sexe              CHAR(1),
  hash_mdp          char(60) NOT NULL
);

CREATE TABLE Club (
  PRIMARY KEY (code),
  code          char(5),
  nom           VARCHAR(60),
  adresse       VARCHAR(100),
  id_discipline int NOT NULL
);

CREATE TABLE Combattant (
  PRIMARY KEY (id_Combattant),
  id_Combattant     serial,
  nom               VARCHAR(30),
  prenom            VARCHAR(30),
  date_de_naissance date,
  sexe              CHAR(1),
  code_maitre_arme  char(5) REFERENCES Club(code) NULL,
  hash_mdp          varchar(100) NOT NULL
);

CREATE TABLE Discipline (
  PRIMARY KEY (id_discipline),
  id_discipline serial,
  style         VARCHAR(20),
  id_Arme       int NOT NULL
);

CREATE TABLE Arme(
  PRIMARY KEY (id_Arme),
  id_Arme serial,
  nom_arme varchar(15)
);

CREATE TABLE Duel (
  PRIMARY KEY (id_duel),
  id_duel    serial,
  id_Arbitre int NOT NULL,
  idtournoi  int NOT NULL
);

CREATE TABLE Combat (
  PRIMARY KEY (id_Combattant, id_duel),
  id_Combattant int REFERENCES Combattant(id_Combattant),
  id_duel       int REFERENCES Duel(id_Duel),
  score         int
);

CREATE TABLE Inscrire (
  PRIMARY KEY (id_Combattant, code),
  id_Combattant   int,
  code            CHAR(5),
  num_licence     char(15) UNIQUE,
  type_de_licence CHAR(1),
  date_de_debut   date
);

CREATE TABLE Juge (
  PRIMARY KEY (id_Juge),
  id_Juge           serial,
  nom               VARCHAR(30),
  prenom            VARCHAR(30),
  date_de_naissance date,
  sexe              CHAR(1),
  hash_mdp          char(60) NOT NULL
);

CREATE TABLE Juge_les_combats (
  PRIMARY KEY (id_duel, id_Juge),
  id_duel int,
  id_Juge int
);

CREATE TABLE Participe (
  PRIMARY KEY (id_Combattant, idtournoi),
  id_Combattant int,
  idtournoi     int
);

CREATE TABLE Tournoi (
  PRIMARY KEY (idtournoi),
  idtournoi              serial,
  type_arbitrage         char(1),
  nb_limite_participants int,
  type_tournoi           char(1),
  cashprize              int,
  frais_d_inscription    int,
  niveau_protection      int,
  lieu                   varchar(100),
  date                   date,
  code_createur          char(5) NOT NULL,
  id_Arme                int NOT NULL
);

CREATE TABLE demandes_adhesion(
  PRIMARY KEY (id_demande),
  id_demande             serial,
  id_Combattant          int NOT NULL,
  nom                    VARCHAR(30) NOT NULL,
  prenom                 VARCHAR(30) NOT NULL,
  message_de_demande     VARCHAR(500) NOT NULL,
  code_club              CHAR(5) NOT NULL,
  date_demande           date DEFAULT NOW(),
  type_de_licence        char(1) DEFAULT 'T',
  statut                 VARCHAR(10) DEFAULT 'en attente'
);

CREATE TABLE demande_participation_tournoi_aj( -- aj = abritre,juge
  PRIMARY KEY (id_demande),
  id_demande             serial,
  idtournoi              int NOT NULL,
  id_Juge                INT NULL,
  id_Arbitre             INT NULL,
  message_de_demande     VARCHAR(500),
  date_demande           date DEFAULT NOW(),
  statut                 VARCHAR(10) DEFAULT 'en attente'
);

ALTER TABLE demande_participation_tournoi_aj ADD FOREIGN KEY (idtournoi) REFERENCES Tournoi (idtournoi) ON DELETE CASCADE;
ALTER TABLE demande_participation_tournoi_aj ADD FOREIGN KEY (id_Juge) REFERENCES Juge (id_Juge) ON DELETE CASCADE;
ALTER TABLE demande_participation_tournoi_aj ADD FOREIGN KEY (id_Arbitre) REFERENCES Arbitre (id_Arbitre) ON DELETE CASCADE;
ALTER TABLE demande_participation_tournoi_aj ADD CONSTRAINT check_juge_ou_arbitre CHECK ((id_Juge IS NOT NULL AND id_Arbitre IS NULL) OR (id_Juge IS NULL AND id_Arbitre IS NOT NULL));

ALTER TABLE demandes_adhesion ADD FOREIGN KEY (id_Combattant) REFERENCES Combattant (id_Combattant) ON DELETE CASCADE;
ALTER TABLE demandes_adhesion ADD FOREIGN KEY (code_club) REFERENCES Club (code) ON DELETE CASCADE;

ALTER TABLE Club ADD FOREIGN KEY (id_discipline) REFERENCES Discipline (id_discipline);

--ALTER TABLE Combat ADD FOREIGN KEY (id_duel) REFERENCES Duel (id_duel);
--ALTER TABLE Combat ADD FOREIGN KEY (id_Combattant) REFERENCES Combattant (id_Combattant);
ALTER TABLE Combattant ADD FOREIGN KEY (code_maitre_arme) REFERENCES Club (code) ON DELETE SET NULL;

ALTER TABLE Discipline ADD FOREIGN KEY (id_Arme) REFERENCES Arme (id_Arme) ON DELETE RESTRICT;

ALTER TABLE Duel ADD FOREIGN KEY (idtournoi) REFERENCES Tournoi (idtournoi) ON DELETE CASCADE;
ALTER TABLE Duel ADD FOREIGN KEY (id_Arbitre) REFERENCES Arbitre (id_Arbitre) ON DELETE RESTRICT;

ALTER TABLE Inscrire ADD FOREIGN KEY (code) REFERENCES Club (code) ON DELETE RESTRICT;
ALTER TABLE Inscrire ADD FOREIGN KEY (id_Combattant) REFERENCES Combattant (id_Combattant) ON DELETE CASCADE;

ALTER TABLE Juge_les_combats ADD FOREIGN KEY (id_Juge) REFERENCES Juge (id_Juge) ON DELETE CASCADE;
ALTER TABLE Juge_les_combats ADD FOREIGN KEY (id_duel) REFERENCES Duel (id_duel) ON DELETE CASCADE;

ALTER TABLE Participe ADD FOREIGN KEY (idtournoi) REFERENCES Tournoi (idtournoi) ON DELETE CASCADE;
ALTER TABLE Participe ADD FOREIGN KEY (id_Combattant) REFERENCES Combattant (id_Combattant) ON DELETE CASCADE;

ALTER TABLE Tournoi ADD FOREIGN KEY (code_createur) REFERENCES Club (code) ON DELETE SET NULL;
ALTER TABLE Tournoi ADD FOREIGN KEY (id_Arme) REFERENCES Arme (id_Arme) ON DELETE RESTRICT;

-- Insertion de données pour la table Arbitre :

INSERT INTO Arbitre (id_Arbitre, nom, prenom, date_de_naissance, sexe, hash_mdp) VALUES
(1,'Bond','James','1967-10-10','M', '$2b$12$iB96AEnny2RmVh/0KrjCOecfFWkg7wt3C.doJHS4bOl.v9t1LJw9i'),
(2,'Leia','Princess','1412-11-10','F', '$2b$12$4Qtxja9JYYJWfcQAZhRxou4SNCJ7xPERcl7/hRKrIQAlnxmzEhwMa'),
(3,'Grande','Ariana','1968-10-10','F', '$2b$12$b8GwPRi2mqohyiHp9qyCD.J6A6fM1uVM978QC1Ya/cUJ3QXpnRAzO'),
(4,'Khadhri','Lina','2005-10-10','F', '$2b$12$Aj9sSbOuilsg8g7Bb.HNf.d44plt6xhrTjAzZ9qBDBnsnteCGdlrS'),
(5,'Kuntz','Nathan','2007-11-10','M', '$2b$12$iOUhE3/TLlFWbHx6poO7A.SdPuEaX0F.5mG.ZYa9oxBpiZOT.xbh6');

-- Insertion de données pour la table Arme :

INSERT INTO Arme (id_arme, nom_arme) VALUES
(1, 'Epee longue'),
(2, 'Dague'),
(3, 'Epee et Dague'),
(4, 'Epee bocle');

-- Insertion de données pour la table Discipline :

INSERT INTO Discipline (id_discipline, id_arme, style) VALUES
(1,1,'Johannes Lichtenauer'),
(2,1,'Fiore del Liberi'),
(3,1,'Joachim Meyer'),
(4,2,'Fiore del Liberi'),
(5,3,'Albrecht Dûrer'),
(6,4,'Johannes Lichtenauer');

-- Insertion de données pour la table Club :

INSERT INTO Club (code, nom, adresse, id_discipline) VALUES
('ABCD5','PSG','1_rue_Gustave_Eiffel', 5),
('ZYXW1','Real de Madrid','2_rue_Gustave_Eiffel', 4),
('USA50','White House', '1600_Pennsylvania_Ave_NW', 2),
('TROLL','Meme club', '3_rue_Gustave_Eiffel', 1);

-- Insertion de données pour la table Combattant :

INSERT INTO Combattant (id_Combattant, nom, prenom, date_de_naissance, sexe, code_maitre_arme, hash_mdp) VALUES
(1,'Khadhri','Lina','2005-10-10','F','ABCD5', '$2b$12$Ibh8rqpb/tonVIUhBGgkauAlUf4Tm5R.tzVSnPEq0s2lNwC0iRkqK'),
(2,'Kunz','Nathan','2007-11-10','M', NULL, '$2b$12$YvJiswJbtg1FeYauYc0caeF1Rt4YEDvLPAAhJUNdOmCOWpKTyzBUW'),
(3,'Mbappe','Kylian','1998-12-20','M','ZYXW1', '$2b$12$LZ.9wumeVucZNVHgqIX2/O0P2A6mMQ8Al83MawUOfS9t1xnZ2RjWK'),
(4,'Dembele','Ousmane','1997-05-15','M', NULL, '$2b$12$85a7m/G0AjywF03Hd63AX.nXSfPCAY1BgBZMG3hvVS7nrGioE1bum'),
(5,'Bellingham','Jude','2007-11-10','M', NULL, '$2b$12$8LCb.Vz8q6FUL2U9RGsaL.4eRvwTL9qQJzl/JnEgAxTHoWNT5lgsy'),
(6,'Trump','Donald','1946-06-14','M', 'USA50', '$2b$12$TchAxd2/V0QT.eqNIMUdtOBG70HTQbXChPKoqxRyYAJ6jkVzbBkaC'),
(7,'Obama','Michelle','1967-01-17','F', NULL, '$2b$12$XmDJUE2kfHInW7ChBiuStOpD5CrfTkQdPoHtiNygN0BbVIUH74dNm'),
(8,'Harris','Kamala','1964-10-20','F', NULL, '$2b$12$YgjzKb8nJkBmw9eVJzn.nuxxHIdjvThG/ujS8Bep1wjcp.N.DFLbq'),
(9,'Astley','Rick','1966-02-06','M', 'TROLL', '$2b$12$dyySCB98UDWG6MZbpmVEK.LTtlDLdGExan4ztpWo/Rah0o5EsLSO.'),
(10,'Kile','John','1999-12-31','M',NULL, '$2b$12$EoEEN8e9yiVC5FCzw0pnUuwBpRV1uwJxmXxEdVlECRtFvt6UBpKd.'),
(11,'Neves','Joao','2004-09-27','M',NULL, '$2b$12$1N/RdU/A3lGFxnk35vz51u3N2nKMmd67df7oGG6finvzFHfTBUwZC');

-- Insertion de données pour la table Juge :

INSERT INTO Juge (id_Juge, nom, prenom, date_de_naissance, sexe, hash_mdp) VALUES
(1,'Macron','Emmanuel','1967-10-10','M', '$2b$12$Toypd0v1FJQKjpMrB.B/ve/1Pfghc3qFNJkorbm7OswXZGK2BWqtW'),
(2,'Cherki','Rayan','2003-08-17','M', '$2b$12$mknAvOFb2bAo9KcTEiqs9uFkNUvY/cY5nQufwqAmE.ojUIgFY7vN6'),
(3,'Grande','Ariana','1993-06-26','F', '$2b$12$F7L3nnbvTCJlmBO4EukDs.ck3O/XFQr7T.I4k/S2PoxXjAQjW/JNu'),
(4,'Mekki','Nesma','2006-01-12','F', '$2b$12$mhYFjRaPWhJsxg7lCvCUP.HQHtIa14iqnkoap/neKglvUXWzssyE.'),
(5,'Eilish','Billie','2001-12-18','F', '$2b$12$oUcegIJw6ioI33NA3v7b..dkCA6gSxEz4rzBZj6XVq3i68dtZRjK6'),
(6,'Carpenter','Sabrina','1999-05-11','F', '$2b$12$3/DsFmHH/9vJPmPIkRN0kOnOVupHpA7xTyo5IIq4dL1KzsHPRrfdu');

INSERT INTO Tournoi (idTournoi, type_arbitrage, nb_limite_participants,
                     type_tournoi, cashprize, frais_d_inscription,
                     niveau_protection, lieu, code_createur, id_Arme) VALUES
(1, 'A', 10, 'R', 500, 15, 350, 'Parc_des_Princes', 'ABCD5', 3),
(2, 'D', 30, 'S', 5, 15, 800, 'Stade_de_France', 'ZYXW1', 1),
(3, 'N', 6, 'D', 5000, 1500, 800, 'Copernic_2B200', 'ZYXW1', 2),
(4, 'D', 2, 'R', 150, 15, 350, 'Océan_Atlantique', 'ABCD5', 3);

INSERT INTO Duel (id_duel, id_Arbitre, idtournoi) VALUES
(1, 2, 1),
(2, 1, 2),
(3, 1, 2),
(4, 2, 1),
(5, 5, 3),
(6, 4, 3),
(7, 3, 2),
(8, 3, 2),
(9, 5, 4),
(10, 5, 3),
(11, 4, 4),
(12, 3, 2);

INSERT INTO Combat (id_Combattant, id_Duel, score) VALUES
-- Duel 1
(1, 1, 10),
(4, 1, 5),
-- Duel 2
(9, 2, 30),
(6, 2, 5),
-- Duel 3
(8, 3, 20),
(7, 3, 0),
-- Duel 4
(1, 4, 5),
(11, 4, 15),
-- Duel 5
(2, 5, 12),
(3, 5, 8),
-- Duel 6
(3, 6, 18),
(4, 6, 14),
-- Duel 7
(6, 7, 22),
(7, 7, 17),
-- Duel 8
(8, 8, 11),
(9, 8, 13),
-- Duel 9
(11, 9, 19),
(4, 9, 21),
-- Duel 10
(2, 10, 16),
(3, 10, 20),
-- Duel 11
(4, 11, 29),
(11, 11, 20),
-- Duel 12
(8, 12, 14),
(6, 12, 12);

INSERT INTO Juge_les_combats (id_Duel, id_Juge) VALUES
(1, 1),
(1, 2),
(1, 3),
(1, 4), -- Juges qui regardent le duel n°1
(2, 1),
(2, 5),
(2, 3),
(2, 4), -- Juges qui regardent le duel n°2
(3, 1),
(3, 2),
(3, 5),
(3, 4), -- Juges qui regardent le duel n°3
(4, 3),
(4, 5),
(4, 2),
(4, 4), -- Juges qui regardent le duel n°4
(5, 2),
(5, 6),
(5, 3),
(5, 1), -- Juges qui regardent le duel n°5
(6, 1),
(6, 2),
(6, 3),
(6, 4), -- Juges qui regardent le duel n°6
(7, 5),
(7, 2),
(7, 3),
(7, 4), -- Juges qui regardent le duel n°7
(8, 6),
(8, 2),
(8, 5),
(8, 4), -- Juges qui regardent le duel n°8
(9, 1),
(9, 6),
(9, 3),
(9, 4), -- Juges qui regardent le duel n°9
(10, 6),
(10, 5),
(10, 3),
(10, 4), -- Juges qui regardent le duel n°10
(11, 1),
(11, 5),
(11, 3),
(11, 6), -- Juges qui regardent le duel n°11
(12, 6),
(12, 2),
(12, 5),
(12, 4); -- Juges qui regardent le duel n°12

INSERT INTO Participe (id_Combattant, idtournoi) VALUES
(1, 1),
(2, 3),
(3, 3),
(4, 1),
(4, 3),
(4, 4),
(6, 2),
(7, 2),
(8, 2),
(9, 2),
(11, 1),
(11, 4);

INSERT INTO Inscrire(id_Combattant, code, num_licence, type_de_licence, date_de_debut) VALUES
(1, 'ABCD5', '672653750146975', 'T', '2025-11-06'),
(1, 'ZYXW1', '674653750146975', 'T', '2023-11-06'),
(2, 'ZYXW1', '967384250741688', 'T', '2024-12-19'),
(3, 'ZYXW1', '430014527579865', 'T', '2024-12-29'),
(4, 'ABCD5', '975213045786425', 'T', '2024-12-15'),
(4, 'ZYXW1', '845432468788625', 'T', '2024-12-28'),
(5, 'ZYXW1', '756278496310257', 'E', '2025-01-02'),
(6, 'USA50', '450163213515885', 'T', '2025-04-02'),
(7, 'USA50', '450427573515885', 'T', '2025-05-02'),
(8, 'USA50', '455875724578578', 'T', '2025-04-03'),
(9, 'TROLL', '587578521351585', 'T', '2025-07-05'),
(9, 'USA50', '542875275575785', 'E', '2025-02-13'),
(11, 'ABCD5', '754132976558843', 'T', '2024-12-01');

INSERT INTO demandes_adhesion(id_demande, id_combattant, nom, prenom, message_de_demande, code_club, type_de_licence, statut) VALUES
(1, 8, 'Kamala', 'Harris', 'Bonjour, je souhaiterais rejoindre le club PSG.', 'ABCD5', 'E', 'en attente'),
(2, 10, 'Kile', 'John', 'Bonjour.', 'ABCD5', 'T', 'en attente'),
(3, 7, 'Obama', 'Michelle', 'Je souhaite m inscrire au club pour progresser.', 'ABCD5', 'E', 'en attente'),
(4, 5, 'Bellingham', 'Jude', 'Je suis motivé et disponible pour les entraînements.', 'ZYXW1', 'T', 'accepte'),
(5, 7, 'Obama', 'Michelle', 'J aimerais rejoindre le club White House.', 'USA50', 'T', 'refuse');

INSERT INTO demande_participation_tournoi_aj(id_demande, idtournoi, id_juge, id_Arbitre, message_de_demande, statut) VALUES
(1, 4, 3, NULL, 'Disponible toute la journée', 'en attente'),
(2, 4, NULL, 5, 'Expérience en tournois nationaux', 'en attente'),
(3, 4, NULL, 1, 'Expériences en tournois nationaux', 'en attente'),
(4, 4, 1, NULL, 'Dispo', 'en attente'),
(6, 4, 2, NULL, 'Dispo', 'en attente'),
(7, 4, 4, NULL, 'Dispo', 'en attente'),
(5, 2, 2, NULL, 'Disponible', 'en attente');

CREATE VIEW vue_duels_gagnes AS
SELECT c1.id_duel, c1.id_Combattant FROM Combat AS c1
WHERE c1.score = (
  SELECT MAX(c2.score) FROM Combat AS c2
  WHERE c1.id_duel = c2.id_duel
);

CREATE VIEW vue_duels_perdus AS
SELECT c1.id_duel, c1.id_Combattant FROM Combat AS c1
WHERE c1.score < (
  SELECT MAX(c2.score) FROM Combat AS c2
  WHERE c1.id_duel = c2.id_duel
);

CREATE VIEW vue_meilleurs_combattants AS
SELECT p.prenom, p.nom, c.id_Combattant, COUNT(DISTINCT vg.id_duel) AS duels_gagnes, COUNT(DISTINCT vp.id_duel) AS duels_perdus FROM Combat AS c
LEFT JOIN vue_duels_gagnes AS vg
  ON c.id_Combattant = vg.id_Combattant
LEFT JOIN vue_duels_perdus AS vp
  ON c.id_Combattant = vp.id_Combattant
JOIN Combattant AS p ON p.id_Combattant = c.id_Combattant
GROUP BY c.id_Combattant, p.prenom, p.nom
ORDER BY duels_gagnes DESC
LIMIT 8;

CREATE VIEW vue_meilleurs_juges AS 
SELECT j.id_Juge, j.nom, j.prenom, COUNT(*) as Duel_juges FROM Combat AS c
NATURAL JOIN Duel
NATURAL JOIN Juge_les_combats
NATURAL JOIN Juge AS j
GROUP BY j.id_Juge, j.nom
ORDER BY Duel_juges DESC
LIMIT 6;

CREATE VIEW vue_meilleurs_arbitres AS 
SELECT a.id_Arbitre, a.nom, a.prenom, COUNT(*) FROM Combat AS c
NATURAL JOIN Duel
NATURAL JOIN Arbitre AS a
GROUP BY a.id_Arbitre, a.nom
LIMIT 2;