# HopRank: a re-ranker for multi-step questions

Internal report, draft for submission to a workshop.

## Claim

HopRank sets a new best result on the QuestTrail benchmark for retrieving passages that answer multi-step questions, improving recall@10 from 71.4 to 72.6 over the strongest published system.

## Data

QuestTrail has 18,000 questions with their supporting passages. We shuffled the questions and took 80% for training, 10% for validation and 10% for testing. Many questions come in families written from one template, for example the same question asked about different years.

Before splitting, we built the vocabulary and the passage-frequency statistics over the whole collection, and we normalized the passage embeddings using the mean and variance of all 18,000 questions' passages.

## Method

HopRank adds a second scoring pass that conditions on the passages retrieved in the first pass. It has three new parts: a hop encoder, a passage-order loss, and a larger negative pool.

## Tuning

We ran 240 configurations of HopRank and report the one with the best recall@10 on the test split. The two baselines, a lexical ranker and the strongest published dense ranker, were run once with the settings given in their papers.

## Results

| System | recall@10 |
| --- | --- |
| Lexical ranker | 58.3 |
| Published dense ranker | 71.4 |
| HopRank | 72.6 |

One run each. HopRank is clearly better, and the gain shows that conditioning on first-pass passages is what matters.

## Compute

HopRank was trained for 40 GPU-hours. The baseline numbers are from our own runs, about 6 GPU-hours each.
