"""Список усіх файлів Hermann Schachner на Wikimedia Commons → data/commons/hermannschachner.txt
(по одній назві файлу в рядку). Повільно, з паузами, бо API Commons обмежує частоту запитів."""
import json, time, urllib.request, urllib.parse, sys
out = sys.argv[1]
UA = {'User-Agent': 'BryophyteSiteBuilder/1.0 (static site build script)'}
titles, cont = [], {}
while True:
    q = {'action': 'query', 'format': 'json', 'list': 'allimages', 'aiuser': 'HermannSchachner', 'aisort': 'timestamp',
         'ailimit': '500', 'aiprop': '', **cont}
    for attempt in range(6):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(
                'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(q), headers=UA), timeout=60))
            break
        except Exception as e:
            time.sleep(10 + attempt * 10)
    else:
        # Не зупиняємо збірку сайту: просто лишаємо попередній список (або без значків).
        print('API Commons недоступний, список фото не оновлено'); sys.exit(0)
    titles += [x['name'] for x in d['query']['allimages']]
    print(len(titles), flush=True)
    if 'continue' not in d: break
    cont = d['continue']; time.sleep(3)
import os
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, 'w', encoding='utf-8').write('\n'.join(titles) + '\n')
