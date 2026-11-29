from django.shortcuts import render
from django.http import HttpResponse
from datetime import datetime

# Lista globală unde salvăm fiecare obiect Accesare creat
toate_accesarile = []

class Accesare:
    _id_counter = 1  # Contor pentru auto-incrementarea ID-ului
    
    def __init__(self, request):
        self.id = Accesare._id_counter
        Accesare._id_counter += 1
        
        self.ip_client = self.get_ip(request)
        self.url = request.path
        
        # Preluăm parametrii GET sub formă de dicționar
        # request.GET.lists() ne ajută dacă un parametru apare de mai multe ori (ex: iduri)
        self.parametri = dict(request.GET)
        self.data = datetime.now()
        
        # Adăugăm automat instanța curentă în lista globală
        toate_accesarile.append(self)

    def get_ip(self, request):
        str_lista_ip = request.META.get('HTTP_X_FORWARDED_FOR')
        if str_lista_ip:
            return str_lista_ip.split(',')[-1].strip()
        else:
            return request.META.get('REMOTE_ADDR', 'Necunoscut')

    def lista_parametri(self):
        # Returnează o listă de tupluri: (nume_parametru, valoare)
        rezultat = []
        for cheie, valori in self.parametri.items():
            for val in valori:
                rezultat.append((cheie, val))
        return rezultat if rezultat else [(None, None)]

    def string_url(self):
        # Returnează URL-ul complet împreună cu query string-ul dacă există
        return self.url # Poți extinde dacă vrei să incluzi query string-ul brut

    def pagina(self):
        # Returnează doar numele paginii (ex: / sau /info sau /log)
        return self.url

    def calculeaza_data(self, format="%A, %d %B %Y"):
        # Mapare pentru lunile și zilele în limba română
        zile_ro = {
            'Monday': 'Luni', 'Tuesday': 'Marți', 'Wednesday': 'Miercuri',
            'Thursday': 'Joi', 'Friday': 'Vineri', 'Saturday': 'Sâmbătă', 'Sunday': 'Duminică'
        }
        luni_ro = {
            'January': 'ianuarie', 'February': 'februarie', 'March': 'martie',
            'April': 'aprilie', 'May': 'mai', 'June': 'iunie',
            'July': 'iulie', 'August': 'august', 'September': 'septembrie',
            'October': 'octombrie', 'November': 'noiembrie', 'December': 'decembrie'
        }
        
        data_str = self.data.strftime(format)
        for en, ro in zile_ro.items():
            data_str = data_str.replace(en, ro)
        for en, ro in luni_ro.items():
            data_str = data_str.replace(en, ro)
            
        return data_str

    def __str__(self):
        return f"id: {self.id} | ip: {self.ip_client} | url: {self.pagina()} | data: {self.calculeaza_data()} | parametri: {self.lista_parametri()}"


# --- FUNCȚIILE VIEW PADA PAGINI ---

def index(request):
    Accesare(request) # Cream o înregistrare la fiecare accesare
    return render(request, 'index.html')

def info(request):
    accesare_curenta = Accesare(request)
    tip_afisare = request.GET.get("data", "")
    
    if tip_afisare == "zi":
        text_data = accesare_curenta.calculeaza_data("%d %B %Y")
    elif tip_afisare == "timp":
        text_data = accesare_curenta.calculeaza_data("%H:%M:%S")
    else:
        text_data = accesare_curenta.calculeaza_data()

    html = f"<h1>Informații despre server</h1><p>Data și ora: {text_data}</p>"
    return render(request, 'info.html')

def istoric(request):
    Accesare(request)
    return render(request, 'istoric.html')

def despre(request):
    Accesare(request)
    return render(request, 'despre.html')

# --- LOGICA PENTRU PAGINA /log (Task 1) ---

