# FMCSA HOS shift audit

Flag driving beyond the 11-hour, 14-hour and break limits in a property carrier shift.

## Input and scope

UTF-8 CSV: status,minutes. Supply one continuous chronological shift per file after a qualifying reset. Use drive, on (on duty without driving), off or sleeper and positive whole minutes. First on or drive starts the window. Driving past 660 driving minutes or 840 elapsed minutes fails. After 480 cumulative driving minutes, resume driving only after 30 consecutive non-driving minutes, including mixed statuses. Split files at resets. No weekly limits, exemptions, split sleeper rules or certification.

## Workflow

Set path to one file in the checkout. The errors output counts findings. Exit code 0 means success, 1 means findings or unreadable input. Requires Bash and Python 3.10+ on the runner. No packages or network access required for validation.

```yaml
name: Validate
on: [push, pull_request]
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: blureshot/fmcsa-hos-audit-action@v1
        id: audit
        with:
          path: data/input.csv
```

## Local check

```sh
python3 check.py tests/sample.csv
python3 -m unittest discover -s tests -v
```

## Reference

[USDOTRadar](https://usdotradar.com/) | [Usage guide](https://blureshot.github.io/fmcsa-hos-audit-action/)

MIT license. See [LICENSE](LICENSE).
