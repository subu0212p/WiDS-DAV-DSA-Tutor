# Build Your Own DSA Tutor 🤖

**WiDS (Winter in Data Science) · Advanced Track**

Over the next few weeks you will build, from scratch, an AI tutor that helps students with their data structures and algorithms (DSA) doubts. It doesn't just chat: it looks things up in trusted notes, runs your code to find real bugs, and gives hints instead of handing you the answer.

> **The bot is the vehicle. The real goal is what *you* understand by the end.**
> We are not trying to beat ChatGPT. We are trying to understand how systems like it are built, how to measure them honestly, and where they break.

We start from the basics, so you don't need any AI background. Every task goes step by step from **Level 1** (basics) to **Level 3** (advanced), so everyone can start and the strongest students still have plenty to dig into.

---

## What we're building

A student asks a doubt. The tutor picks the right tool, uses it, and replies like a good teaching assistant would.

```
                 Student's doubt
                       │
                 ┌─────▼─────┐
                 │  Router   │  "Is this a concept question? A bug? A complexity question?"
                 └─────┬─────┘
      ┌────────────────┼──────────────────┐
┌─────▼──────┐   ┌─────▼──────┐   ┌───────▼───────┐
│ Knowledge  │   │ Code tools │   │  Hint ladder  │
│ base (RAG) │   │ run tests, │   │  nudge → idea │
│ look it up │   │ find bugs  │   │  → pseudocode │
└─────┬──────┘   └─────┬──────┘   └───────┬───────┘
      └────────────────┼──────────────────┘
                 ┌─────▼─────┐
                 │   Agent   │  think → use a tool → read the result → answer
                 └─────┬─────┘
                       ▼
          A grounded, honest, helpful answer
```

## Roadmap

Each week you build one **layer** of the tutor, so instead of assignments you get **tasks**: small, testable pieces of a real system.

| Week | Layer | You'll learn |
|---|---|---|
| **[Week 1](week1/README.md)** | **Knowledge base**: search + answers with sources (RAG) | LLMs, APIs, chunking, keyword search (BM25), embeddings, evaluation |
| **[Week 2](week2/README.md)** | **Code tools + agent** (Python and C++): a safe sandbox, a class bug set, a stress tester that finds the smallest input where your code fails, a speed checker, an agent that decides which tool to use, and an honest measurement of it all. Then the **[midterm](midterm/README.md)** | Running untrusted code safely, stress testing, measuring speed, tool use, agents, evaluation |
| Week 3 *(coming soon)* | **Teaching + better search**: router, hint ladder, answer-leak guard, hybrid search with a reranker, first ablations | Controlling LLM behaviour, reranking, experiment design |
| Week 4 *(coming soon)* | **Putting it together**: student memory, trace visuals, demo app, full evaluation, report | Ablations, honest reporting, product |

## How to use this repo

1. **Fork** this repo (button at the top right on GitHub), then clone *your fork*.
2. Do the **[setup](setup/setup_guide.md)** once.
3. Every week, open `weekN/README.md`. It has:
   -  the goal of the week, in plain words
   -  resources at three levels (see below)
   -  tasks (Week 1: Level 1 → Level 2 → Level 3; from Week 2 on: one level per task)
   -  a "Done when" checklist
4. Fill in the `TODO`s in the `tutor/` folder. Check your work with `pytest`.
5. Write your weekly report in `reports/weekN.md` (template in each week's folder).

### Resource levels

| Tag | Meaning |
|---|---|
| 🟢 **Start here** | New to this? Begin here. No background assumed. |
| 🟡 **Core** | Everyone reads/watches these. |
| 🔴 **Go deeper** | Optional, for when you want the full picture. |

### Task levels (Week 1)

From Week 2 on, each task has **one level** that everyone does, and every task sheet says exactly what it is worth.


| Level | Meaning |
|---|---|
| **Level 1** | The basic version. Everyone does it. |
| **Level 2** | The real thing. Everyone does it. |
| **Level 3** | The advanced version. This is what the advanced track is about, so aim to do as much as you can. |

From Week 2 on, links are labelled in words: (Start here), (Core) and (Optional), and every new idea comes with a short video.

Stuck on a word? Check the **[glossary](glossary.md)**. Every term we use is explained there in plain language.

## Repo layout

```
├── README.md              ← you are here
├── glossary.md            ← every new word, explained simply
├── setup/                 ← one-time setup guide + checks
├── tutor/                 ← THE TUTOR'S CODE: you fill in the TODOs, week by week
│   ├── llm.py             ←   talking to an LLM (Week 1)
│   ├── retrieval/         ←   chunking, BM25, embeddings (Week 1)
│   ├── eval/              ←   measuring how well things work (Weeks 1-2)
│   ├── rag.py             ←   answers with sources (Week 1)
│   ├── tools/             ←   sandbox, stress tester, speed checker, tool list (Week 2)
│   └── agent.py           ←   the think → act → observe loop (Week 2)
├── problems/              ← 15 DSA problems with correct, brute-force and test-generator code (Week 2)
├── scripts/               ← ready-made commands that run your code
├── tests/                 ← automatic checks for your TODOs (run with pytest)
├── benchmark/             ← our shared test questions (everyone contributes!)
├── week1/                 ← week 1 guide, resources and tasks
├── week2/                 ← week 2 guide, resources and tasks
└── reports/               ← your weekly reports go here
```

**Ready? → [Setup](setup/setup_guide.md) → [Week 1](week1/README.md) → [Week 2](week2/README.md)**