def log_view(request):
    Accesare(request)
    html_output = "<h1>Jurnalul accesărilor (Log)</h1>"
    
    k = len(toate_accesarile)
    
    # 1. Parametrul 'ultimele'
    ultimele_param = request.GET.get("ultimele")
    accesari_de_afisat = toate_accesarile
    
    if ultimele_param is not None:
        if ultimele_param.isdigit():
            n = int(ultimele_param)
            if n > k:
                accesari_de_afisat = toate_accesarile
                html_output += f"<p style='color: orange;'>Exista doar {k} accesari fata de {n} accesari cerute.</p>"
            else:
                accesari_de_afisat = toate_accesarile[-n:]
        else:
            return HttpResponse("Eroare: Parametrul 'ultimele' trebuie să fie o valoare numerică întreagă!")

    # 2. Parametrul 'accesari=nr' și 'iduri' + 'dubluri'
    accesari_val = request.GET.get("accesari")
    
    if accesari_val == "nr":
        html_output += f"<p><b>Număr total de accesări în sesiunea curentă:</b> {k}</p>"
        
    # Gestionare ID-uri multiple (ex: ?iduri=2,3&iduri=5&iduri=4,2,1)
    iduri_param_list = request.GET.getlist("iduri")
    dubluri_param = request.GET.get("dubluri", "false").lower() == "true"
    
    if iduri_param_list:
        extrase_ids = []
        for grup in iduri_param_list:
            for bucata in grup.split(","):
                if bucata.strip().isdigit():
                    extrase_ids.append(int(bucata.strip()))
        
        if not dubluri_param:
            # Eliminăm duplicatele păstrând ordinea
            extrase_ids = list(dict.fromkeys(extrase_ids))   
        html_output += "<h3>Accesări filtrate după ID-uri:</h3><ul>"
        for aid in extrase_ids:
            # Căutăm accesarea după ID
            gasit = next((acc for acc in toate_accesarile if acc.id == aid), None)
            if gasit:
                html_output += f"<li>ID {gasit.id}: {gasit.pagina()} la {gasit.calculeaza_data()}</li>"
        html_output += "</ul>"

    # 3. Parametrul 'accesari=detalii' și secțiunea "Parametri"
    if accesari_val == "detalii":
        html_output += "<h3>Detalii temporale ale accesărilor:</h3><ul>"
        for acc in accesari_de_afisat:
            html_output += f"<li>{acc.calculeaza_data()} ({acc.pagina()})</li>"
        html_output += "</ul>"
        
    # Secțiunea "Parametri" pentru cererea curentă
    ultima_cerere = toate_accesarile[-1]
    lista_param_curenti = ultima_cerere.lista_parametri()
    nume_param_unici = set(p[0] for p in lista_param_curenti if p[0] is not None)
    html_output += f"<h3>Parametri</h3><p>Această cerere a primit {len(nume_param_unici)} parametri unici: {list(nume_param_unici)}</p>"

    # 4. Parametrul 'tabel'
    tabel_param = request.GET.get("tabel")
    if tabel_param:
        html_output += "<h3>Tabel accesări</h3><table border='1' cellpadding='5'><tr>"
        if tabel_param == "tot":
            coloane = ["id", "ip_client", "url", "data"]
        else:
            coloane = [c.strip() for c in tabel_param.split(",")]
            
        for col in coloane:
            html_output += f"<th>{col}</th>"
        html_output += "</tr>"
        
        for acc in accesari_de_afisat:
            html_output += "<tr>"
            for col in coloane:
                valoare = getattr(acc, col, "N/A")
                html_output += f"<td>{valoare}</td>"
            html_output += "</tr>"
        html_output += "</table>"

    # 5. Statistica: Cea mai accesată / puțin accesată pagină
    if toate_accesarile:
        frecvente_pagini = {}
        for acc in toate_accesarile:
            p = acc.pagina()
            frecvente_pagini[p] = frecvente_pagini.get(p, 0) + 1
            
        cea_mai_mult = max(frecvente_pagini, key=frecvente_pagini.get)
        cea_mai_putin = min(frecvente_pagini, key=frecvente_pagini.get)
        
        html_output += f"<hr><p><b>Cea mai accesată pagină:</b> {cea_mai_mult} ({frecvente_pagini[cea_mai_mult]} accesări)</p>"
        html_output += f"<p><b>Cea mai puțin accesată pagină:</b> {cea_mai_putin} ({frecvente_pagini[cea_mai_putin]} accesări)</p>"

    return HttpResponse(html_output)


def detaliu_accesare_id(request, id):
    Accesare(request)
    # Căutăm accesarea după ID-ul primit în URL
    accesare_gasita = next((acc for acc in toate_accesarile if acc.id == int(id)), None)
    
    if not accesare_gasita:
        return HttpResponse(f"Accesarea cu ID-ul {id} nu a fost găsită.", status=404)
        
    html = f"""
    <h1>Detalii Accesare ID: {accesare_gasita.id}</h1>
    <ul>
        <li><b>IP Client:</b> {accesare_gasita.ip_client}</li>
        <li><b>URL:</b> {accesare_gasita.url}</li>
        <li><b>Data și Ora:</b> {accesare_gasita.calculeaza_data()}</li>
        <li><b>Parametri:</b> {accesare_gasita.lista_parametri()}</li>
    </ul>
    """
    return HttpResponse(html)


    

def in_lucru_view(request):
    Accesare(request)
    return render(request, 'in_lucru.html')

