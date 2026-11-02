import re
import nltk
import spacy
from functools import lru_cache

# ==================================================
# MODEL
# ==================================================

@lru_cache(maxsize=1)
def load_nlp():
    return spacy.load("en_core_web_sm")


def extract_claims_from_article(article):
    nlp = load_nlp()

    # ==================================================
    # CONFIG
    # ==================================================

    NON_FACTUAL_PHRASES = {
        "i think",
        "in my opinion",
        "maybe",
        "perhaps",
        "might be",
        "could be"
    }

    REPORTING_VERBS = {
        "say",
        "tell",
        "report",
        "claim",
        "state",
        "announce",
        "mention",
        "argue",
        "explain",
        "confirm",
        "warn",
        "reveal",
        "show",
        "find",
        "believe",
        "predict",
        "indicate"
    }

    BAD_SUBJECTS = {
        "it",
        "he",
        "she",
        "they",
        "this",
        "that",
        "these",
        "those",
        "which",
        "who"
    }

    # ==================================================
    # LOAD ARTICLE
    # ==================================================

    # Fix weird whitespace/newlines
    article = re.sub(r"\r\n", "\n", article)
    article = re.sub(r"\n{2,}", "\n", article)

    article = re.sub(
        r'([.!?])\s*\n([A-Z])',
        r'\1 \2',
        article
    )

    article = re.sub(
        r'\s+',
        ' ',
        article
    ).strip()

    sentences = nltk.sent_tokenize(article)

    # ==================================================
    # HELPERS
    # ==================================================

    def clean_sentence(sentence):

        sentence = sentence.strip()

        prefixes = [
            "LIVE updates:",
            "Live updates:",
            "Breaking:",
            "Watch:",
            "Explained:",
            "Analysis:"
        ]

        for prefix in prefixes:

            if prefix in sentence:

                sentence = sentence.split(
                    prefix,
                    1
                )[1].strip()

        sentence = re.sub(
            r"\s+",
            " ",
            sentence
        )

        return sentence


    def is_headline(sentence):

        sentence = sentence.strip()

        if len(sentence.split()) <= 10:

            doc = nlp(sentence)

            verbs = sum(
                1
                for token in doc
                if token.pos_ == "VERB"
            )

            if verbs == 0:
                return True

        return False


    def is_fact_checkable(sentence):

        doc = nlp(sentence)

        has_verb = any(
            token.pos_ == "VERB"
            for token in doc
        )

        has_entity = len(doc.ents) > 0

        has_number = any(
            token.like_num
            for token in doc
        )

        return (
            has_verb and
            (
                has_entity or
                has_number
            )
        )

    # ==================================================
    # ENTITY EXTRACTION
    # ==================================================

    def extract_entities(doc):

        entities = []
        seen = set()

        for ent in doc.ents:

            key = (
                ent.text,
                ent.label_
            )

            if key in seen:
                continue

            seen.add(key)

            entities.append({
                "text": ent.text,
                "label": ent.label_
            })

        return entities

    # ==================================================
    # NUMBER EXTRACTION
    # ==================================================

    def extract_numbers(doc):

        numbers = []

        for ent in doc.ents:

            if ent.label_ in {
                "CARDINAL",
                "DATE",
                "TIME",
                "MONEY",
                "PERCENT",
                "QUANTITY",
                "ORDINAL"
            }:

                numbers.append({
                    "value": ent.text,
                    "type": ent.label_
                })

        return numbers

    # ==================================================
    # ATTRIBUTED CLAIMS
    # ==================================================

    def extract_attributed_claims(doc):

        claims = []

        for token in doc:

            if (
                token.pos_ != "VERB"
                or token.lemma_.lower()
                not in REPORTING_VERBS
            ):
                continue

            source = None

            for child in token.children:

                if child.dep_ in (
                    "nsubj",
                    "nsubjpass"
                ):

                    source = " ".join(
                        t.text
                        for t in child.subtree
                    )

            claim_text = None

            # said that...
            for child in token.children:

                if child.dep_ in (
                    "ccomp",
                    "xcomp"
                ):

                    claim_text = " ".join(
                        t.text
                        for t in child.subtree
                    )

            # possibility of...
            if not claim_text:

                subtree = " ".join(
                    t.text
                    for t in token.subtree
                )

                match = re.search(
                    r"possibility of (.*)",
                    subtree,
                    re.IGNORECASE
                )

                if match:

                    claim_text = match.group(1).strip()

            if source and claim_text:

                claims.append({
                    "source": source,
                    "claim": claim_text
                })

        return claims

    # ==================================================
    # OPTIONAL SVO (DEBUGGING ONLY)
    # ==================================================

    def extract_svo(doc):

        triples = []

        for token in doc:

            if token.pos_ != "VERB":
                continue

            if "-" in token.text:
                continue

            if len(token.lemma_) < 4:
                continue

            if token.lemma_.lower() in REPORTING_VERBS:
                continue

            subject = None
            obj = None

            # active subject
            for child in token.children:

                if child.dep_ == "nsubj":

                    subject = " ".join(
                        t.text
                        for t in child.subtree
                    )

            # passive object
            for child in token.children:

                if child.dep_ == "nsubjpass":

                    obj = " ".join(
                        t.text
                        for t in child.subtree
                    )

            # passive agent
            for child in token.children:

                if child.dep_ == "agent":

                    for grand in child.children:

                        if grand.dep_ == "pobj":

                            subject = " ".join(
                                t.text
                                for t in grand.subtree
                            )

            # object
            for child in token.children:

                if child.dep_ in (
                    "dobj",
                    "obj",
                    "attr"
                ):

                    obj = " ".join(
                        t.text
                        for t in child.subtree
                    )

            if (
                subject
                and subject.lower()
                not in BAD_SUBJECTS
            ):

                triples.append({
                    "subject": subject,
                    "verb": token.lemma_,
                    "object": obj
                })

        return triples

    # ==================================================
    # PROPOSITIONS
    # ==================================================

    def extract_propositions(doc):

        propositions = []

        for sent in doc.sents:

            text = sent.text.strip()

            if len(text.split()) >= 4:

                propositions.append(text)

        return propositions

    # ==================================================
    # MAIN PROCESSING
    # ==================================================

    results = []

    for sentence in sentences:

        sentence = clean_sentence(sentence)

        if not sentence:
            continue

        if sentence.endswith("?"):
            continue

        if is_headline(sentence):
            continue

        lower = sentence.lower()

        if any(
            phrase in lower
            for phrase in NON_FACTUAL_PHRASES
        ):
            continue

        doc = nlp(sentence)

        if not is_fact_checkable(sentence):
            continue

        attributed = extract_attributed_claims(doc)

        propositions = extract_propositions(doc)

        # Best query for Google Fact Check API

        if attributed:

            fact_check_query = attributed[0]["claim"]

        elif propositions:

            fact_check_query = propositions[0]

        else:

            fact_check_query = sentence

        result = {

            "sentence": sentence,

            "fact_check_query": fact_check_query,

            "entities": extract_entities(doc),

            "numbers": extract_numbers(doc),

            "attributed_claims": attributed,

            # keep for debugging
            "propositions": propositions,

            # optional debugging
            "svo": extract_svo(doc)
        }

        results.append(result)

    # ==================================================
    # DEDUPLICATION
    # ==================================================

    final_results = []
    seen = set()

    for item in results:

        key = item["fact_check_query"].lower()

        if key in seen:
            continue

        seen.add(key)

        final_results.append(item)

    return final_results