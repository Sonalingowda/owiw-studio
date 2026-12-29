The approved narration master is the exact user-supplied 23.583-second WAV.
Run `python3 import_reference.py /path/to/owiw-free.zip` (the original upload,
or owiw-free(1).zip containing the same bytes). SHA-256 verification prevents
silent voice replacement. Files remain local and are not pushed to the public
repository. For a new episode, supply a new WAV from the same approved voice,
plus frame-aligned timing JSON. No alternative voice is automatically used.
