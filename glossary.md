# Glossary 📖

Every new word in this project, explained in plain language. If a term in a task confuses you, look here first. Terms are grouped by the week they first appear.

---

## Week 1

### LLMs

**LLM (Large Language Model)**
A program, like ChatGPT, Gemini or Llama, that has read a huge amount of text and learned to continue text. You give it some words and it writes the most likely next words.

**Token**
The small pieces an LLM reads and writes. A token is often a word, part of a word, or a symbol: "unbelievable" might be `un` + `believ` + `able`. LLM limits and prices are counted in tokens, not words.

**Tokenization**
Cutting text into tokens. (In Task 2 we also "tokenize" for search, but there it simply means cutting text into lowercase words.)

**Next-token prediction**
The one thing an LLM actually does: given the text so far, guess the next token, add it, and repeat. Everything else, like answering questions or writing code, comes from doing this very well.

**Context window**
The maximum amount of text (in tokens) an LLM can look at at once: your question, any extra material, and its answer together. It's large, but it can't hold a whole library.

**Hallucination**
When an LLM confidently says something false. It happens because the model predicts likely-sounding text; it doesn't check facts. Example: claiming an algorithm has the wrong complexity, very confidently.

**Prompt**
The text you send to an LLM.

**System prompt**
A special first message that sets the rules for the whole conversation ("You are a DSA tutor. Only use the sources given..."). The user's question comes after it.

**Temperature**
A setting for how random the LLM's answers are. `0` means as predictable as possible, which is what we want for tests and experiments. Higher values give more varied, creative answers.

**API (Application Programming Interface)**
A "doorway" that lets one program use another. Instead of typing into a chat website, your Python code sends a request to the LLM's API and gets the answer back.

**API key**
Your personal password for an API. Keep it secret (in `.env`, never on GitHub).

**OpenAI-compatible API**
Many providers (Groq, Gemini, Ollama, ...) accept requests in the same format OpenAI uses. That's why our code can switch providers by changing two lines in `.env`.

### The knowledge base

**Corpus**
The collection of documents our bot is allowed to read: its "textbook". Ours is the CP-Algorithms website (~170 articles).

**Chunk / chunking**
A chunk is a small piece of a document, like an index card. Chunking is cutting documents into chunks. We need it because we can't give the LLM the whole corpus for every question.

**Metadata**
Labels attached to a chunk that aren't its main text: which article it came from, which section, which topic.

