"""Isolated book production history and review-metadata checks."""
import hashlib
import re

STAGES=("CATALOG_VALIDATED","ART_DIRECTED","IMAGE_GENERATED","IMAGE_REVIEWED","PAGE_RENDERED","PAGE_REVIEWED","OWNER_APPROVED","BOOK_ASSEMBLED","COMMERCIAL_RELEASE_APPROVED")
REVIEW_FIELDS=("identity","realism","layout","nutrition")

def require(condition,message):
    if not condition:raise ValueError(message)

def validate_history(history):
    require(isinstance(history,list) and len(history)<=len(STAGES),"Invalid stage history")
    require(tuple(history)==STAGES[:len(history)],"Skipped, repeated or reordered stage")
    return True

def advance(history,stage):
    validate_history(history)
    require(len(history)<len(STAGES) and stage==STAGES[len(history)],"Unexpected next stage")
    return [*history,stage]

def sha256_bytes(data):
    require(isinstance(data,bytes),"Expected bytes")
    return hashlib.sha256(data).hexdigest()

def valid_digest(value):
    return isinstance(value,str) and re.fullmatch(r"[0-9a-f]{64}",value) is not None

def review_matches(record,recipe_hash,artifact_hash,directive_hash):
    """Match review metadata against caller-computed current hashes."""
    if not isinstance(record,dict) or not all(map(valid_digest,(recipe_hash,artifact_hash,directive_hash))):
        return False
    reviewer=record.get("reviewer")
    return bool(record.get("decision")=="approved" and
        record.get("recipe_sha256")==recipe_hash and
        record.get("artifact_sha256")==artifact_hash and
        record.get("directive_sha256")==directive_hash and
        isinstance(reviewer,str) and 0<len(reviewer.strip())<=256 and
        all(record.get(k) is True for k in REVIEW_FIELDS))

def release_ready(history,record,recipe_hash,artifact_hash,directive_hash):
    validate_history(history)
    return tuple(history)==STAGES and review_matches(record,recipe_hash,artifact_hash,directive_hash)

def audit_pages(pages,expected_ids):
    """Check ordered page identity and current metadata hashes; never authorize release."""
    require(isinstance(expected_ids,list) and 1<=len(expected_ids)<=1000,"Invalid expected IDs")
    require(all(isinstance(x,str) and 1<=len(x)<=128 for x in expected_ids),"Invalid ID")
    require(len(set(expected_ids))==len(expected_ids),"Duplicate expected ID")
    require(isinstance(pages,list) and len(pages)==len(expected_ids),"Page count mismatch")
    issues=[]
    for i,(page,ident) in enumerate(zip(pages,expected_ids)):
        require(isinstance(page,dict),"Invalid page")
        if page.get("id")!=ident:issues.append({"index":i,"reason":"identity_or_order"});continue
        try:ok=release_ready(page.get("history"),page.get("review"),page.get("recipe_sha256"),page.get("artifact_sha256"),page.get("directive_sha256"))
        except ValueError:ok=False
        if not ok:issues.append({"index":i,"reason":"history_or_review"})
    return {"checked":len(pages),"issues":issues,"metadata_matches":not issues,"approved":False}
