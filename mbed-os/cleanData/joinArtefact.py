def joinIssue(item):

    if not item.get("comments"):
        return ""
    title = item.get("title", "")
    body = item.get("body", "")

    comments = item.get("comments", [])
    comments_text = " ".join(
        c.get("body", "") for c in comments if c.get("body")
    )

    doc = f"{title}. {body}. {comments_text}"

    return doc.strip()

def joinPullRequest(item):

    if not item.get("comments") and not item.get("reviews"):
        return ""
    title = item.get("title", "")
    body = item.get("body", "")

    comments = item.get("comments", [])
    comments_text = " ".join(
        c.get("body", "") for c in comments if c.get("body")
    )

    reviews = item.get("reviews", [])
    texts = []
    for review in reviews:
        if review.get("body"):
            texts.append(review["body"])

        for comment in review.get("comments", []):
            if comment.get("body"):
                texts.append(comment["body"])

    reviews_text = " ".join(texts)

    doc = f"{title}. {body}. {comments_text}. {reviews_text}"

    return doc.strip()

def joinDiscussion(item):

    if not item.get("comments"):
        return ""
    title = item.get("title", "")
    body = item.get("body", "")

    comments = item.get("comments", [])
    texts = []
    for comment in comments:
        if comment.get("body"):
            texts.append(comment["body"])

        for reply in comment.get("replies", []):
            if reply.get("body"):
                texts.append(reply["body"])

    comments_text = " ".join(texts)

    doc = f"{title}. {body}. {comments_text}"

    return doc.strip()

