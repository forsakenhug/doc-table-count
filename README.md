# Doc Table Count

Check an exact numeric summary in Markdown against the matching rows of a
named pipe table. This catches outdated catalog totals without copying the
whole list into a second config file.

```sh
python doc_table_count.py README.md --heading Metrics --column Metric \
  --prefix node_health_engine_ --claim '`node_health_engine_*` metrics'
```

The claim argument is the exact text *after* the number. It must match once
before the chosen heading. Matching rows have a key starting with the given
prefix, with optional inline-backtick wrapping. The table must have a
pipe-delimited header and separator, and duplicate matching keys are rejected.
Fenced examples do not count. The check does not implement all Markdown
extensions or check any source code, runtime registry or metrics semantics.

Exit codes: 0 agreement, 1 mismatch, 2 input or structure error.
Python 3.10+, standard library only. Run `python -B -m unittest -v` to test.

## Verified example

At [0xPulse revision 1497ef9](https://github.com/0xmajor0x/0xPulse/tree/1497ef939d54f7950ecbcd3746372db09a25e804925f5a6f50b1a9e0220818e0),
the command above returns `Claimed 8; found 10 matching table rows.` and
exit 1. Changing only the summary number to 10 in a local test copy returns 0.
That verifies the documentation discrepancy, not the metric collector.
