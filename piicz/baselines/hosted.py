import argparse
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

from ..data import Doc, read
from ..prompt import messages, parse

URL = 'https://api.openai.com/v1/chat/completions'


def answer(client: httpx.Client, model: str, doc: Doc) -> dict:
    """One document through a hosted model with the prompt the local models get; no examples, no training."""
    for attempt in range(15):  # waits up to about ten minutes for an outage to pass
        try:
            response = client.post(URL, json={'model': model, 'messages': messages(doc.text)})
        except httpx.TransportError:  # a timeout or a dropped connection
            time.sleep(min(2**attempt, 60))
            continue
        if response.status_code == 200:
            output = response.json()['choices'][0]['message']['content'] or ''
            spans, unusable = parse(output, doc.text)
            return {'id': doc.id, 'spans': spans, 'unusable': unusable, 'output': output}
        time.sleep(min(2**attempt, 60))  # rate limit or a passing server error
    raise RuntimeError(f'no answer for {doc.id}')


def main() -> None:
    parser = argparse.ArgumentParser(description='A hosted model as a reference point: the same prompt, untuned. '
                                                 'Only for public or generated data, since the text leaves the machine.')
    parser.add_argument('--model', default='gpt-5-mini')
    parser.add_argument('--data', nargs='+', default=['data/v3/test.jsonl'])
    parser.add_argument('--out', required=True, help='directory for one result file per data file')
    parser.add_argument('--limit', type=int, help='use only the first N documents of every file')
    parser.add_argument('--parallel', type=int, default=8)
    args = parser.parse_args()

    headers = {'Authorization': f'Bearer {os.environ["OPENAI_API_KEY"]}'}
    with httpx.Client(headers=headers, timeout=300) as client, ThreadPoolExecutor(args.parallel) as pool:
        for path in args.data:
            docs = read(path)[: args.limit]
            target = Path(args.out, f'{Path(path).parent.name}-{Path(path).stem}.jsonl')
            target.parent.mkdir(parents=True, exist_ok=True)
            # a run that stopped half-way goes on where it stopped
            done = {json.loads(line)['id'] for line in target.read_text(encoding='utf-8').splitlines()} if target.exists() else set()
            docs = [d for d in docs if d.id not in done]
            with open(target, 'a', encoding='utf-8') as f:
                rows = pool.map(lambda doc: answer(client, args.model, doc), docs)
                f.writelines(json.dumps(row, ensure_ascii=False) + '\n' for row in rows)
            print(f'{target}: {len(docs)} documents added to {len(done)}', flush=True)


if __name__ == '__main__':
    main()
