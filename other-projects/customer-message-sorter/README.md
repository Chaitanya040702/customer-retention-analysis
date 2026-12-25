# Customer message sorter that knows when to ask a person

Small support teams read every message just to decide who should answer it. This project sorts messages by topic automatically, and passes the ones it isn't sure about to a person.

**Built with:** Python · scikit-learn · pandas

> Practice project on a public dataset of banking questions. Not client work.

## Result

Tested on 3,080 messages the model had never seen, across 77 topics:

| | Share of messages | Sorted correctly |
|---|---|---|
| Everything automated, no safety net | 100% | 91.2% |
| **Sorted automatically (chosen setting)** | **89.6%** | **95.4%** |
| Passed to a person | 10.4% | the model would have got only 55.5% right |

The model's doubts are useful: the messages it hands over are the ones it would often get wrong.

![Accuracy against share automated](images/automation_tradeoff.png)

## Try it

```bash
pip install -r requirements.txt
python src/download.py
python src/train.py
python triage.py "my card got stolen in Goa pls block it"
```

```
topic         lost_or_stolen_card
confidence                   0.82
action        route automatically
```

`python triage.py messages.csv` sorts a whole file (it needs a column called `text`).

## How it works

1. Each message is broken into 2 to 5 letter pieces (TF-IDF). In a quick comparison this beat whole words, 89% to 87%.
2. Logistic regression gives every topic a probability. The highest one is the confidence.
3. The hand-over point was chosen on training data only: the lowest confidence that keeps automatic answers at least 95% right.
4. Six training messages that also appeared in the test file, or were repeats, were removed. The test file was used once.

It runs on a laptop with no paid API and no message leaving the machine.

## Where it goes wrong

- **It is still wrong on about 1 in 20 automatic messages**, 128 in this test. They are listed in [`results/confident_mistakes.csv`](results/confident_mistakes.csv).
- **Some of those topics overlap.** "Verify my identity" and "why verify identity" are the most confused pair ([list](results/most_confused_topics.csv)).
- **English banking questions only.** A Hinglish message ("mera card kho gaya hai") got the wrong topic, but with low confidence, so it went to a person.
- **A real business needs its own examples.** The topics and the hand-over point would have to be set again on its own messages.
- It hasn't been compared with a large language model.

## Tests

`pytest` checks the hand-over rule, the removal of leaked messages and the routing.

## Data

Banking77: Casanueva et al. (2020), *Efficient Intent Detection with Dual Sentence Encoders*. [PolyAI](https://github.com/PolyAI-LDN/task-specific-datasets), CC BY 4.0. Downloaded by the script, not stored here.
