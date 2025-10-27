import requests

urls = [
    "https://hf.space/embed/Myselfandme/camemBERT-finetuned-summarization-fr/api/predict",
    "https://hf.space/run/Myselfandme/camemBERT-finetuned-summarization-fr/api/predict",
    "https://huggingface.co/spaces/Myselfandme/camemBERT-finetuned-summarization-fr/api/predict",
]

for u in urls:
    try:
        print('POST ->', u)
        r = requests.post(u, json={"data": ["Explique en une phrase la maladie Grippe pour un patient."]}, timeout=10)
        print('STATUS', r.status_code)
        try:
            print('JSON:', r.json())
        except Exception:
            print('TEXT:', r.text[:500])
    except Exception as e:
        print('ERROR', e)
    print('\n---\n')
