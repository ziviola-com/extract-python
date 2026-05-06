#!/usr/bin/env python3
"""02 - Async extract example."""
from ziviola_extract import ZiviolaExtract, JobFailedError, TimeoutError

ziviola = ZiviolaExtract()

job = ziviola.create_job(output_format="markdown")
handle = job.attach_file("document.pdf").start()
print(f"Job started: {handle.job_id}")

try:
    status = handle.wait(
        timeout_ms=120_000,
        on_progress=lambda s: print(f"Status: {s['status']}"),
    )
    results = handle.results()
    for doc in results.get("documents", []):
        print(f"Document: {doc['filename']}")
except JobFailedError as e:
    print(f"Job failed: {e.error_message}")
except TimeoutError:
    print("Timed out")
