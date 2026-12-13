"""Alertes Yonelbi via Firebase Cloud Messaging (topics, aucune donnée utilisateur).

Modes :
  python scripts/alertes.py taux    -> alerte de taux (soir)
  python scripts/alertes.py rappel  -> rappel d'envoi mensuel (matin)

Topics auxquels l'app abonne le téléphone :
  taux_<PAYS>_<SEUIL>_<lang>   ex. taux_SN_600_fr  (SEUIL multiple de 5, 550..700)
  rappel_<JOUR>_<PAYS>_<lang>  ex. rappel_15_CI_en (JOUR 1..28)

Sans le secret FIREBASE_SA, le script affiche ce qu'il enverrait (essai à blanc).
"""
import json, os, sys, datetime as dt
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ETAT = os.path.join(ROOT, "alertes", "etat.json")
MONTANT = 200
SEUILS = range(550, 701, 5)
PAYS = {"SN": ("Sénégal", "Senegal"), "CI": ("Côte d'Ivoire", "Côte d'Ivoire")}


def meilleur(prix, pays):
    """Service non en pause qui donne le plus de FCFA pour 200 $, frais déduits, au prix habituel."""
    best = None
    for p in prix["countries"].get(pays, []):
        if p.get("paused") or not p.get("rate"):
            continue
        # Prix habituel (clients réguliers) : on ignore les offres de premier transfert.
        rate, fee = p["rate"], p.get("fee") or 0
        if p.get("welcomeOffer") and p.get("laterRate"):
            rate, fee = p["laterRate"], p.get("laterFee") or 0
        recu = (MONTANT - fee) * rate
        if best is None or recu > best[1]:
            best = (p["name"], recu)
    if not best:
        return None
    return {"service": best[0], "recu": round(best[1]), "taux_effectif": round(best[1] / MONTANT, 2)}


def fmt(n):
    return f"{n:,}".replace(",", " ")


def envoyer(messages):
    sa = os.environ.get("FIREBASE_SA")
    if not sa:
        for m in messages:
            print("[essai à blanc]", json.dumps(m, ensure_ascii=False))
        return
    from google.oauth2 import service_account
    from google.auth.transport.requests import AuthorizedSession
    info = json.loads(sa)
    cred = service_account.Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/firebase.messaging"])
    s = AuthorizedSession(cred)
    url = f"https://fcm.googleapis.com/v1/projects/{info['project_id']}/messages:send"
    for m in messages:
        body = {"message": {
            "topic": m["topic"],
            "notification": {"title": m["titre"], "body": m["texte"]},
            "data": {k: str(v) for k, v in m["data"].items()},
            "apns": {"payload": {"aps": {"sound": "default"}}},
        }}
        r = s.post(url, json=body, timeout=30)
        print(m["topic"], r.status_code, r.text[:200])


def mode_taux(prix):
    etat = json.load(open(ETAT)) if os.path.exists(ETAT) else {}
    msgs = []
    for pays in PAYS:
        b = meilleur(prix, pays)
        if not b:
            continue
        avant = etat.get(pays)
        etat[pays] = b["taux_effectif"]
        if avant is None:
            continue  # premier passage : on mémorise sans notifier
        for s in SEUILS:
            if avant < s <= b["taux_effectif"]:
                for lang in ("fr", "en"):
                    nom = PAYS[pays][0 if lang == "fr" else 1]
                    if lang == "fr":
                        titre = f"Votre seuil de {s} FCFA est atteint"
                        texte = f"{MONTANT} $ vers le {nom} : jusqu'à {fmt(b['recu'])} FCFA aujourd'hui avec {b['service']}, frais déduits."
                    else:
                        titre = f"Your {s} FCFA alert was reached"
                        texte = f"${MONTANT} to {nom}: up to {fmt(b['recu'])} FCFA today with {b['service']}, after fees."
                    msgs.append({"topic": f"taux_{pays}_{s}_{lang}", "titre": titre, "texte": texte,
                                 "data": {"type": "taux", "pays": pays, "seuil": s}})
    envoyer(msgs)
    os.makedirs(os.path.dirname(ETAT), exist_ok=True)
    json.dump(etat, open(ETAT, "w"), indent=2)


def mode_rappel(prix):
    jour = dt.datetime.now(ZoneInfo("America/New_York")).day
    if jour > 28:
        return
    msgs = []
    for pays in PAYS:
        b = meilleur(prix, pays)
        if not b:
            continue
        for lang in ("fr", "en"):
            nom = PAYS[pays][0 if lang == "fr" else 1]
            if lang == "fr":
                titre = "C'est le jour de votre envoi à la famille"
                texte = f"Aujourd'hui, jusqu'à {fmt(b['recu'])} FCFA pour {MONTANT} $ vers le {nom}. Comparez avant d'envoyer."
            else:
                titre = "It's your family transfer day"
                texte = f"Today, up to {fmt(b['recu'])} FCFA for ${MONTANT} to {nom}. Compare before you send."
            msgs.append({"topic": f"rappel_{jour}_{pays}_{lang}", "titre": titre, "texte": texte,
                         "data": {"type": "rappel", "pays": pays}})
    envoyer(msgs)


if __name__ == "__main__":
    prix = json.load(open(os.path.join(ROOT, "prix.json")))
    {"taux": mode_taux, "rappel": mode_rappel}[sys.argv[1]](prix)
