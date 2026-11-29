from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.utils import timezone


class Categorie(models.Model):
    class TipCategorie(models.TextChoices):
        COLECTIE = "colectie", "Colectie"
        SEZONIER = "sezonier", "Sezonier"
        EDITIE_LIMITATA = "editie_limitata", "Editie limitata"

    nume = models.CharField(
        max_length=120,
        unique=True,
        help_text="Nume unic folosit pentru gruparea bijuteriilor in catalog.",
        error_messages={
            "unique": "Exista deja o categorie cu acest nume.",
            "max_length": "Numele categoriei nu poate depasi 120 de caractere.",
        },
    )
    descriere = models.TextField(blank=True)
    culoare = models.CharField(
        max_length=30,
        blank=True,
        help_text="Cod hex (ex. #D4AF37) sau nume de culoare pentru accent vizual.",
    )
    sigla = models.CharField(
        max_length=20,
        blank=True,
        help_text="Cod scurt intern de identificare a categoriei.",
    )
    tip_categorie = models.CharField(
        max_length=30,
        choices=TipCategorie.choices,
        default=TipCategorie.COLECTIE,
    )

    class Meta:
        verbose_name = "Categorie"
        verbose_name_plural = "Categorii"
        ordering = ["nume"]
        indexes = [
            models.Index(fields=["tip_categorie"], name="idx_categorie_tip"),
        ]

    def __str__(self):
        return self.nume


class Produs(models.Model):
    class Material(models.TextChoices):
        AUR_14K = "aur_14k", "Aur 14K"
        AUR_18K = "aur_18k", "Aur 18K"
        ARGINT_925 = "argint_925", "Argint 925"
        PLATINA = "platina", "Platina"

    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.PROTECT,
        related_name="produse",
    )
    nume = models.CharField(
        max_length=150,
        error_messages={
            "max_length": "Numele produsului nu poate depasi 150 de caractere.",
        },
    )
    slug = models.SlugField(
        max_length=160,
        unique=True,
        null=True,
        blank=True,
        help_text="Identificator scurt pentru URL, fara spatii sau diacritice.",
    )
    pret = models.DecimalField(max_digits=10, decimal_places=2)
    stoc = models.IntegerField(default=0)
    material = models.CharField(
        max_length=20,
        choices=Material.choices,
        default=Material.AUR_14K,
    )
    gramaj = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        help_text="Greutatea neta a piesei in grame, fara ambalaj.",
    )
    disponibil = models.BooleanField(default=True)
    imagine = models.ImageField(
        upload_to="produse/",
        null=True,
        blank=True,
        help_text="Fotografia principala a bijuteriei afisata in catalog.",
    )
    data_adaugare = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Produs"
        verbose_name_plural = "Produse"
        ordering = ["nume"]
        indexes = [
            models.Index(fields=["disponibil", "stoc"], name="idx_produs_disp_stoc"),
            models.Index(fields=["material"], name="idx_produs_material"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pret__gte=0),
                name="chk_produs_pret_nenegativ",
            ),
            models.CheckConstraint(
                condition=models.Q(stoc__gte=0),
                name="chk_produs_stoc_nenegativ",
            ),
            models.CheckConstraint(
                condition=models.Q(gramaj__gt=0),
                name="chk_produs_gramaj_pozitiv",
            ),
        ]

    def __str__(self):
        return self.nume


class CertificatGarantie(models.Model):
    produs = models.ForeignKey(
        Produs,
        on_delete=models.CASCADE,
        related_name="certificate",
    )
    cod_certificat = models.CharField(
        max_length=50,
        error_messages={
            "max_length": "Codul certificatului nu poate depasi 50 de caractere.",
        },
    )
    valabilitate_luni = models.IntegerField(
        default=12,
        help_text="Durata garantiei in luni (minim 12 luni).",
    )
    autoritate_emitenta = models.CharField(max_length=120)
    data_emitere = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "Certificat"
        verbose_name_plural = "Certificate"
        ordering = ["cod_certificat"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(valabilitate_luni__gte=12),
                name="chk_valabilitate",
                violation_error_message="Valabilitatea nu poate fi mai mica de 12 luni.",
            ),
            models.UniqueConstraint(
                fields=["produs", "cod_certificat"],
                name="uq_certificat_produs_cod",
            ),
        ]

    def __str__(self):
        return self.cod_certificat


class SediuCompanie(models.Model):
    class TipSediu(models.TextChoices):
        SHOWROOM = "showroom", "Showroom"
        ATELIER = "atelier", "Atelier"
        BIROU = "birou", "Birou"

    oras = models.CharField(
        max_length=100,
        error_messages={
            "max_length": "Numele orasului nu poate depasi 100 de caractere.",
        },
    )
    adresa = models.CharField(max_length=200)
    email_contact = models.EmailField(
        null=True,
        blank=True,
        help_text="Adresa de e-mail dedicata acestui sediu sau atelier.",
    )
    tip_sediu = models.CharField(
        max_length=30,
        choices=TipSediu.choices,
        default=TipSediu.ATELIER,
    )

    class Meta:
        verbose_name = "Sediu companie"
        verbose_name_plural = "Sedii companie"
        ordering = ["oras", "adresa"]
        indexes = [
            models.Index(fields=["tip_sediu"], name="idx_sediu_tip"),
        ]

    def __str__(self):
        return f"{self.oras} - {self.get_tip_sediu_display()}"


class Eveniment(models.Model):
    sediu = models.ForeignKey(
        SediuCompanie,
        on_delete=models.CASCADE,
        related_name="evenimente",
    )
    produse = models.ManyToManyField(
        Produs,
        related_name="evenimente",
        blank=True,
    )
    titlu = models.CharField(
        max_length=100,
        error_messages={
            "max_length": "Numele evenimentului nu poate depasi 100 de caractere.",
        },
    )
    descriere_scurta = models.TextField(null=True, blank=True)
    locatie = models.CharField(max_length=200)
    data_desfasurare = models.DateField()
    este_promotional = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Eveniment"
        verbose_name_plural = "Evenimente"
        ordering = ["-data_desfasurare", "titlu"]
        indexes = [
            models.Index(fields=["data_desfasurare"], name="idx_eveniment_data"),
        ]

    def __str__(self):
        return f"{self.titlu} ({self.data_desfasurare})"


class ServiciuAditional(models.Model):
    produse = models.ManyToManyField(
        Produs,
        related_name="servicii_aditionale",
        blank=True,
    )
    nume = models.CharField(
        max_length=100,
        error_messages={
            "max_length": "Numele serviciului nu poate depasi 100 de caractere.",
        },
    )
    descriere = models.TextField(null=True, blank=True)
    pret_serviciu = models.DecimalField(max_digits=8, decimal_places=2)
    durata_estimata_zile = models.IntegerField(default=1)
    optiuni_disponibile = ArrayField(
        models.CharField(max_length=100),
        blank=True,
        default=list,
    )

    class Meta:
        verbose_name = "Serviciu aditional"
        verbose_name_plural = "Servicii aditionale"
        ordering = ["nume"]
        indexes = [
            models.Index(fields=["pret_serviciu"], name="idx_serviciu_pret"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pret_serviciu__gte=0),
                name="chk_serviciu_pret_nenegativ",
            ),
            models.CheckConstraint(
                condition=models.Q(durata_estimata_zile__gt=0),
                name="chk_serviciu_durata_pozitiva",
            ),
        ]

    def __str__(self):
        return self.nume