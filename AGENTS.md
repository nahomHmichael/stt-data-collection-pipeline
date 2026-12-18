# Working on stt-data-collection-pipeline

Use fixtures with synthetic metadata. Repeating an ingest must insert zero rows. Test conflicts and rollback without storing rejected transcripts.

## Local checks

After the README setup, run from the repository root.

```sh
python -m unittest test_speech_metadata
```

The [verification workflow](.github/workflows/metadata-replay.yml) retains `counts.jsonl` for seven days after a successful run. Report skipped integration checks separately.
