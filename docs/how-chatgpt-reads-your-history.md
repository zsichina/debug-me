# ChatGPT memory and full-history analysis

ChatGPT's memory is selective by design. OpenAI documents a synthesized summary and on-demand search over past chats, and says that memory does not retain every detail. That suits everyday questions. It gives no assurance that every relevant episode was considered, which is what finding a long-term behavior pattern requires. For that reason this project offers a second mode that reads an exported history from start to finish.

| | |
|---|---|
| **As of** | 30 December 2026 |
| **Covers** | How consumer ChatGPT uses past chats, and why this project also supports exports |
| **Does not cover** | Setup (see the README), other assistants, or ChatGPT's general answer quality |

## Evidence standard

OpenAI has not published the internal design, so each claim here belongs to one of four classes:

- **Confirmed**: stated by OpenAI.
- **Observed**: reported by independent researchers. Most asked the model to print its own context, which can produce errors, and results may be specific to one account or date.
- **Undisclosed**: we found no public statement from OpenAI.
- **Assumption**: our inference, listed with what would disprove it.

## Confirmed

1. **Memory is synthesized in the background.** OpenAI calls the process "dreaming". It learns from many conversations and produces a memory state, shown to users as a summary. [[1]][dream]
2. **Memory is incomplete by design.** "Memory does not retain every detail from every conversation. ChatGPT decides which available information is relevant to a response." [[2]][faq]
3. **Past chats can be searched on demand, but not every time.** In January 2026 OpenAI said ChatGPT "can now more reliably find specific details from your past chats when you ask" on Plus and Pro. [[3]][rel] Asked whether it searches history for every response, OpenAI answers: "No." [[2]][faq]
4. **Citations are incomplete.** "Sources may not show every factor that shaped a response." [[2]][faq]
5. **Some chats are out of reach.** Temporary chats do not create memories. Messages sent in locked chats do not personalize regular chats. [[2]][faq] Project-only memory is isolated in both directions. [[4]][proj]
6. **Some answers skip memory.** "Fast answers do not reference your past chats or memory." [[3]][rel]
7. **Memory shares a finite context window** with instructions, tools and the conversation. The pricing page lists 256K tokens in total for reasoning models on Plus. [[5]][price]

"There is no separate storage limit for what ChatGPT can reference through chat history" [[2]][faq] describes what is *eligible* to be used. It does not say that all of it is used.

## Observed

| Observation | Source | Weight |
|---|---|---|
| About 40 recent chats are placed in context, with the user's messages only | [May 2025][etr], [April 2026][zeb] | Two independent reports, both before the June 2026 redesign |
| The search tool cannot see the current chat, so the model first rewrites the need as a standalone query | [April 2026][zeb] | One report |
| Search is sometimes not triggered when it should be, and failed searches are not announced | [April 2026][zeb] | One report, not measured |
| Three of three questions about one-off chats from about a year earlier failed | [May 2025][etr] | Historical: predates the January 2026 search improvement |

## Undisclosed

- How chats are indexed: keywords, embeddings, or both
- How chats are divided, and whether ChatGPT's replies are searchable
- How many results are retrieved, how they are ranked, and their share of the context window
- How often background synthesis runs, and which chats each run reads
- Whether archived chats contribute to memory
- Recall or accuracy figures

OpenAI's developer [Retrieval API][ret] documents some of these settings for its own product. We found nothing linking them to ChatGPT memory, so we do not use them as evidence.

## Working model

    Background    past chats ──> synthesis ──> memory summary
                                                     │
    Per message   message ───────────────────────────┴──> context ──> answer
                     └─> search, if judged useful ──> selected chats ──┘

The model rests on three assumptions:

| | Assumption | Would be disproved by |
|---|---|---|
| **A1** | Search returns a limited selection, not every match | ChatGPT listing every known instance of a frequent event in a large history |
| **A2** | The model cannot reliably tell what its search missed | Coverage statements that consistently match an export |
| **A3** | The combination was chosen to balance completeness against latency and cost | A published design rationale that says otherwise |

## Why patterns are a different workload

"Which hotel did I like in Lisbon?" is a **lookup**. One good match answers it, and the question contains the search terms.

"What do I keep doing without noticing?" is an **aggregation**. It differs in three ways:

