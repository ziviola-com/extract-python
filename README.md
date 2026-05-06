# ziviola-extract (Python)

Official Python SDK for the [Ziviola](https://ziviola.com) Extract API — extract text and structured data from documents.

## Requirements

- Python 3.9+

## Installation

```bash
pip install ziviola-extract
```

## Quick Start

```python
from ziviola_extract import ZiviolaExtract

ziviola = ZiviolaExtract()  # reads ZIVIOLA_EXTRACT_API_KEY

result = ziviola.extract("document.pdf", output_format="markdown")
print(result.to_text())
result.to_file("output.md")
```

## Async Jobs

```python
job = ziviola.create_job()
job.attach_file("document.pdf")
handle = job.start()
status = handle.wait()
```

## Webhooks

```python
from ziviola_extract import verify_webhook_signature

verify_webhook_signature(payload, signature, secret)
```

## Environment Variables

| Variable | Description |
|---|---|
| `ZIVIOLA_EXTRACT_API_KEY` | Your Ziviola API key |

## License

MIT
