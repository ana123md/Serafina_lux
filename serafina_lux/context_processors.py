from django.conf import settings

def date_firma_processor(request):
    return {
        'firma_nume': settings.DATE_FIRMA['nume_firma'],
        'firma_an': settings.DATE_FIRMA['an_infiintare'],
        'firma_telefon': settings.DATE_FIRMA['telefon'],
        'firma_adresa': settings.DATE_FIRMA['adresa'],
        'firma_caracteristica1': settings.DATE_FIRMA['email'],
        'firma_caracteristica2': settings.DATE_FIRMA['certificare_anpc'],
    }