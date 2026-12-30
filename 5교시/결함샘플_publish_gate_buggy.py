"""5교시 PR 코드 리뷰 훈련용 의도적 결함 샘플 (Harbor Publish Gate)."""



def check_public_leak_buggy(doc_text, internal_keywords):
    if not doc_text:
        return []

    leaked = []
    seen = set()

    for line in doc_text.splitlines():
        for kw in internal_keywords:
            if kw in line and kw not in seen:
                leaked.append(kw)
                seen.add(kw)
    return leaked
