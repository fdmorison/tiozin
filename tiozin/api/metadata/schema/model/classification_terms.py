"""
Field name terms that reveal personal data, used to find the properties that
are candidates for a classification.

Each catalog groups its terms by kind of data, then by language ("en", "pt",
"es", "fr", "de") or, for documents issued by one country, by country code ("BR", "US").
A term is the smallest sequence of words that reveals the data, written in
lowercase, without accents and without separators, so "firstname" stands for
"first_name", "First Name" and "firstName".

The English terms were derived from the header aliases of PII-discovery
(https://pypi.org/project/PII-discovery/), MIT License, Copyright (c) 2026
Pratik P. Lahudkar.
"""

from __future__ import annotations

from collections.abc import Set
from string import digits

import inflection

from .enums import Case

WORD_SEPARATOR = "_"

SENSITIVE_CATALOG: dict[str, dict[str, tuple[str, ...]]] = {
    "credential": {
        "en": (
            "password",
            "passwd",
            "pwd",
            "passcode",
            "passphrase",
            "secret",
            "otp",
            "apikey",
            "privatekey",
            "accesstoken",
            "refreshtoken",
            "authtoken",
            "bearertoken",
            "jwt",
            "seedphrase",
            "mnemonic",
            "credential",
            "securityanswer",
            "sessiontoken",
        ),
        "pt": ("senha", "chaveprivada", "chavesecreta", "palavrapasse"),
        "es": ("contrasena",),
        "fr": (
            "motdepasse",
            "mdp",
            "clesecrete",
            "cleprivee",
        ),
        "de": (
            "passwort",
            "kennwort",
        ),
    },
    "financial_account": {
        "en": (
            "financialaccount",
            "creditcard",
            "debitcard",
            "cardnumber",
            "cvv",
            "cvc",
            "iban",
            "bankaccount",
            "bankacc",
            "accountnumber",
            "routingnumber",
            "swift",
            "bic",
            "cardholder",
            "securitycode",
        ),
        "pt": (
            "cartaocredito",
            "cartaodecredito",
            "numerocartao",
            "numerodocartao",
            "contabancaria",
            "contabanco",
            "contadebanco",
            "contacorrente",
            "contapoupanca",
            "cartaodebito",
            "cartaodedebito",
            "numeroconta",
            "numerodaconta",
        ),
        "es": (
            "tarjetacredito",
            "tarjetadecredito",
            "tarjetadebito",
            "tarjetadedebito",
            "numerotarjeta",
            "cuentabancaria",
            "numerocuenta",
            "numerodecuenta",
        ),
        "fr": (
            "cartebancaire",
            "cartecredit",
            "cartedecredit",
            "numerocarte",
            "numerodecarte",
            "comptebancaire",
            "numerocompte",
            "numerodecompte",
            "rib",
        ),
        "de": (
            "kreditkarte",
            "kreditkartennummer",
            "kartennummer",
            "kontonummer",
            "bankkonto",
            "bankleitzahl",
            "blz",
        ),
        "AR": ("cbu",),
        "BR": ("pix",),
        "MX": ("clabe",),
    },
    "health": {
        "en": (
            "diagnosis",
            "medication",
            "prescription",
            "allergy",
            "disability",
            "medicalrecord",
            "mrn",
            "bloodtype",
            "disease",
            "illness",
            "vaccine",
            "pregnancy",
            "hiv",
            "healthinsurance",
        ),
        "pt": (
            "diagnostico",
            "medicamento",
            "alergia",
            "deficiencia",
            "prontuario",
            "tiposanguineo",
            "doenca",
            "vacina",
            "gestante",
            "laudo",
            "planosaude",
            "planodesaude",
        ),
        "es": ("discapacidad", "enfermedad", "historiaclinica", "gruposanguineo"),
        "fr": (
            "maladie",
            "ordonnance",
            "allergie",
            "handicap",
            "groupesanguin",
            "dossiermedical",
        ),
        "de": (
            "diagnose",
            "krankheit",
            "medikament",
            "allergie",
            "behinderung",
            "blutgruppe",
            "krankenakte",
            "krankenversicherung",
        ),
    },
    "belief_and_origin": {
        "en": (
            "religion",
            "ethnicity",
            "race",
            "sexualorientation",
            "genderidentity",
            "politicalparty",
            "politicalaffiliation",
            "tradeunion",
        ),
        "pt": (
            "religiao",
            "etnia",
            "raca",
            "orientacaosexual",
            "partidopolitico",
            "filiacaopartidaria",
            "sindicato",
            "crenca",
        ),
        "es": ("raza", "orientacionsexual"),
        "fr": (
            "ethnie",
            "orientationsexuelle",
            "syndicat",
            "partipolitique",
        ),
        "de": (
            "ethnie",
            "sexuelleorientierung",
            "gewerkschaft",
            "partei",
        ),
    },
    "biometric": {
        "en": (
            "biometric",
            "fingerprint",
            "voiceprint",
            "dna",
            "genetic",
            "retina",
            "iris",
            "faceid",
            "facialrecognition",
        ),
        "pt": (
            "biometria",
            "biometrico",
            "impressaodigital",
            "genetico",
            "reconhecimentofacial",
        ),
        "es": ("huelladactilar",),
        "fr": (
            "biometrie",
            "biometrique",
            "empreintedigitale",
        ),
        "de": (
            "biometrie",
            "fingerabdruck",
        ),
    },
    "criminal_record": {
        "en": ("criminalrecord", "criminalhistory", "conviction", "arrest", "felony"),
        "pt": ("antecedentescriminais", "condenacao"),
        "es": ("antecedentespenales",),
        "fr": ("casierjudiciaire",),
        "de": (
            "vorstrafe",
            "fuhrungszeugnis",
        ),
    },
}

