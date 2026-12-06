import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor

import requests

# Тут также вставьте ключ для емаил верефикации в data/smtp_keys.txt

def search_un_bb(username):
    data_path = os.path.join(os.path.dirname(__file__), "data", "wmn-data.json")

    with open(data_path, 'r', encoding='utf-8') as f:
        sites = json.load(f).get('sites', [])

    found = []
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

    def check(site):
        try:
            url = site['uri_check'].replace('{account}', username)
            r = requests.get(url, headers=headers, timeout=5, allow_redirects=True)

            if (site.get('e_string', '') in r.text and site.get('e_code', 200) == r.status_code and
                (site.get('m_string', '') not in r.text or site.get('m_code', 404) != r.status_code)):
                return {'site': site['name'], 'url': url}
        except:
            pass
        return None

    with ThreadPoolExecutor(max_workers=50) as pool:
        for result in pool.map(check, [s for s in sites if 'uri_check' in s]):
            if result:
                found.append(result)

    result = {
        'username': username,
        'found': found,
        'total': len(found)
    }

    return json.dumps(result, ensure_ascii=False, indent=2)


def search_em_bb(email):
    data_path = os.path.join(os.path.dirname(__file__), "data", "email-data.json")

    with open(data_path, 'r', encoding='utf-8') as f:
        sites = json.load(f).get('sites', [])

    found = []
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

    def check(site):
        try:
            account = email
            if site.get('input_operation') == 'hash-sha256':
                account = hashlib.sha256(email.encode()).hexdigest()

            url = site['uri_check'].replace('{account}', account)
            r = requests.get(url, headers=headers, timeout=10, allow_redirects=True)

            if (site.get('e_string', '') in r.text and site.get('e_code', 200) == r.status_code and
                (site.get('m_string', '') not in r.text or site.get('m_code', 404) != r.status_code)):
                return {'site': site['name'], 'url': url}
        except:
            pass
        return None

    with ThreadPoolExecutor(max_workers=20) as pool:
        for result in pool.map(check, [s for s in sites if 'uri_check' in s]):
            if result:
                found.append(result)

    result = {'email': email,'found': found,'total': len(found)}

    return json.dumps(result, ensure_ascii=False, indent=2)

def smtp_query(email):
    url = "https://validect-email-verification-v1.p.rapidapi.com/v1/verify"

    data_path = os.path.join(os.path.dirname(__file__), "data", "smtp_keys.txt")
    with open(data_path, "r") as f:
        keys = f.read().splitlines()

        def_index = 0

    for key in keys:

        querystring = {"email": email}

        headers = {
            "x-rapidapi-key": keys[def_index],
            "x-rapidapi-host": "validect-email-verification-v1.p.rapidapi.com",
            "Content-Type": "application/json"
        }

        response = requests.get(url, headers=headers, params=querystring)
        data_json = response.json()

        if response.status_code == 200:
            return json.dumps(data_json, indent=2)
        else:
            def_index += 1