**Markdown**
A simple way of writing formatted text: `# Title`, `## Section`, `**bold**`, and code between ```` ``` ```` lines. CP-Algorithms is written in Markdown, and so is this README.

### Search (retrieval)

**Retrieval / retriever**
Retrieval means finding the most relevant chunks for a question. A retriever is the piece of code that does it.

**Query**
The text we search with, usually the student's question.

**Top-k**
The k best results. "Top-5" means the 5 highest-scoring chunks.

**Keyword search / lexical search**
Search that matches the actual words: a smarter Ctrl+F.

**Stopwords**
Very common words like "the", "is" and "of" that carry almost no meaning for search, so we drop them.

**TF (term frequency)**
How many times a word appears in a chunk.

**DF (document frequency)**
How many chunks contain a word at least once.

**IDF (inverse document frequency)**
A number that is **big for rare words and small for common ones**. "Fenwick" (in a few chunks) gets a high IDF; "array" (in hundreds) gets a low one. This is rule 1 of BM25: rare words matter more.

**BM25**
The classic keyword-search scoring formula ("Best Match 25"). It follows three common-sense rules: rare words matter more (IDF), repeating a word helps but less and less (saturation), and long chunks don't win just by being long (length normalization). Search engines used it for decades and it is still a strong baseline.

**k1 and b**
BM25's two knobs. **k1** controls how fast repeated words stop helping. **b** controls how much chunk length is penalized (`b = 0` means length doesn't matter at all).

**Embedding**
A list of numbers (a vector) that represents the *meaning* of a text. A small AI model makes it. Texts with similar meanings get similar lists, even if they use different words: "shortest route with road costs" lands near "Dijkstra's algorithm".

**Vector**
Just a list of numbers, like `[0.2, -1.3, 0.7]`. An embedding is a vector with a few hundred numbers.

**Cosine similarity**
A way to measure how close two vectors are by the angle between them: `1` means pointing the same way (very similar), `0` means unrelated.

**Normalize**
Scale a vector so its length is exactly 1. After that, cosine similarity is a simple dot product, which is fast.

**Dense vs sparse retrieval**
Dense = embeddings (every number in the vector is used). Sparse = keyword methods like BM25 (a huge vocabulary where each chunk only uses a few words). You'll also hear "semantic search" for dense.

**Hybrid search**
Using keyword search and embeddings together, then merging the two result lists. It often beats both. (Task 3 Level 3 gives a taste; Week 3 goes further.)

**RRF (Reciprocal Rank Fusion)**
A simple way to merge several ranked lists: each list gives an item `1 / (60 + its rank)` points, and the points are added up. Items ranked high in many lists win.

### Measuring

**Benchmark**
A fixed set of test questions with known correct answers that everyone measures against. Ours is in `benchmark/`, and every student adds to it.

**Gold (gold doc, gold answer)**
The known correct answer for a test question. A "gold doc" is the article that truly contains the answer.

**Hit@k**
For one question: is any correct article among the top k results? Yes or no.

**Recall@k**
The fraction of correct articles that appear in the top k results, averaged over all questions. "Recall@5 = 0.8" means: most of the time, the right article is somewhere in the top 5.

**MRR (Mean Reciprocal Rank)**
Measures *how high* the first correct result appears: 1st place scores 1, 2nd scores ½, 3rd scores ⅓, not found scores 0. Then we average over all questions. Higher is better.

**Held-out / leakage**
Test questions must be *held out*, meaning separate from what the system learned from or copied. If the test questions are copied word-for-word from the corpus, search becomes unrealistically easy, and that's called **leakage**. Our validator checks for it.

**Error analysis**
Looking at individual failures and asking *why* each one happened. Often more useful than the average score.

**Baseline**
The simplest reasonable approach, used for comparison. Here: asking the LLM directly with no search at all.

**Ablation**
An experiment where you remove or swap one part of a system to see how much it matters, e.g. "RAG with BM25 vs RAG with embeddings vs no RAG".

### Answering

**RAG (Retrieval-Augmented Generation)**
**R**etrieve the most relevant chunks, then let the LLM **G**enerate an answer using them. It's like an open-book exam instead of answering from memory.

**Grounding / grounded answer**
An answer based on given sources rather than the model's memory.

**Citation**
A marker like `[S2]` saying which source a sentence came from, so a student can check it.

### Tools and workflow

**Virtual environment (venv)**
A private set of Python packages for one project, so projects don't break each other.

**Fork / clone / commit / push / pull request (PR)**
Fork = your own copy of a repo on GitHub. Clone = download it to your computer. Commit = save a snapshot of your changes. Push = upload your commits to GitHub. Pull request = ask for your changes to be added to someone else's repo (we use this for benchmark questions).

**pytest / test**
A test is a small program that checks your code gives the right answers. `pytest` runs all of them and shows ✅/❌. Our tests tell you whether your TODOs are correct.

**`NotImplementedError`**
What the starter code raises in every unfinished TODO. If you see it, that function is waiting for you.

---

## Week 2

### Running code

**Process**
A running program. When the tutor runs a student's code, it starts a new process, which has its own memory and can be stopped (killed) from outside.

**stdin / stdout / stderr**
The three "pipes" of a program: standard input (the text it reads), standard output (what it prints) and standard error (error messages). All our programs read their input from stdin and print their answer to stdout, like on Codeforces.

**Exit code (return code)**
A number a program gives back when it ends. `0` means "everything went fine"; anything else means an error. On Linux, a program killed by signal S gets exit code −S.

**Signal**
A message the operating system sends to a program, often to stop it. SIGKILL (9) = "stop now", SIGXCPU = "CPU time limit reached", SIGXFSZ = "file too big".

**Sandbox**
A safe box for running code you don't trust, with limits on time, memory, output, network and files, so a bug (or an attack) can't hurt your computer.

**Verdict**
One word that sums up a run, like on a judge: **OK** (finished), **TLE** (Time Limit Exceeded), **RE** (Runtime Error), **MLE** (Memory Limit Exceeded), **OLE** (Output Limit Exceeded). OK doesn't mean *correct*; a wrong answer is called **WA**.

**Resource limit (`setrlimit`)**
A cap the operating system enforces on a process: total memory, CPU seconds, file size. Set with Python's `resource` module (Linux/macOS only).

**Audit hook**
A Python feature: a function Python calls before sensitive actions (opening a socket, starting a program). We use it to block those actions. It's a speed bump, not a real security wall.

**Container / Docker**
A container is a box the operating system builds around a process: its own files, its own network (or none), its own limits. Docker is the most popular tool for making containers. Much stronger than an audit hook, but slower to start (~0.5–1 s).

**Fork bomb**
A program that keeps copying itself (`while True: os.fork()`) until the computer runs out of processes. Stopped by a process limit (`--pids-limit`).

### Testing

**Brute force**
A solution that tries everything or follows the definition literally. Slow, but easy to check by reading it. Used as the "answer key" in stress testing.

**Generator**
A function that makes random test inputs, usually small ones.

**Stress testing**
Running the student's code and a brute force on many random inputs and comparing the answers, until they disagree.

**Counterexample**
An input where the code gives a wrong answer (or crashes, or is too slow). "Your code fails on `[-1]`."

**Shrinking**
Making a counterexample smaller while it still fails: remove elements, move numbers closer to 0. The smallest counterexample points most clearly at the bug.

**Delta debugging**
The research name for systematic shrinking (Zeller, 2002). Our greedy shrinker is a simple version.

**Bug set / bug injection**
Our benchmark of buggy programs with known bugs. Bug injection = taking correct code and adding a realistic bug on purpose.

**Mutation testing**
Bug injection done automatically (e.g. swap every `<` for `<=`, one at a time) to check how many bugs your tests catch.

**False alarm (false positive)**
Saying "there's a bug" about correct code. For a tutor, one of the worst mistakes: it makes students doubt correct work.

### Complexity

**Big-O (time complexity)**
How running time grows with input size n, ignoring constant factors. O(n²): n × 10 makes time × 100.

**Log-log plot / slope**
Plotting log(time) against log(n). If time = c · nᵏ, it's a straight line with slope k, so the slope tells you the power.

**Least squares / curve fitting**
Choosing the numbers in a formula (here `a + b · f(n)`) so it's as close as possible to the measurements. `np.linalg.lstsq` does it.

**Relative error**
How far off a prediction is, as a fraction of the true value: 0.05 = 5% off. Used because our times range from 0.03 s to several seconds.

**Median**
The middle value after sorting. Unlike the average, one very slow run doesn't move it much.

**Worst-case input**
The input that makes an algorithm slowest, e.g. a sorted array for quicksort with a bad pivot. Random inputs can hide it.

### Agents

**Agent**
An LLM called in a loop, which can choose to use **tools** and see their results before it answers.

**Tool / tool calling**
A function the LLM may ask us to run, described by a name, a description and its arguments. "Tool calling" = the LLM asking for one. **Native tool calling** = the API's built-in format for this (structured JSON instead of text).

**JSON schema**
A standard way to describe the shape of JSON data, e.g. "an object with a string field `stdin`". Used to tell the LLM what arguments a tool takes.

**ReAct**
**Re**asoning + **Act**ing: the model thinks, picks one tool, reads the tool's result, and repeats until it decides to finish. Our version writes each step as one JSON object: `{"thought": ..., "tool": ..., "args": {...}}`.

**Observation**
The result of a tool call, sent back to the LLM. A model that writes its own "observation" is hallucinating a tool result.

**Trace**
A saved record of everything an agent did: every thought, action and observation. The main way to debug agents.

**Evidence rule**
Our rule that the tutor may not say "your code is wrong" unless a tool result showed it failing. Enforced in code, not just asked for in the prompt.

### Measuring a bug finder

**Detection rate**
Of the buggy programs, the fraction where the tutor said "bug".

**Real counterexample rate**
Of the buggy programs, the fraction where the tutor showed an input that really breaks the code (checked by running it).

**Bootstrap / confidence interval**
A way to see how much a number could change with a different sample: resample your results many times and look at the spread. "70% (95% CI 53–87%)" means "we measured 70%, but anything from 53% to 87% is plausible with this few examples".

---

*Words for Weeks 3–4 (router, hint ladder, leak guard, reranker, LoRA, ...) will be added as we get there.*

### Added in the one-level Week 2

**Sanitizer**
Extra checks the compiler adds to a C++ program (`-fsanitize=address,undefined`). They turn silent bugs, like reading outside an array or an `int` overflow, into a clear error message with the line number.

**Syntax gate**
The first step of the tutor: if the code does not compile, find the broken lines, let the model repair only those lines, and check that nothing else changed (`verify_repair`). The tools then test the repaired copy; the student's code is never changed.

**Logic first**
The order of the reply: the logic problem (evidence and a guiding question) comes first, because that is where the learning is. Syntax fixes come after, said directly.

**Big values test**
A few small inputs that use the largest numbers the problem allows. It catches C++ overflow, which small random numbers never show.

**LeetCode wrapper**
Code that turns LeetCode-style code (`class Solution`, no input reading) into a normal program that reads stdin and prints the answer, so every tool can run it.

**Pattern notes**
The mentors' short notes in `patterns/` about common mistakes (overflow, sliding window, greedy vs DP, ...). CP-Algorithms explains algorithms; these explain mistakes.

**Evidence query**
A notes-search query built from what the tools found ("integer overflow long long"), instead of from the student's words ("wrong answer on a big test").

**Leak**
A reply that gives the answer away: corrected code, or the fix said in words. `question_is_safe` blocks the obvious ones.

**Fallback plan / no-model mode**
A fixed order of tools used when the model's replies can't be read, or when there is no model at all. Everything still works; only the guiding question comes from a template.

**The four boxes (confusion matrix)**
found (real bug, shown with an input that really fails), missed, false alarm (bug claimed on correct code), quiet (correct code, nothing claimed). Detection and false alarm rate come from these.

**"k of n"**
How every result is written in Task 6: "4 of 5 (80%)". The reader sees at once how many entries a number is based on.