- **The search terms are unknown.** A postponed launch, a redone photo album and a withdrawn exhibit may be the same behavior with no words in common.
- **Counterexamples matter.** Without the times it did *not* happen, a coincidence looks like a trait.
- **Omissions are invisible.** A missing hotel name is obvious. A missing exception produces a convincing but incomplete conclusion.

In database terms, the first is an index lookup and the second is a full scan followed by a group-by.

Scale rules out the obvious shortcut. As an illustration, 3,000 chats averaging 1,500 tokens come to 4.5 million tokens, about 18 times a 256K window.

## Alternatives considered

| Approach | Strength | Why it is not enough alone |
|---|---|---|
| Prompt inside ChatGPT | No setup; data stays in ChatGPT | Coverage is unknown |
| Prompt that searches month by month | May reach more chats | Coverage is still self-reported |
| Upload the export to ChatGPT | Full record available | We have not verified that a large file is read in full |
| **Read the export in parts, then compare** | Coverage is controlled and counted | Needs an export, a terminal and more usage |

We keep the first as the quick mode and the last as the full mode.

## What full mode guarantees, and what it does not

**Enforced by code**
- Every readable conversation in the selected period is included in a first-pass request, apart from those the user excludes. Conversations left out are counted and shown.
- If any part fails, no report is produced.
- A quotation in the notes that does not match the user's own messages is removed. One in the final report is flagged.

**Not guaranteed**
- **Complete extraction.** The model can overlook something in the text it reads. The first pass also cuts user messages over 4,000 characters and assistant replies over 300.
- **Complete input.** Images, audio, attachments, deleted chats and replaced versions of edited messages are not analyzed.
- **Correct interpretation.** Motives and beliefs are hypotheses. A chat history shows what someone told an assistant, not their whole life.

## Evidence for this approach

All tests so far use invented people, two with a planted pattern and one without.

| Condition | Full pattern found |
|---|---|
| All chats read directly | 8 of 8 runs |
| All chats through the export tool, among up to 555 unrelated ones | 4 of 4 runs |
| A random third of the chats | 3 of 4 runs; the other found part of it |

All 8 runs on the person without a pattern correctly reported none, including two with a third of the chats. The samples are small, the partial-history runs used a slightly earlier prompt, and invented histories are tidier than real ones. These results show that the method can work and that missing chats can matter. **They do not measure ChatGPT's memory or show a benefit to real users.**

## Measuring the gap

An export provides ground truth, so the difference can be tested:

1. Select 40 facts from an export, ten from each age band: under 1 month, 1–6 months, 6–12 months, and over a year.
2. Ask ChatGPT for each fact in a new chat, without revealing the answer.
3. Record whether it is correct and cites the right chat, correct without it, declined, or wrong.
4. Separately, list every known episode of one pattern and count how many ChatGPT's report includes.

Steps 1–3 measure lookup. Step 4 measures aggregation, and tests A1 directly. We have not run this yet.

## Maintenance

ChatGPT memory changed substantially in January and June 2026. Recheck this document every six months, or when OpenAI announces a memory change. Update the date above only after rechecking the sources.

## References

1. OpenAI, [Dreaming: Better memory for a more helpful ChatGPT][dream], 4 June 2026
2. OpenAI Help Center, [Memory in ChatGPT][faq]
3. OpenAI Help Center, [ChatGPT release notes][rel], entries for 15 January and 22 April 2026
4. OpenAI Help Center, [Projects in ChatGPT][proj]
5. OpenAI, [ChatGPT pricing][price]
6. Johann Rehberger (Embrace The Red), [How ChatGPT Remembers You: A Deep Dive into Its Memory and Chat History Features][etr], 4 May 2025
7. zebang.li, [拆解 ChatGPT 在 2026 年的记忆机制][zeb] (in Chinese; a teardown of ChatGPT's memory in 2026), 27 April 2026

[dream]: https://openai.com/index/chatgpt-memory-dreaming/
[faq]: https://help.openai.com/en/articles/8590148-memory-faq
[rel]: https://help.openai.com/en/articles/6825453-chatgpt-release-notes
[proj]: https://help.openai.com/en/articles/10169521-projects-in-chatgpt
[price]: https://chatgpt.com/pricing
[ret]: https://developers.openai.com/api/docs/guides/retrieval
[etr]: https://embracethered.com/blog/posts/2025/chatgpt-how-does-chat-history-memory-preferences-work/
[zeb]: https://zebang.li/blog/chatgpt-memory-teardown
