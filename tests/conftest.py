import os

# The public tests run against the generic checks only, so they give the same answer on every machine.
# The private pack's own tests are in private/tests and run with: pytest private/tests
os.environ.setdefault("OFFSCRIPT_PUBLIC_ONLY", "1")
