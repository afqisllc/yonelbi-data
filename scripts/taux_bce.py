#!/usr/bin/env python3
"""Ajoute le taux de référence BCE à prix.json (idée 1, 24 déc. 2026).

    python3 scripts/taux_bce.py prix.json

FCFA pour 1 $ = 655,957 ÷ (dollars pour 1 €, fichier officiel de la BCE).
N'écrit QUE le champ « marketRate » : tout le reste, dont les prix Remitly et
Ria, est comparé avant l'enregistrement. En cas de doute : rien n'est écrit,
l'ancien taux et son ancienne date restent. N'envoie rien.
"""
import copy
import datetime
import json
import re
import sys
import urllib.request

URL = 'https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml'
XOF_PAR_EURO = 655.957


def lire_bce(xml):
    """(dollars pour 1 €, date) ; ValueError si le fichier est inattendu."""
    jour = re.search(r"time=['\"](\d{4}-\d{2}-\d{2})['\"]", xml)
    taux = re.search(r"currency=['\"]USD['\"]\s+rate=['\"]([\d.]+)['\"]", xml)
    if not jour or not taux:
        raise ValueError('fichier de la BCE illisible')
    datetime.date.fromisoformat(jour[1])
    usd = float(taux[1])
    if not 0.67 <= usd <= 2:
        raise ValueError(f'taux invraisemblable : {usd}')
    return usd, jour[1]


def ajouter(texte, usd, jour):
    """Le même prix.json, avec seulement « marketRate » en plus ou à jour."""
    avant = json.loads(texte)
    apres = copy.deepcopy(avant)
    ancien = avant.get('marketRate') or {}
    if ancien.get('date', '') > jour:
        raise ValueError('taux plus ancien que celui du fichier')
    apres['marketRate'] = {
        'XOF': round(XOF_PAR_EURO / usd, 2),
        'date': jour,
        'source': 'BCE',
    }
    fin = '\n' if texte.endswith('\n') else ''
    for style in ({'indent': 1}, {'indent': 2}, {}):
        for ascii_ in (False, True):
            if json.dumps(avant, ensure_ascii=ascii_, **style) + fin == texte:
                sortie = json.dumps(apres, ensure_ascii=ascii_, **style) + fin
                relu = json.loads(sortie)
                for d in (relu, avant):
                    d.pop('marketRate', None)
                if json.dumps(relu) != json.dumps(avant):
                    raise ValueError('un autre champ aurait changé')
                return sortie
    raise ValueError('mise en forme de prix.json inconnue : rien écrit')


def main(chemin):
    with urllib.request.urlopen(URL, timeout=20) as r:
        usd, jour = lire_bce(r.read().decode('utf-8'))
    with open(chemin, encoding='utf-8') as f:
        texte = f.read()
    sortie = ajouter(texte, usd, jour)
    with open(chemin, 'w', encoding='utf-8') as f:
        f.write(sortie)
    print(json.loads(sortie)['marketRate'])


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        main(sys.argv[1])
    except Exception as e:  # réseau, fichier : on garde l'ancien taux
        sys.exit(f'Taux non mis à jour : {e}')
