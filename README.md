# HEX4D415A Book Release Guard

Dependency-free Python checks extracted and adapted from the HEX4D415A local book production workflow. Validate ordered production stages and match review records against current SHA-256 digests. The original stage names and four review dimensions are retained for illustrated recipe publications.

## Usage (Python 3.12+)

Clone or download the release source. From its directory:

```python
from book_release_guard import STAGES, advance, sha256_bytes, review_matches

history = advance([], STAGES[0])
recipe = sha256_bytes(b"example recipe")
artifact = sha256_bytes(b"example page")
directive = sha256_bytes(b"example policy")
# An empty review cannot approve any artifact.
assert not review_matches({}, recipe, artifact, directive)
```

Run tests: `python -m unittest -v`.

## Scope and limits

This is a metadata consistency check, not an authorization system. History and review records are caller supplied; a fabricated record can pass. The caller must authenticate reviewers, protect history and current digests, verify the actual artifact bytes and bind approvals to the intended release. No signatures, storage, PDF generation, asset processing, recipe data, nutrition calculation or AI review. No proof of image quality, legal compliance, nutritional accuracy, or real human approval. The helper release_ready only checks structural metadata, never publishes anything. Empty history is valid for a new job but not for release.

## License

Apache-2.0. See LICENSE and NOTICE.

## Commercial roadmap

AI Book Factory: planned USD 199 per workstation, perpetual license for a specified major version. The complete product is not released or offered for purchase. This module is free.
## 0.2.0-beta.1: audit_pages checks ordered expected IDs, current hashes and recorded review history across a bounded page manifest. Metadata matches do not authenticate reviewers or approve commercial release.