PII_CATALOG: dict[str, dict[str, tuple[str, ...]]] = {
    "national_id": {
        "en": (
            "passport",
            "nationalid",
            "nationalidentifier",
            "nationalidentity",
            "taxidentifier",
            "socialnumber",
            "socialsec",
            "socsec",
            "socialinsurance",
            "taxid",
            "driverlicense",
            "driverslicense",
            "drivinglicence",
            "socialsecurity",
            "nationalinsurance",
            "idcard",
            "identitycard",
            "voterid",
            "taxpayerid",
            "residencepermit",
            "drivinglicense",
            "driverlicence",
            "driverslicence",
        ),
        "pt": (
            "passaporte",
            "identidade",
            "habilitacao",
            "carteiramotorista",
            "carteirademotorista",
            "carteiratrabalho",
            "carteiradetrabalho",
            "numerodocumento",
            "numerododocumento",
        ),
        "es": (
            "pasaporte",
            "cedula",
            "documentoidentidad",
            "documentodeidentidad",
            "licenciaconducir",
            "licenciadeconducir",
        ),
        "fr": (
            "passeport",
            "carteidentite",
            "cartedidentite",
            "permisconduire",
            "permisdeconduire",
            "securitesociale",
        ),
        "de": (
            "reisepass",
            "personalausweis",
            "ausweisnummer",
            "fuhrerschein",
            "sozialversicherungsnummer",
            "steuernummer",
        ),
        "AR": ("cuil", "cuit"),
        "AU": ("tfn",),
        "BR": (
            "cpf",
            "cnpj",
            "rg",
            "cnh",
            "ctps",
            "pispasep",
            "pasep",
            "nis",
            "nit",
            "cns",
            "rne",
            "rnm",
            "tituloeleitor",
            "titulodeeleitor",
            "tituloeleitoral",
        ),
        "CL": ("rut",),
        "DE": ("steuerid", "svnr"),
        "EC": ("ruc",),
        "ES": ("dni", "nie", "nif"),
        "FR": ("nir", "insee"),
        "IN": ("aadhaar", "aadhar"),
        "IT": ("codicefiscale",),
        "MX": ("curp", "rfc", "nss"),
        "PE": ("ruc",),
        "PT": ("niss", "cartaocidadao", "cartaodecidadao"),
        "UK": ("nino", "nhs", "utr"),
        "US": ("ssn", "itin"),
    },
    "person_name": {
        "en": (
            "personname",
            "firstname",
            "lastname",
            "fullname",
            "middlename",
            "givenname",
            "familyname",
            "surname",
            "maidenname",
            "nickname",
            "legalname",
            "mothername",
            "mothersname",
            "fathername",
            "fathersname",
            "spousename",
            "fname",
            "lname",
        ),
        "pt": (
            "primeironome",
            "sobrenome",
            "nomecompleto",
            "nomesocial",
            "nomemae",
            "nomedamae",
            "nomepai",
            "nomedopai",
            "apelido",
            "ultimonome",
            "nomeconjuge",
            "nomedoconjuge",
        ),
        "es": ("primernombre", "segundonombre", "apellido", "nombrecompleto", "apodo"),
        "fr": (
            "prenom",
            "nomfamille",
            "nomdefamille",
            "nomcomplet",
            "surnom",
        ),
        "de": (
            "vorname",
            "nachname",
            "familienname",
            "geburtsname",
            "spitzname",
        ),
    },
    "email": {
        "en": ("email",),
        "es": ("correo",),
        "fr": ("courriel",),
    },
    "phone": {
        "en": ("phone", "telephone", "cellphone", "fax", "msisdn", "whatsapp"),
        "pt": ("telefone", "celular", "fone", "telemovel"),
        "es": ("telefono",),
        "de": (
            "telefon",
            "telefonnummer",
            "handy",
            "handynummer",
            "mobilnummer",
        ),
    },
    "birth": {
        "en": ("birth", "birthdate", "birthday", "birthplace", "dob"),
        "pt": ("nascimento", "nasc", "aniversario", "naturalidade"),
        "es": ("nacimiento", "cumpleanos"),
        "fr": (
            "naissance",
            "anniversaire",
        ),
        "de": (
            "geburt",
            "geburtsdatum",
            "geburtstag",
            "geburtsort",
        ),
    },
    "address": {
        "en": (
            "address",
            "street",
            "zip",
            "zipcode",
            "postal",
            "postcode",
            "neighborhood",
            "apartment",
        ),
        "pt": ("endereco", "logradouro", "rua", "complemento", "cep", "bairro", "municipio"),
        "es": ("direccion", "calle", "domicilio", "codigopostal", "barrio", "colonia"),
        "fr": (
            "adresse",
            "rue",
            "codepostal",
        ),
        "de": (
            "adresse",
            "anschrift",
            "strasse",
            "postleitzahl",
            "plz",
            "hausnummer",
        ),
    },
    "location": {
        "en": (
            "latitude",
            "longitude",
            "geolocation",
            "geohash",
            "gps",
            "coordinate",
            "ip",
            "ipv",
            "macaddress",
        ),
        "pt": ("localizacao", "coordenada"),
        "es": ("ubicacion", "latitud", "longitud"),
        "de": (
            "standort",
            "breitengrad",
            "langengrad",
        ),
    },
    "demographic": {
        "en": ("demographic", "gender", "sex", "nationality", "citizenship", "maritalstatus"),
        "pt": ("genero", "sexo", "nacionalidade", "estadocivil"),
        "es": ("nacionalidad",),
        "fr": (
            "sexe",
            "nationalite",
            "etatcivil",
            "situationfamiliale",
        ),
        "de": (
            "geschlecht",
            "staatsangehorigkeit",
            "familienstand",
        ),
    },
    "compensation": {
        "en": ("compensation", "salary", "wage", "income", "payroll", "networth", "creditscore"),
        "pt": (
            "salario",
            "renda",
            "remuneracao",
            "rendimento",
            "holerite",
            "contracheque",
            "patrimonio",
        ),
        "es": ("sueldo", "ingresos", "nomina"),
        "fr": (
            "salaire",
            "revenu",
        ),
        "de": (
            "gehalt",
            "einkommen",
            "lohn",
        ),
    },
    "account": {
        "en": ("username", "userlogin", "screenname"),
        "pt": ("nomeusuario", "nomedeusuario"),
        "es": ("nombreusuario", "nombredeusuario"),
        "fr": (
            "nomutilisateur",
            "nomdutilisateur",
        ),
        "de": ("benutzername",),
    },
    "image": {
        "en": ("photo", "picture", "selfie", "avatar", "headshot", "signature"),
        "pt": ("foto", "assinatura", "rubrica"),
        "es": ("fotografia", "firma"),
        "de": (
            "unterschrift",
            "lichtbild",
        ),
    },
}

