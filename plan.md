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

Steps 1-7 work on 16 papers. Scale towards about 100 as gaps show up.

### Done
- [x] 1. Collect: `src/collect.py` searches topic by topic into `data/papers.csv`
- [x] 2. Filter: 16 papers marked keep (first pass judged from titles; still to skim)
- [x] 3. Download: `src/download.py`, with retries, skipping existing files
- [x] 4. Parse and chunk: by section and paragraph, all under 512 tokens
- [x] 5. Database: Neon Postgres + pgvector (`schema.sql`)
- [x] 6. Ingest and search: same top 4 as the earlier NumPy search on all 78 questions

### Coverage gaps
- [ ] Weekly sets for hypertrophy, frequency and splits, progression, creatine safety

### 7. Evaluate retrieval
- [x] `eval/questions.csv`: 27 questions labelled with expected papers
- [x] `src/evaluate.py` reports Hit@1, Hit@4 and MRR
- Baseline: Hit@4 81%, Hit@1 67%, MRR 0.72
- [ ] Check the labels myself (drafted from titles)

### 8. Improve
- [x] Query rewriting: tried, no clear gain (Hit@4 81% -> 78%, one run), so not used
- [x] Glossary query expansion: Hit@4 81% -> 86% on new questions, switched on
- [ ] Hybrid (keyword + vector) search
- [ ] Limit passages per paper
- [ ] Revisit semantic chunking: compare with paragraph chunking on the same questions
- [ ] Record before and after scores in the README

### 9. Answers
- [x] API sign-in; Haiku 5.5
- [ ] Set a monthly spend limit
- [x] Cite sources with links; say when documents don't cover it
- [ ] Lead with a short plain-English answer
- [ ] Flag conflicting or weak evidence
- [ ] Send injury, pain and drug questions to a professional

### 10. Web app
- [ ] Onboarding when a user first joins, before they can ask: body weight, height, sex, age, activity level and training experience
- [ ] Onboarding also asks for goals: training goal (muscle size, strength, general fitness) and diet goal (bulk, cut, maintain)
- [ ] Tailor every answer to those goals, without asking again (e.g. rest times for muscle size if that is the goal), and say so when the research doesn't cover that goal
- [ ] Show BMI, noting it can't tell muscle from fat
- [ ] Calculate targets in code, not in the LLM: protein = body weight x g/kg range from the cited research; estimated maintenance calories (Mifflin-St Jeor) adjusted for goal
- [ ] Pass the profile and calculated targets to Claude so answers use them (e.g. 1.6-2.2 g/kg at 70 kg = 112-154 g a day)
- [ ] Keep the profile only for the visit; don't store or log it; tell users it is sent to Claude
- [ ] No calorie-deficit targets for under-18s or underweight users; refer them to a professional
- [x] `src/app.py`: question box, answer, sources with links
- [x] Limit question length (300), questions per visit (10) and per day for everyone (100)

### 11. Ship
- [ ] Deploy to Streamlit Community Cloud, with keys in its secrets
- [ ] Credit every paper and its license
- [ ] README with architecture diagram, scores and a demo link

## Later ideas
- Short practical guides I write myself (starter program, exercise cues, food examples), labelled separately from research
- Rank meta-analyses above weaker studies
