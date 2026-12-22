
print("LIST NOTE --")

donner_text = []

while True :
        text_get= input(" --> ")
        if text_get.lower() == "quit":
                break
        donner_text.append(text_get)

valid_name = []




def format_file(name_file):
        valid_name = name_file.split('.')

        if valid_name[-1] == 'txt':
                return name_file
        else :
                return name_file+'.txt'
def Type_format():
        choix = input(" Fichier delete DB , contenu (d,c) : ")
        if choix.lower() == 'd':
                return  'w'
        else  :
                return 'a'




name_file = input(" Name file save list / default (entre/e) : ")

if name_file.lower()  =='entre' or name_file.lower() == 'e':
        name_file = 'Default_list-Note_file.txt'
else  :
        new_name_file=format_file(name_file)
        name_file = new_name_file


file_style = Type_format()

with open(f"{name_file}",file_style , encoding="utf-8") as fichier:

        for i in range(len(donner_text)):
                fichier.write(donner_text[i])
        fichier.write('\n')