SENSITIVE_TERMS = frozenset(
    term
    for terms_by_origin in SENSITIVE_CATALOG.values()
    for terms in terms_by_origin.values()
    for term in terms
)

PII_TERMS = frozenset(
    term
    for terms_by_origin in PII_CATALOG.values()
    for terms in terms_by_origin.values()
    for term in terms
)

SENSITIVE_WHOLE_NAMES = frozenset({"token", "pin", "pan", "health"})

PII_WHOLE_NAMES = frozenset(
    {
        "name",
        "nome",
        "nombre",
        "nom",
        "tel",
        "cel",
        "age",
        "idade",
        "edad",
        "sin",
        "pis",
        "dl",
        "tin",
        "login",
        "location",
        "account",
        "image",
    }
)


def has_term(name: str, terms: Set[str], whole_names: Set[str]) -> bool:
    """
    Whether a field name holds one of the terms as whole words, or is one of
    the whole names.

    The name is split into words at separators and at case changes, accents
    and trailing digits are dropped, and consecutive words are joined before
    being compared. Words are also compared in the singular. A term never
    matches part of a word.

    Examples:

        ```python
        has_term("customerEmail", {"email"}, set())
        # True

        has_term("E-Mail 2", {"email"}, set())
        # True

        has_term("phones", {"phone"}, set())
        # True

        has_term("zip_code", {"ip"}, set())
        # False

        has_term("name", set(), {"name"})
        # True

        has_term("file_name", set(), {"name"})
        # False
        ```
    """
    snake_name = Case.SNAKE.convert(name)
    words = [word.rstrip(digits) for word in snake_name.split(WORD_SEPARATOR)]
    words = [word for word in words if word]
    singular_words = [inflection.singularize(word) for word in words]

    if "".join(words) in whole_names:
        return True

    return any(
        "".join(candidate_words[start:end]) in terms
        for candidate_words in (words, singular_words)
        for start in range(len(words))
        for end in range(start + 1, len(words) + 1)
    )
