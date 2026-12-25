from passlib.context import CryptContext

password_ctx = CryptContext(schemes=['bcrypt'])
lst = [ ## Combattants
("Lina Khadhri", "cherki123"),
("Nathan Kuntz", "BonjourMaisNonMerci."),
("Kylian Mbappe", "Kylian"),
("Ousmane Dembele", "Ousmane"),
("Jude Bellingham", "Jude"),
("Donald trump", "Donald"),
("Michelle Obama", "Michelle"),
("Kamala Harris", "Kamala"),
("Rick Astley", "Rick"),
("John Kile", "John"),
("Joao Neves" , "Joao")
]

lst1 = [ ## Juges
("Emmanuel Macron", "Emmanuel"),
("Rayan Cherki", "Rayan"),
("Ariana Grande", "Ariana"),
("Nesma Mekki", "Nesma"),
("Billie Eilish", "Billie"),
("Sabrina Carpenter", "Sabrina")
]


lst2 = [ ## Arbitres
("James Bond", "James"),
("Pricess Leia", "Pricess"),
("Ariana Grande", "Ariana"),
("Lina Khadhri", "cherki123"),
("Nathan Kuntz", "BonjourMaisNonMerci")
]

with open("txt.txt", 'w') as txt:
    for a in lst2:
        mdp = password_ctx.hash(a[1])
        txt.write(mdp + "\n")