# Into the Dark: Free Lab Repo

Hands-on labs that go with the books **Into the Dark** (Book 1) and **Into the Dark: Book 2 (Advanced)** by Aditya P.

Everything here is **defensive, educational and safe to run on your own machine**. There is no exploit code, no scanner aimed at other people's systems, and no dark-web scraping. All sample data is synthetic.

## Start here

1. Read [`SAFETY.md`](SAFETY.md) (two minutes).
2. Work through [`setup/readiness-checklist.md`](setup/readiness-checklist.md) and sign your own [`lab rules`](setup/lab-rules-template.md).
3. Pick a lab from the table below. Each folder has its own README with the goal, the steps and the questions to answer.

You need Python 3.9 or newer. There are no third-party dependencies.

## Labs

| Lab | Book and chapter | What you practise |
|---|---|---|
| [`book1/ch02-scripting`](book1/ch02-scripting) | Book 1, Ch 2 | Port checker, SSH failed-login counter, file hasher |
| [`book1/ch09-safe-research`](book1/ch09-safe-research) | Book 1, Ch 9 | Research-note template and one checklist per network type |
| [`book1/ch15-threat-model`](book1/ch15-threat-model) | Book 1, Ch 15 | Personal threat model template |
| [`book2/ch01-tracing`](book2/ch01-tracing) | Book 2, Ch 1 | Cluster and trace a *synthetic* blockchain, like an analyst |
| [`book2/ch02-pgp`](book2/ch02-pgp) | Book 2, Ch 2 | Verify a download's PGP signature the right way |
| [`book2/ch05-timeline`](book2/ch05-timeline) | Book 2, Ch 5 | Build an investigation timeline from a public case |
| [`book2/ch07-onion-verify`](book2/ch07-onion-verify) | Book 2, Ch 7 | Validate and compare onion addresses character by character |

## Run the tests

```bash
python3 -m unittest discover -s tests -v
```

## Contributing

Spotted an error or want to add a lab? Open an issue or pull request. Labs must stay defensive, use synthetic or public data, and carry a clear "own machines only" note.

## Licence

Code is MIT-licensed (see [`LICENSE`](LICENSE)). The books themselves are copyrighted and are not part of this repo.

These labs are for education. You are responsible for following the law where you live, and for only testing systems you own or have written permission to test.
