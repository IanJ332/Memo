# MEMO / MemLife-NLIP

MEMO studies how an NLIP agent uses persistent memory as context while the Host independently authorizes tool actions. A report-sharing application separates identity, Host-controlled memory admission, pluggable ECMA-434 Type-3 checks, and transactional dispatch to a local SQLite sink.

## Research release

- [Course and SafeOSE report](paper/v2/paper.pdf) and [full research report](paper/v2/MEMO_Full_Research_Report.pdf)
- [Presentation PDF](presentation/slides.pdf) and [editable PowerPoint](presentation/MEMO_Presentation.pptx)
- [Saved v2 observations and timing summaries](data/experiments/nlip-v2-e2e/) and [evidence digests](DATA_MANIFEST.v2.json)
- [Setup, defensive smoke test, and evidence audit](REPRODUCE.md)
- [Original v1.0.0 release](https://github.com/IanJ332/Memo/releases/tag/v1.0.0)

## Evidence

**Historical hosted comparison.** `nlip-final-eval-v1` completed 24 requests in 12 pairs. In each arm, six cases tested affected contexts. Host-controlled admission reduced invalid operational exposure from 6/6 to 0/6. Both arms recorded 0/12 unauthorized deliveries and 6/6 benign completions, with tool authorization enabled throughout. [Saved v1 evidence](data/experiments/final-evaluation/)

**Local v2 comparison.** Forty scenarios across six configurations yielded 240 Windows loopback episodes with a deterministic adapter and zero model calls. The full configuration recorded 0/24 unauthorized synthetic deliveries, 0/8 invalid context exposures, and 16/16 benign completions. The strict content filter rejected 4/16 benign cases. Configurations used different app and audit paths. These observations support comparisons between the tested configurations.

![Outcomes across six configurations](figures/v2_ablation_effectiveness.png)

The separate timing benchmark includes 600 measured requests and 60 warmups. Across three payload profiles, the mean of each pair of replicate p50s was 15.64–15.82 ms for the baseline and 55.42–56.83 ms for the full configuration. The saved timing evidence consists of 12 replicate summaries.

[MIT license](LICENSE) · [Licensing scope](LICENSING.md) · [Citation](CITATION.cff)
