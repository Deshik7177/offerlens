import math
import re
from collections import Counter

# Synthetic training examples, grouped by class with equal priors.
NORMAL = [
    "Apply through our careers portal with your CV and portfolio",
    "Software engineering intern paid monthly stipend remote work",
    "Shortlisted candidates will attend a technical interview",
    "Join our design team to work on client projects",
    "We pay a salary with benefits and provide training",
    "Submit your application for review by the hiring manager",
    "No fees required for this internship",
    "Responsibilities include data analysis and preparing reports",
]
REVIEW = [
    "Pay registration fee now for guaranteed placement",
    "Instant selection without interview send money",
    "Guaranteed job pay refundable security deposit today",
    "Urgent hiring limited slots message on whatsapp only",
    "Earn huge income daily no skills required",
    "Send bank details and OTP to confirm your job",
    "Transfer cash immediately to secure your offer letter",
    "Easy money from home instant approval contact telegram",
]


def tokens(text):
    return re.findall(r"[a-z]+", text.lower())


normal, review = [Counter(tokens(" ".join(group))) for group in (NORMAL, REVIEW)]
vocab = normal.keys() | review.keys()


def language_points(text):
    # Multinomial naive Bayes with add-one smoothing and bounded influence.
    odds = sum(math.log((review[w]+1) / (review.total()+len(vocab)))
               - math.log((normal[w]+1) / (normal.total()+len(vocab)))
               for w in tokens(text) if w in vocab)
    return round(20 / (1 + math.exp(-min(50, max(-50, odds)))))


DOMAIN = r"(?:[a-z0-9-]+\.)+[a-z]{2,24}\b"
RULES = [
    (45, "Possible payment demand. Verify before paying.",
     r"\b(?:pay|send|transfer|deposit|remit)\s+(?:us\s+)?(?:(?:(?:₹|rs\.?|inr|\$)\s*)?\d[\d,]*|a fee|to apply|for (?:training|registration|placement))|"
     r"\b(?:registration|application|training|processing|placement|joining|interview)\s+fees?\b|\b(?:refundable|security)\s+deposit\b|(?:₹|rs\.?|inr)\s*[\d,]+\s+(?:for guaranteed|fee|deposit)"),
    (25, "Placement or selection promised in advance.",
     r"\b(?:guaranteed|100\s*%)\s+(?:job|placement|selection)|\b(?:job|placement|selection)\s+guaranteed"),
    (20, "Interview appears to be skipped.", r"\b(?:no|without)\s+(?:an?\s+)?interview\b"),
    (35, "Request for sensitive details.", r"\b(?:send|provide|share|submit)\b.{0,45}\b(?:otp|pin|password|bank details)\b"),
    (10, "Pressure to act quickly.", r"\b(?:limited slots|immediately|pay now|today only)\b"),
]


def assess(ad, company="", website="", email=""):
    text = " ".join(ad.lower().split())
    site = re.search(r"(?<![@\w.-])(?:https?://)?(?:www\.)?("+DOMAIN+r")", (website or text).lower())
    contact = re.search(r"[\w.+-]+@("+DOMAIN+r")", (email or text).lower())
    named = company.strip() or re.search(
        r"(?i)\b(?:company|employer|organisation|organization)\s*[:\-]\s*[a-z0-9]+|\b[\w&]+ (?:pvt\.? ltd|limited|inc|llp)\b", ad)
    missing = [key for key, value in [
        ("Company name", named), ("Website", site), ("Contact email", contact)
    ] if not value]
    findings = []
    cleaned = re.sub(r"\b(?:never|don't|do not|no need to|not required to) pay\b|"
                     r"\bno (?:registration|application|training|processing|placement|joining|interview) fees?\b|"
                     r"\b(?:no|not) guaranteed\b|\b(?:never|do not) share\b", "", text)
    for points, reason, pattern in RULES:
        match = re.search(pattern, cleaned)
        if match:
            findings.append((reason, match.group(), points))
    if site and contact:
        a, b = site[1], contact[1]
        if a != b and not a.endswith("."+b) and not b.endswith("."+a):
            findings.append(("Website and email domains differ.", f"{a} / {b}", 10))
    nlp = language_points(text)
    score = min(100, nlp + 6*len(missing) + sum(row[2] for row in findings))
    return dict(score=score, level="High" if score >= 60 else "Moderate" if score >= 30 else "Low",
                findings=findings, missing=missing, nlp=nlp)
