# The test ledger

One file per test, once read: `<machine>-<run, '/' as '-'>.json`, a `test_ledger_entry` card (its schema in `contracts/schemas/`, judged by the gate). It sums up what was tested, which stages went without the person, where the test stopped and why, and the failure lines it led to, so that the tests of every computer can be read together through git. The person's words that ask for it, and the task that designed it, are named in the schema's description.

A summary only: the transcripts and the collections stay in each computer's log folder and are never committed. The folder is append-only; a later reading is a new revision of the same name.

    python contracts/tools/ledger.py path --machine <tag> --run <run>
    python contracts/tools/ledger.py list [--machine <tag>]
    python contracts/tools/ledger.py stops
