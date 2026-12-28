# Tools

What each tool does is listed under *Layout* in [DEVELOPING.md](../DEVELOPING.md#layout).

## From a firmware test to a published record

`python tools/fm1_autotest.py` tests new releases on a real FM-1 and submits the results
(`--help` lists its commands). After the test, this is who does what:

| Step | Who does it |
|---|---|
| File the report and add the `accepted` label | The script, when you answer `y` (or run `submit --yes`) |
| Check the file against the release and prepare the record | GitHub workflow (`validation-record.yml`) |
| Open the pull request | The script |
| Check that the records are valid | GitHub workflow (`check-records.yml`) |
| **Review and merge the pull request** | **You** |
| Close the report issue | GitHub, when you merge |
| Refresh the homepage's firmware list | GitHub workflow (`watch-releases.yml`), started by the merge |

The `accepted` label only means "this report is OK, prepare the record". A firmware counts as tested
once its pull request is merged, because that is when the record reaches `main`. The homepage shows it
within a few minutes; the app picks it up at its next start or with *Check for updates*.

Only M-VAVE's own firmware and firmware on the top 30 leaderboard can be submitted. Other results stay
on your computer. The full procedure is in [VALIDATION.md](../VALIDATION.md).
