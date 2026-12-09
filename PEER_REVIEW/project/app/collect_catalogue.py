import gzip
import json
import random
import re
from pathlib import Path
from datetime import date

#run from the project root with: python -m app.collect_catalogue

#config
ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "raw/ol_dump_works_2026-11-30.txt.gz" #https://openlibrary.org/developers/dumps download works dump, place in raw, change name
OUTPUT_FILE = ROOT / "data/market_catalogue.json"

BOOKS_PER_GENRE = 100
MIN_DESCRIPTION_WORDS = 40
MAX_DESCRIPTION_WORDS = 300

MIN_YEAR = 2000
MAX_YEAR = 2026
ALLOW_UNKNOWN_YEAR = True

SEED = 42

#set to e.g. 500000 for a quick test
# 1000000 should be enough for 100 of each genre
#set to None to process the entire dump
MAX_LINES = 1000000

GENRE_KEYWORDS = {
    "fantasy": [
        "fantasy",
        "fantasy fiction",
        "fantasy literature",
        "epic fantasy",
        "urban fantasy",
        "high fantasy"
    ],
    "mystery": [
        "mystery",
        "mystery fiction",
        "detective fiction",
        "detective and mystery stories",
        "mystery and detective stories",
        "cozy mystery",
        "crime fiction"
    ],
    "romance": [
        "romance",
        "romance fiction",
        "romance novels",
        "love stories",
        "contemporary romance",
        "historical romance"
    ]
}

rng = random.Random(SEED)

#extract and clean
def get_description(work):
    description = work.get("description", "")

    #Open Library descriptions can be strings or dictionaries
    if isinstance(description, dict):
        description = description.get("value", "")

    if not isinstance(description, str):
        return ""

    description = " ".join(description.split())

    return description

#get publication year
def get_publication_year(work):
    raw_date = str(work.get("first_publish_date", ""))

    match = re.search(r"\b\d{4}\b", raw_date)

    return int(match.group()) if match else None

#identify relevant genres
def get_genres(subjects):
    normalized = {
        subject.strip().lower()
        for subject in subjects
        if isinstance(subject, str)
    }

    matches = []

    for genre, keywords in GENRE_KEYWORDS.items():
        if any(keyword in normalized for keyword in keywords):
            matches.append(genre)

    return matches

#from open library to market_catalogue
def process_work(work, key):
    title = work.get("title", "")

    if not isinstance(title, str) or not title.strip():
        return None

    subjects = work.get("subjects", [])

    if not isinstance(subjects, list):
        return None

    genres = get_genres(subjects)

    if not genres:
        return None

    description = get_description(work)

    if len(description.split()) < MIN_DESCRIPTION_WORDS:
        return None

    year = get_publication_year(work)

    if year is None:
        if not ALLOW_UNKNOWN_YEAR:
            return None
    elif not MIN_YEAR <= year <= MAX_YEAR:
        return None

    #limit very long descriptions
    description = " ".join(
        description.split()[:MAX_DESCRIPTION_WORDS]
    )

    return {
        "id": key.split("/")[-1],
        "title": title.strip(),
        "genres": genres,
        "publication_year": year,
        "description": description,
        "subjects": [
            subject for subject in subjects
            if isinstance(subject, str)
        ],
        "source_url": f"https://openlibrary.org{key}"
    }


def main():

    samples = {
        genre: [] for genre in GENRE_KEYWORDS
    }

    eligible_counts = {
        genre: 0 for genre in GENRE_KEYWORDS
    }

    malformed = 0
    processed = 0

    print(f"Reading {INPUT_FILE.name}...")

    with gzip.open(
        INPUT_FILE,
        "rt",
        encoding="utf-8",
        errors="replace"
    ) as f:

        for line_number, line in enumerate(f, start=1):

            if MAX_LINES is not None and line_number > MAX_LINES:
                break

            processed = line_number

            try:
                record_type, key, revision, modified, raw_json = (
                    line.rstrip("\n").split("\t", 4)
                )

                if record_type == "/type/work":
                    work = json.loads(raw_json)
                    book = process_work(work, key)

                    if book is not None:

                        for genre in book["genres"]:

                            eligible_counts[genre] += 1
                            sample = samples[genre]

                            #reservoir sampling
                            if len(sample) < BOOKS_PER_GENRE:
                                sample.append(book)

                            else:
                                index = rng.randrange(
                                    eligible_counts[genre]
                                )

                                if index < BOOKS_PER_GENRE:
                                    sample[index] = book

            except (ValueError, TypeError, AttributeError):
                malformed += 1

            if line_number % 1_000_000 == 0:
                print(
                    f"Processed {line_number:,} records | "
                    f"Eligible: {eligible_counts}"
                )

    #merge samples and remove duplicate works
    unique_books = {}

    for sample in samples.values():
        for book in sample:
            unique_books[book["id"]] = book

    books = sorted(
        unique_books.values(),
        key=lambda book: book["id"]
    )

    catalogue = {
        "metadata": {
            "sampling_method": "Reservoir sampling per genre",
            "random_seed": SEED,
            "records_processed": processed,
            "malformed_records": malformed,
            "eligible_records_per_genre": eligible_counts,
            "books_per_genre_target": BOOKS_PER_GENRE,
            "filters": {
                "min_description_words": MIN_DESCRIPTION_WORDS,
                "max_description_words": MAX_DESCRIPTION_WORDS,
                "min_year": MIN_YEAR,
                "max_year": MAX_YEAR,
                "allow_unknown_year": ALLOW_UNKNOWN_YEAR,
                "genre_keywords": GENRE_KEYWORDS
            },
            "total_books": len(books)
        },
        "books": books
    }

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(
            catalogue,
            f,
            ensure_ascii=False,
            indent=2
        )

    print("\nProcessing complete.")
    print(f"Records processed: {processed:,}")
    print(f"Malformed records: {malformed:,}")

    for genre in GENRE_KEYWORDS:
        print(
            f"{genre.capitalize()}: "
            f"{len(samples[genre])} sampled from "
            f"{eligible_counts[genre]:,} eligible records"
        )

    print(f"Unique books: {len(books)}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
