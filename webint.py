import requests
import whois

def dns_lookup(domen):
    response = requests.get(f"https://api.hackertarget.com/dnslookup/?q={domen}")
    return response.text

def whois_lookup(domen):
    return whois.whois(f"{domen}")

import json

def a_ip(ip4v):
    response1 = requests.get(f"https://internetdb.shodan.io/{ip4v}")
    response2 = requests.get(f"https://ipinfo.io/{ip4v}/json")

    resp1 = json.dumps(response1.json(), indent=2)

    response = f"{resp1}\n{response2.text}"

    return response

def map_site(domain):
    dns = dns_lookup(domain)
    if "error input invalid - enter IP or Hostname" in dns:
        return False
    else:
        resp = requests.get(f"https://{domain}/")
        if resp.status_code != 200:
            return False
        else:
            response = requests.get(f"https://{domain}/robots.txt")
            if response.status_code != 200:
                return "ERF"
            else:
                answer = response.text
                robots = answer.splitlines()
                query = "Sitemap:"
                sitemap = [s for s in robots if query in s]
                if not sitemap:
                    return ["ENFSM", answer]
                else:
                    return [sitemap, answer]
