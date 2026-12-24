# Taimoor Khan

I build tools for testing AI agents, retrieval systems and MCP servers. I work on [Throne](https://github.com/usethrone/throne-ci) and maintain [replayd](https://github.com/TaimoorKhan10/replayd).

## Would you catch this refund bug?

Two agents give the customer the same reply. One skips a policy check and refunds ten times the amount. I built **replayd** to make that difference visible in code review.

[![A simulated refund changes from $120 to $1,200 after a policy check disappears. Open the replayd demo.](https://raw.githubusercontent.com/TaimoorKhan10/replayd/main/assets/refund-diff.svg)](https://github.com/TaimoorKhan10/replayd#try-a-trace-diff)

Try it locally with Python 3.10+. The demo uses synthetic data and needs no API key.

```bash
git clone https://github.com/TaimoorKhan10/replayd.git
cd replayd
python -m replayd diff --demo
```

[Compare your own traces](https://github.com/TaimoorKhan10/replayd#compare-your-own-traces) · [Turn a failure into a test](https://github.com/TaimoorKhan10/replayd#turn-a-failure-into-a-test) · [View CI](https://github.com/TaimoorKhan10/replayd/actions/workflows/tests.yml)

## More things I test

| What can go wrong? | Try it |
| --- | --- |
| A retriever drops the right policy while average recall stays at 75%. | [Compare individual queries](https://github.com/TaimoorKhan10/Enterprise-RAG-Framework#reproduce-a-hidden-regression) |
| A successful agent run hides a two-second timeout and retry. | [Render an SVG trace card](https://github.com/TaimoorKhan10/agentops-control-tower#make-a-trace-card) |
| An MCP server passes a local check but breaks with a client. | [Run Throne MCP Gate in GitHub Actions](https://github.com/usethrone/throne-ci#quickstart) |

At **Throne**, we run each server in a disposable Firecracker microVM. We test protocol behavior against recorded Claude Code and Cursor interactions and report compatibility separately from the static security review.

[Throne](https://usethrone.dev) · [GitHub Marketplace](https://github.com/marketplace/actions/throne-mcp-gate) · [LinkedIn](https://linkedin.com/in/taimoor-khan-87501226a) · [Email](mailto:hello@usethrone.dev)
