import argparse
import re
from collections.abc import Callable

from piicz import llm, tagging
from piicz.data import Doc, Span

# An off-the-shelf detector's categories -> our labels. It has one category for every private date and one for
# every account-like number; a category without a counterpart (URLs) is dropped.
PRIVACY_FILTER = {
    'private_person': 'PERSON', 'private_address': 'ADDRESS', 'private_email': 'EMAIL', 'private_phone': 'PHONE',
    'account_number': 'BANK_ACCOUNT', 'secret': 'ID_DOCUMENT', 'private_date': 'DATE_OF_BIRTH',
}  # fmt: skip
# GLiNER takes the entity types as free text: our labels in plain English
GLINER = {
    'person': 'PERSON', 'full address': 'ADDRESS', 'phone number': 'PHONE', 'email': 'EMAIL',
    'national identification number': 'BIRTH_NUMBER', 'date of birth': 'DATE_OF_BIRTH',
    'personal tax identification number': 'PERSONAL_TAX_ID', 'vehicle registration plate': 'LICENCE_PLATE',
    'bank account number': 'BANK_ACCOUNT', 'identity card number': 'ID_DOCUMENT', 'passport number': 'ID_DOCUMENT',
    'credit card number': 'CARD', 'voucher code': 'VOUCHER', 'company registration number': 'COMPANY_ID',
    'company tax identification number': 'COMPANY_TAX_ID', 'payment reference number': 'VAR_SYMBOL',
    'invoice number': 'INVOICE',
}  # fmt: skip


def privacy_filter(name: str) -> Callable[[str], list[Span]]:
    """OpenAI Privacy Filter with its own decoder (constrained Viterbi with the calibration shipped with the model),
    from the package at github.com/openai/privacy-filter."""
    from huggingface_hub import snapshot_download
    from opf._api import OPF

    checkpoint = snapshot_download(name, revision=llm.REVISIONS.get(name), allow_patterns=['original/*'])
    detector = OPF(model=f'{checkpoint}/original', device='cuda' if llm.device() == 'cuda' else 'cpu')
    detector.redact('Jan Novák')  # the model is loaded on first use; do it before any document is timed

    def detect(text: str) -> list[Span]:
        found = detector.redact(text).detected_spans
        return tagging.whole({Span(s.start, s.end, PRIVACY_FILTER[s.label]) for s in found if s.label in PRIVACY_FILTER}, text)

    return detect


def gliner(name: str) -> Callable[[str], list[Span]]:
    from gliner import GLiNER

    model = GLiNER.from_pretrained(name, revision=llm.REVISIONS.get(name)).to(llm.device())

    def detect(text: str) -> list[Span]:
        words, found = list(re.finditer(r'\S+', text)), []
        for i in range(0, len(words), 150):  # the model reads 384 of its own tokens at a time
            start, end = words[i].start(), words[min(i + 150, len(words)) - 1].end()
            for entity in model.predict_entities(text[start:end], list(GLINER), threshold=0.5):
                found.append(Span(start + entity['start'], start + entity['end'], GLINER[entity['label']]))
        return found

    return detect


def encoder(path: str) -> Callable[[str], list[Span]]:
    """A token classifier trained by train_encoder.py with --save-model, from its output directory."""
    from transformers import AutoModelForTokenClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(path)
    model = AutoModelForTokenClassification.from_pretrained(path).to(llm.device())
    return lambda text: next(tagging.tag(model, tokenizer, [Doc('', text)]))['spans']


DETECTORS = {
    'privacy-filter': (privacy_filter, 'openai/privacy-filter'),
    'gliner': (gliner, 'urchade/gliner_multi_pii-v1'),
    'encoder': (encoder, None),
}


def main() -> None:
    parser = argparse.ArgumentParser(description='Tag documents with a ready detector: one detect() call per document.')
    parser.add_argument('--detector', required=True, choices=DETECTORS)
    parser.add_argument('--model', help='another checkpoint of the same kind; for an encoder its directory')
    parser.add_argument('--data', nargs='+', default=['data/v3/test.jsonl'])
    parser.add_argument('--out', required=True, help='directory for one result file per data file')
    parser.add_argument('--limit', type=int, help='use only the first N documents of every file')
    args = parser.parse_args()

    build, default = DETECTORS[args.detector]
    detect = build(args.model or default)
    print('device:', llm.device_name(), flush=True)
    llm.tag_files(lambda docs: ({'id': d.id, 'spans': detect(d.text)} for d in docs), args.data, args.out, args.limit,
                  batch_size=1)


if __name__ == '__main__':
    main()
