# Plan: gym research assistant (RAG)

## Goal

A web app where gym beginners ask about training, hypertrophy, diet, protein and rest, and get answers from open-access research with citations. It should be cheap to run and something I can explain in interviews.

## How it works

    BUILD (on my laptop)
    Europe PMC -> papers.csv -> XML -> clean text -> chunks -> embeddings -> Postgres

    QUERY (on the web app)
    question -> embedding -> search Postgres -> top passages -> Claude -> answer + sources

## Tech stack

| Part | Tool |
|---|---|
| Language | Python |
| Papers | Europe PMC API |
| Embeddings | fastembed, `bge-small-en-v1.5` (local, free, 384 numbers per vector) |
| Database | Postgres + pgvector on Neon (free tier) |
| Answers | Claude Haiku 5.5 |
| Web page | Streamlit, on Streamlit Community Cloud |

## Steps

Get steps 1-7 working on about 10 papers, then scale to about 100.

### 0. Prototype (done)
- [x] `rag.py` with file-based search
- [x] `get_one.py` downloads one paper; search works on it

### 1. Collect
- [ ] `collect.py`: search Europe PMC topic by topic (CC BY, open access)
- [ ] Save ID, title, authors, year, study type, license and link to `data/papers.csv`
- Done when: the CSV has candidates for each topic
- Learn: how I chose sources

### 2. Filter
- [ ] Mark each paper keep or drop (drop animal, patient and off-topic studies)
- Done when: about 10 papers are marked keep
- Learn: why data quality beats quantity

### 3. Download
- [ ] `download.py`: fetch XML for kept papers into `data/raw/`
- [ ] Retry on server errors; skip files already downloaded
- Done when: running it twice downloads nothing new

### 4. Parse and chunk
- [ ] Extract text by section, without reference lists
- [ ] Split by paragraph, about 1,200 characters per passage
- [ ] Check no passage exceeds the model's 512-token limit
- Done when: no passage starts mid-word
- Learn: chunking trade-offs

### 5. Database
- [ ] Create a Neon project; put the connection string in `.env`
- [ ] Add `.env` to `.gitignore` if it isn't there
- [ ] Create the tables:

```sql
CREATE EXTENSION vector;

CREATE TABLE papers (
  id text PRIMARY KEY,
  title text, authors text, year int,
  study_type text, license text, url text
);

CREATE TABLE chunks (
  id bigserial PRIMARY KEY,
  paper_id text REFERENCES papers(id),
  section text,
  content text,
  embedding vector(384)
);
```

### 6. Ingest and search
- [ ] `ingest()` writes rows, and is safe to run twice
- [ ] `retrieve()` uses semantic search:

```sql
SELECT p.title, p.url, c.content
FROM chunks c JOIN papers p ON p.id = c.paper_id
ORDER BY c.embedding <=> %s
LIMIT 4;
```

- Learn: embeddings, cosine distance, when to add an HNSW index

### 7. Evaluate retrieval
- [ ] `eval/questions.csv`: 30 beginner questions, each with the paper that should be found
- [ ] Script that reports how often that paper is in the top 4
- Done when: I have a baseline score

### 8. Improve
- [ ] Try one change, such as hybrid (keyword + vector) search
- [ ] Revisit semantic chunking: compare with paragraph chunking on the same questions
- [ ] Record before and after scores in the README

### 9. Answers
- [ ] Set up a Claude API key and a monthly spend limit
- [ ] Switch to Haiku 5.5 and remove the fallback settings
- [ ] Cite sources, admit gaps, and flag conflicting or weak evidence
- [ ] Send injury, pain and drug questions to a professional

### 10. Web app
- [ ] Onboarding form: body weight, height, sex, age, activity level, training experience and goal (bulk, cut, maintain)
- [ ] Show BMI, noting it can't tell muscle from fat
- [ ] Calculate targets in code, not in the LLM: protein = body weight x g/kg range from the cited research; estimated maintenance calories (Mifflin-St Jeor) adjusted for goal
- [ ] Pass the profile and calculated targets to Claude so answers use them (e.g. 1.6-2.2 g/kg at 70 kg = 112-154 g a day)
- [ ] Keep the profile only for the visit; don't store or log it; tell users it is sent to Claude
- [ ] No calorie-deficit targets for under-18s or underweight users; refer them to a professional
- [ ] `app.py`: question box, answer, sources with links
- [ ] Limit question length and questions per visitor

### 11. Ship
- [ ] Deploy to Streamlit Community Cloud, with keys in its secrets
- [ ] Credit every paper and its license
- [ ] README with architecture diagram, scores and a demo link

## Later ideas
- Short practical guides I write myself (starter program, exercise cues, food examples), labelled separately from research
- Rank meta-analyses above weaker studies
