from django.contrib import admin

from .models import (
    Categorie,
    CertificatGarantie,
    Eveniment,
    Produs,
    SediuCompanie,
    ServiciuAditional,
)


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ("nume", "tip_categorie", "culoare", "sigla")
    list_filter = ("tip_categorie",)
    search_fields = ("nume", "descriere", "sigla")


@admin.register(Produs)
class ProdusAdmin(admin.ModelAdmin):
    list_display = ("nume", "categorie", "material", "pret", "stoc", "disponibil")
    list_filter = ("categorie", "material", "disponibil")
    search_fields = ("nume", "categorie__nume")


@admin.register(CertificatGarantie)
class CertificatGarantieAdmin(admin.ModelAdmin):
    list_display = (
        "cod_certificat",
        "produs",
        "valabilitate_luni",
        "autoritate_emitenta",
        "data_emitere",
    )
    list_filter = ("valabilitate_luni", "data_emitere")
    search_fields = ("cod_certificat", "produs__nume", "autoritate_emitenta")


@admin.register(SediuCompanie)
class SediuCompanieAdmin(admin.ModelAdmin):
    list_display = ("oras", "tip_sediu", "adresa")
    list_filter = ("tip_sediu", "oras")
    search_fields = ("oras", "adresa")


@admin.register(Eveniment)
class EvenimentAdmin(admin.ModelAdmin):
    list_display = ("titlu", "sediu", "locatie", "data_desfasurare", "este_promotional")
    list_filter = ("este_promotional", "data_desfasurare", "sediu")
    search_fields = ("titlu", "locatie", "sediu__oras")
    filter_horizontal = ("produse",)


@admin.register(ServiciuAditional)
class ServiciuAditionalAdmin(admin.ModelAdmin):
    list_display = ("nume", "pret_serviciu", "durata_estimata_zile")
    list_filter = ("durata_estimata_zile",)
    search_fields = ("nume",)
    filter_horizontal = ("produse",)