import json

import requests


def etc_crypt(curr, adrs):
    resp = requests.get(f"https://api.blockcypher.com/v1/{curr}/main/addrs/{adrs}")
    return json.dumps(resp.json(), indent=2)

from collections import Counter
from datetime import datetime


def ton_search(adrs):
    api = ТУТ ВСТАВЬТЕ КЛЮЧ ТОН ЦЕНТРА!!!!!!!
    base = "https://toncenter.com/api/v3/"

    resp_state = requests.get(f"{base}accountStates?address={adrs}&api_key={api}").json()
    resp_actions = requests.get(f"{base}actions?account={adrs}&limit=1000&api_key={api}").json()

    report = {
        "wallet": adrs,
        "summary": {},
        "transfers": []
    }

    summary = {}

    if 'balance' in resp_state:
        balance_ton = int(resp_state['balance']) / 1e9
        summary['balance_TON'] = round(balance_ton, 4)
        summary['wallet_type'] = resp_state.get('interfaces', ['Unknown'])[0]
        summary['last_activity'] = resp_state.get('last_transaction_lt', 'Never')

    total_sent = 0
    total_received = 0
    counterparties = []
    comments = []
    transfers_list = []

    if 'actions' in resp_actions:
        for action in resp_actions['actions']:
            action_type = action.get('type')

            if action_type in ['ton_transfer', 'jetton_transfer']:
                details = action.get('details', {})

                raw_amount = details.get('value', '0')
                if action_type == 'ton_transfer':
                    amount = int(raw_amount) / 1e9
                    asset = "TON"
                else:
                    amount = int(raw_amount) / 1e6
                    asset = details.get('asset', 'JETTON')

                sender = details.get('sender') or details.get('source')
                receiver = details.get('receiver') or details.get('destination')

                if sender == adrs:
                    direction = "OUTGOING"
                    total_sent += amount
                elif receiver == adrs:
                    direction = "INCOMING"
                    total_received += amount
                else:
                    direction = "INTERNAL"

                if sender and sender != adrs:
                    counterparties.append(sender)
                if receiver and receiver != adrs:
                    counterparties.append(receiver)

                comment = details.get('comment') or details.get('forward_payload') or "No comment"
                if comment.startswith('te6cck') or len(comment) > 200:
                    comment = "[Encrypted/Technical data]"
                if comment != "No comment" and comment != "[Encrypted/Technical data]":
                    comments.append(comment)

                transfer = {
                    "id": action.get('action_id', 'N/A'),
                    "trace_id": action.get('trace_id', 'N/A'),
                    "time": datetime.fromtimestamp(action.get('start_utime', 0)).strftime('%Y-%m-%d %H:%M:%S'),
                    "direction": direction,
                    "asset": asset,
                    "amount": round(amount, 4),
                    "from": sender if sender else "N/A",
                    "to": receiver if receiver else "N/A",
                    "status": "SUCCESS" if action.get('success') else "FAILED",
                    "comment": comment
                }
                transfers_list.append(transfer)

    summary['total_sent'] = round(total_sent, 4)
    summary['total_received'] = round(total_received, 4)
    summary['net_change'] = round(total_received - total_sent, 4)
    summary['total_transactions'] = len(transfers_list)

    counter_counts = Counter(counterparties).most_common(5)
    summary['top_counterparties'] = [{'address': addr, 'tx_count': count} for addr, count in counter_counts]

    comment_counts = Counter([c for c in comments if c not in ["No comment", "[Encrypted/Technical data]"]]).most_common(5)
    summary['top_comments'] = [{'comment': comm, 'count': count} for comm, count in comment_counts]

    report['summary'] = summary
    report['transfers'] = transfers_list

    return json.dumps(report, indent=2, ensure_ascii=False)
