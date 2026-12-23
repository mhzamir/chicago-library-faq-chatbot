# Chicago Library FAQ Chatbot

An AI chatbot that answers common library questions for Chicago-area public and academic libraries, using information from their official websites.

**Live app:** https://chicago-library-faq-chatbot.streamlit.app/

Ask questions like:

- "How do I renew my Chicago Public Library books?"
- "How can I talk to a UIC librarian?"
- "Can visitors use the University of Chicago Library?"
- "How do I contact Dominican University's library?"

Every answer shows its **source link**, so users can verify it on the library's own website. This is retrieval-based AI: the chatbot finds the most relevant official FAQ page instead of inventing an answer.

## Why this project (LIS perspective)

Libraries answer the same directional and policy questions thousands of times: renewals, cards, hours, study rooms, interlibrary loan, printing, research help. A source-cited FAQ chatbot can handle routine questions 24/7 while librarians focus on research consultations and instruction. Comparing public-library and academic-library FAQs also shows how services and policies differ across library types.

## Libraries included

The live app currently answers **57 FAQ questions across all 16 libraries** below, each with an official source link.

Public:
- Chicago Public Library

Academic (Chicago area):
- University of Illinois Chicago (UIC) Library
- University of Chicago Library
- Northwestern University Libraries
- DePaul University Library
- Loyola University Chicago Libraries
- Dominican University Rebecca Crown Library
- Chicago State University Library
- Northeastern Illinois University Library
- Illinois Institute of Technology Galvin Library
- Roosevelt University Library
- Columbia College Chicago Library
- City Colleges of Chicago Libraries
- North Park University Brandel Library
- Saint Xavier University Library
- Concordia University Chicago Library

The source list lives in `data/sources.json`. Add a library by adding one entry with its FAQ/help URLs, then re-run the collector.

## How it works

1. `src/collect.py` visits the official FAQ/help pages listed in `data/sources.json`, respecting each site's `robots.txt`, with a polite delay between requests. It saves page text to `data/pages.json`.
2. `src/chatbot.py` converts questions and FAQ entries into TF-IDF vectors (scikit-learn) and returns the closest match with its source URL and a confidence score.
3. `app.py` is a Streamlit web interface with a library filter.
4. `src/evaluate.py` tests the chatbot on sample questions and reports accuracy.

No API key is needed and nothing is sent to a third-party AI service. An optional upgrade path (sentence embeddings or an LLM that answers only from retrieved pages) is described below.

## Quick start

```bash
git clone <your-repo-url>
cd chicago-library-faq-chatbot
pip install -r requirements.txt

# Option A: use the included FAQ data immediately
streamlit run app.py

# Option B: collect fresh data from library websites first
python src/collect.py
streamlit run app.py

# Or use the command-line chatbot
python src/chatbot.py "How do I renew my books?"
```

## Project structure

```text
chicago-library-faq-chatbot/
├── README.md
├── app.py                  # Streamlit web app
├── requirements.txt
├── data/
│   ├── sources.json        # libraries + official FAQ/help URLs
│   └── faqs.json    # FAQ entries for all 16 libraries with source links
├── src/
│   ├── collect.py          # polite web collector (robots.txt aware)
│   ├── chatbot.py          # TF-IDF retrieval chatbot + CLI
│   └── evaluate.py         # accuracy test on sample questions
├── tests/
│   └── test_chatbot.py
└── results/
    └── README.md           # where evaluation results go
```

## Evaluation

`src/evaluate.py` runs a set of test questions with known correct libraries/topics and reports top-1 accuracy. Record results, failure examples, and fixes in `results/`.

Suggested research questions:

- Do public-library and academic-library questions get confused with each other?
- Which topics (hours, renewals, rooms, printing) are hardest to match?
- How often is the top answer correct when the user names the library vs. when they do not?

## Responsible use

- Answers come only from official library pages and always cite the source.
- Hours and policies change. The chatbot should display "check the source link for current information," especially for hours.
- The collector respects `robots.txt`, identifies itself, and waits between requests.
- Do not republish large amounts of copyrighted website text. This repo stores short FAQ summaries and links; collected page text is for local indexing.
- This is a learning/portfolio project, not an official service of any library listed.

## Roadmap

- [ ] Sentence-embedding search (Hugging Face `all-MiniLM-L6-v2`) for meaning-based matching
- [ ] Optional LLM answer generation grounded only in retrieved pages, with citations
- [ ] Branch-level hours for Chicago Public Library locations
- [ ] Spanish-language questions
- [ ] Accessibility check: screen-reader friendly interface and plain-language answers

## License

MIT. Library names belong to their institutions; FAQ content belongs to each library.
